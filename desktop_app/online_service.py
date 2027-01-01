"""
Optional Internet Boost & Answer Checking Service (stdlib urllib — zero pip deps).

Works 100% offline by default:
- Offline Smart Checker evaluates typed answers against engineering rubric keywords
  + token overlap + shows the exact model answer & coaching tips.

When the user toggles Online Mode ON:
- Fetches extra clear summaries & links from Wikipedia REST API (no API key needed!).
- Optionally connects to a user-provided AI endpoint (Gemini / OpenAI-compatible /
  local Ollama) to grade typed answers deeply or generate fresh practice questions.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any


@dataclass
class CheckResult:
    score_pct: int
    verdict: str
    mode: str  # "Offline Smart Check" or "Online AI Tutor"
    matched: list[str]
    missing: list[str]
    feedback: str
    model_answer: str


def _tokenize(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) >= 3}


def check_answer_offline(
    user_answer: str,
    model_answer: str,
    keywords: list[str],
) -> CheckResult:
    """Friendly, deterministic offline rubric grader for typed engineering explanations."""
    ans_clean = user_answer.strip()
    if len(ans_clean) < 4:
        return CheckResult(
            score_pct=0,
            verdict="Give it a quick try!",
            mode="Offline Smart Check",
            matched=[],
            missing=keywords[:],
            feedback="Type a short explanation in your own words first — even 1–2 sentences is awesome!",
            model_answer=model_answer,
        )

    ans_low = ans_clean.lower()
    matched: list[str] = []
    missing: list[str] = []
    for kw in keywords:
        parts = [p.strip().lower() for p in kw.split("|")]
        if any(p in ans_low for p in parts):
            matched.append(parts[0])
        else:
            missing.append(parts[0])

    kw_score = (len(matched) / len(keywords)) if keywords else 0.5
    u_tok = _tokenize(ans_clean)
    m_tok = _tokenize(model_answer)
    overlap = len(u_tok & m_tok) / max(1, min(len(m_tok), 12))
    raw = round(min(100.0, (0.72 * kw_score + 0.28 * min(1.0, overlap)) * 100))

    if raw >= 80:
        verdict = "Nailed it! Awesome explanation"
        fb = "You hit all the core engineering ideas clearly. Compare with the model answer below to polish terminology."
    elif raw >= 55:
        verdict = "Solid grasp — almost there!"
        fb = f"You got the right intuition! Mention {', '.join(missing[:3])} next time to make it exam-proof."
    else:
        verdict = "Good attempt — let's sharpen it"
        fb = f"No worries, this trips up lots of engineers! Key ideas to include: {', '.join(missing[:4])}."

    return CheckResult(
        score_pct=raw,
        verdict=verdict,
        mode="Offline Smart Check",
        matched=matched,
        missing=missing,
        feedback=fb,
        model_answer=model_answer,
    )


def fetch_wikipedia_summary(topic: str, timeout: int = 8) -> dict[str, Any]:
    """Fetch free, no-key-required extra engineering reading from Wikipedia API."""
    query = urllib.parse.quote(topic.strip())
    search_url = (
        f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={query}"
        "&srlimit=3&format=json"
    )
    req = urllib.request.Request(
        search_url,
        headers={"User-Agent": "FluidLabStudio/1.0 (Educational Desktop App)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        hits = data.get("query", {}).get("search", [])
        if not hits:
            return {"ok": False, "error": f"No online articles found for '{topic}'."}
        title = hits[0]["title"]
        sum_url = (
            "https://en.wikipedia.org/api/rest_v1/page/summary/"
            + urllib.parse.quote(title.replace(" ", "_"))
        )
        req2 = urllib.request.Request(
            sum_url,
            headers={"User-Agent": "FluidLabStudio/1.0 (Educational Desktop App)"},
        )
        with urllib.request.urlopen(req2, timeout=timeout) as resp2:
            sdata = json.loads(resp2.read().decode("utf-8"))
        return {
            "ok": True,
            "title": sdata.get("title", title),
            "summary": sdata.get("extract", ""),
            "url": sdata.get("content_urls", {}).get("desktop", {}).get("page", ""),
            "related": [h["title"] for h in hits[1:]],
        }
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return {"ok": False, "error": f"Offline or unreachable ({exc}). You can still use all built-in lessons!"}


def call_ai_tutor(
    *,
    provider: str,
    api_key: str,
    endpoint: str,
    model: str,
    prompt: str,
    timeout: int = 18,
) -> tuple[bool, str]:
    """
    Call an optional user-configured AI provider:
    - "gemini": Google Generative Language REST API
    - "openai": OpenAI-compatible /v1/chat/completions
    - "ollama": Local Ollama /api/generate (no key needed!)
    """
    try:
        if provider == "gemini":
            if not api_key:
                return False, "Add a Gemini API key in Online & Settings (or switch to Offline Smart Check)."
            m = model.strip() or "gemini-2.0-flash"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={urllib.parse.quote(api_key)}"
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return True, text.strip()

        if provider == "ollama":
            url = (endpoint.strip() or "http://localhost:11434").rstrip("/") + "/api/generate"
            m = model.strip() or "llama3.2"
            payload = {"model": m, "prompt": prompt, "stream": False}
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return True, str(data.get("response", "")).strip()

        # Default: OpenAI-compatible endpoint
        if not api_key and "localhost" not in endpoint:
            return False, "Add an API key in Online & Settings (or pick local Ollama / Offline Smart Check)."
        url = (endpoint.strip() or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
        m = model.strip() or "gpt-4o-mini"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        payload = {
            "model": m,
            "messages": [
                {"role": "system", "content": "You are a cheerful, clear mechanical & automation engineering tutor."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.4,
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return True, data["choices"][0]["message"]["content"].strip()

    except Exception as exc:
        return False, f"Online tutor call failed: {exc}"


def check_answer_online(
    *,
    provider: str,
    api_key: str,
    endpoint: str,
    model: str,
    question: str,
    user_answer: str,
    model_answer: str,
    keywords: list[str],
) -> CheckResult:
    """Grade a typed answer online via AI tutor, falling back cleanly to Offline Smart Check."""
    base = check_answer_offline(user_answer, model_answer, keywords)
    prompt = (
        f"Question: {question}\n"
        f"Reference answer: {model_answer}\n"
        f"Student's typed answer: {user_answer}\n\n"
        "Respond concisely in 3 short friendly bullet points:\n"
        "1. Score out of 100 and quick encouragement.\n"
        "2. What the student got right.\n"
        "3. One concrete tip to make the answer even stronger."
    )
    ok, text = call_ai_tutor(
        provider=provider,
        api_key=api_key,
        endpoint=endpoint,
        model=model,
        prompt=prompt,
    )
    if not ok:
        base.feedback = f"{text}\n\n(Used Offline Smart Check instead: {base.feedback})"
        return base

    m = re.search(r"\b(\d{1,3})\s*/\s*100\b", text)
    score = min(100, int(m.group(1))) if m else base.score_pct
    return CheckResult(
        score_pct=score,
        verdict="Graded by Online AI Tutor" if score >= 60 else "Online Tutor Coaching",
        mode="Online AI Tutor",
        matched=base.matched,
        missing=base.missing,
        feedback=text,
        model_answer=model_answer,
    )
