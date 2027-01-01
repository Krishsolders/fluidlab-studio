"""
Zero-API-key Online Study Boost for FluidLab Studio!
Uses legitimate, free, public REST APIs (NO API key required, NO scraping/CAPTCHAs):
  1. Wikipedia REST & Search API — rich explanations + auto-generated Q&A!
  2. DuckDuckGo Instant Answer API — quick concept facts & related references!
  3. OpenAlex Scholarly API — real peer-reviewed fluid power research papers!
  4. One-click system browser links for Google / Google Scholar / YouTube diagrams.

Works 100% offline by default (Offline Smart Check + built-in Q&A bank).
Optional user-supplied AI key / local Ollama remains supported as an extra bonus.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from dataclasses import dataclass
from typing import Any

UA = "FluidLabStudio/1.1 (Educational Engineering Desktop App)"


@dataclass
class CheckResult:
    score_pct: int
    verdict: str
    mode: str
    matched: list[str]
    missing: list[str]
    feedback: str
    model_answer: str


def _http_get_json(url: str, timeout: int = 8) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _tokenize(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) >= 3}


def open_google_search(query: str, *, scholar: bool = False) -> None:
    """Open user's default browser cleanly on Google or Google Scholar."""
    q = urllib.parse.quote_plus(query)
    url = f"https://scholar.google.com/scholar?q={q}" if scholar else f"https://www.google.com/search?q={q}"
    webbrowser.open(url)


def open_youtube_diagrams(query: str) -> None:
    q = urllib.parse.quote_plus(f"{query} animation explained")
    webbrowser.open(f"https://www.youtube.com/results?search_query={q}")


def check_answer_offline(
    user_answer: str,
    model_answer: str,
    keywords: list[str],
) -> CheckResult:
    ans_clean = user_answer.strip()
    if len(ans_clean) < 4:
        return CheckResult(
            score_pct=0,
            verdict="Give it a quick try!",
            mode="Offline Smart Check",
            matched=[],
            missing=keywords[:],
            feedback="Type 1–2 short sentences in your own words first!",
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
        fb = "You nailed the core engineering concepts clearly! Compare with the model answer below to polish terminology."
    elif raw >= 55:
        verdict = "Solid grasp — almost there!"
        fb = f"Great intuition! Add {', '.join(missing[:3])} next time to make it exam-proof."
    else:
        verdict = "Good attempt — let's sharpen it"
        fb = f"No stress! Key ideas to mention: {', '.join(missing[:4])}."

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
    """Keyless Wikipedia REST lookup."""
    query = urllib.parse.quote(topic.strip())
    search_url = (
        f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={query}"
        "&srlimit=4&format=json"
    )
    try:
        data = _http_get_json(search_url, timeout=timeout)
        hits = data.get("query", {}).get("search", [])
        if not hits:
            return {"ok": False, "error": f"No Wikipedia articles found for '{topic}'."}
        title = hits[0]["title"]
        sum_url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.replace(" ", "_"))
        sdata = _http_get_json(sum_url, timeout=timeout)
        return {
            "ok": True,
            "title": sdata.get("title", title),
            "summary": sdata.get("extract", ""),
            "url": sdata.get("content_urls", {}).get("desktop", {}).get("page", ""),
            "related": [h["title"] for h in hits[1:]],
        }
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return {"ok": False, "error": f"Could not reach Wikipedia ({exc})."}


def fetch_ddg_instant(topic: str, timeout: int = 8) -> dict[str, Any]:
    """Keyless DuckDuckGo Instant Answer API."""
    q = urllib.parse.quote_plus(topic.strip())
    url = f"https://api.duckduckgo.com/?q={q}&format=json&no_html=1&skip_disambig=1"
    try:
        data = _http_get_json(url, timeout=timeout)
        abstract = str(data.get("AbstractText") or "").strip()
        related = []
        for rt in data.get("RelatedTopics", [])[:5]:
            if isinstance(rt, dict) and rt.get("Text"):
                related.append(rt["Text"][:140])
        return {
            "ok": bool(abstract or related),
            "abstract": abstract,
            "source_url": str(data.get("AbstractURL") or ""),
            "related": related,
        }
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return {"ok": False, "error": str(exc)}


def fetch_openalex_papers(topic: str, limit: int = 4, timeout: int = 8) -> list[dict[str, str]]:
    """Keyless OpenAlex scholarly paper lookup for real fluid-power research links!"""
    q = urllib.parse.quote(topic.strip())
    url = f"https://api.openalex.org/works?filter=title_and_abstract.search:{q}&per-page={limit}"
    try:
        data = _http_get_json(url, timeout=timeout)
        papers = []
        for w in data.get("results", []):
            title = str(w.get("title") or "").strip()
            year = str(w.get("publication_year") or "")
            cites = str(w.get("cited_by_count") or 0)
            link = str(w.get("doi") or w.get("id") or "")
            if title:
                papers.append({"title": title, "year": year, "cites": cites, "url": link})
        return papers
    except Exception:
        return []


def fetch_keyless_qa_from_web(topic: str, timeout: int = 8) -> dict[str, Any]:
    """
    Generate a brand-new practice Question + Model Answer + Keyword Rubric directly
    from FREE keyless public web knowledge (Wikipedia + DuckDuckGo) — NO API KEY needed!
    """
    wiki = fetch_wikipedia_summary(topic, timeout=timeout)
    if not wiki.get("ok") or not wiki.get("summary"):
        ddg = fetch_ddg_instant(topic, timeout=timeout)
        if not ddg.get("ok") or not ddg.get("abstract"):
            return {
                "ok": False,
                "error": wiki.get("error", "No public online summary found right now. Try a clearer topic like 'hydraulic pump' or 'Pascal law'."),
            }
        title = topic.strip().title()
        summary = ddg["abstract"]
        source_url = ddg.get("source_url", "")
    else:
        title = wiki["title"]
        summary = wiki["summary"]
        source_url = wiki.get("url", "")

    # Extract key domain words for smart offline/online grading rubric
    stop = {
        "the", "and", "for", "with", "that", "this", "from", "are", "was", "were",
        "into", "used", "using", "such", "also", "have", "has", "been", "which",
        "when", "more", "than", "their", "they", "will", "would", "can", "may",
    }
    words = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z\-]{4,}", summary)]
    freq: dict[str, int] = {}
    for w in words:
        if w not in stop:
            freq[w] = freq.get(w, 0) + 1
    keywords = [k for k, _ in sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))[:6]]
    if len(keywords) < 3:
        keywords = [w.lower() for w in re.findall(r"[A-Za-z]{4,}", title)][:4] or ["pressure", "fluid"]

    # Trim model answer to crisp 2–3 sentences
    sentences = re.split(r"(?<=[.!?])\s+", summary.strip())
    model_ans = " ".join(sentences[:3]).strip()
    question = f"Explain '{title}' in your own words — how does it work and where is it used in fluid power / engineering?"

    return {
        "ok": True,
        "topic": title,
        "question": question,
        "model_answer": model_ans,
        "keywords": keywords,
        "source_url": source_url,
    }


def call_ai_tutor(
    *,
    provider: str,
    api_key: str,
    endpoint: str,
    model: str,
    prompt: str,
    timeout: int = 18,
) -> tuple[bool, str]:
    """Optional bonus AI tutor (never required — keyless Wikipedia/DDG/OpenAlex work without any key)."""
    try:
        if provider == "gemini":
            if not api_key:
                return False, "No API key set — use the free keyless Web Q&A or Offline Smart Check anytime!"
            m = model.strip() or "gemini-2.0-flash"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={urllib.parse.quote(api_key)}"
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return True, data["candidates"][0]["content"]["parts"][0]["text"].strip()

        if provider == "ollama":
            url = (endpoint.strip() or "http://localhost:11434").rstrip("/") + "/api/generate"
            m = model.strip() or "llama3.2"
            req = urllib.request.Request(url, data=json.dumps({"model": m, "prompt": prompt, "stream": False}).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return True, str(data.get("response", "")).strip()

        if not api_key and "localhost" not in endpoint:
            return False, "No API key set — use the free keyless Web Q&A or Offline Smart Check anytime!"
        url = (endpoint.strip() or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        payload = {
            "model": model.strip() or "gpt-4o-mini",
            "messages": [{"role": "system", "content": "You are a cheerful, clear engineering tutor."}, {"role": "user", "content": prompt}],
            "temperature": 0.4,
        }
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return True, data["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        return False, f"Online call failed: {exc}"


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
    base = check_answer_offline(user_answer, model_answer, keywords)
    if not api_key and provider != "ollama":
        base.feedback += "\n\n💡 Tip: No API key is required for our Offline Smart Check or free Wikipedia/DuckDuckGo Q&A generator!"
        return base
    prompt = (
        f"Question: {question}\nReference: {model_answer}\nStudent answer: {user_answer}\n\n"
        "Respond in 3 short encouraging bullets: score /100, what was right, and one concrete tip."
    )
    ok, text = call_ai_tutor(provider=provider, api_key=api_key, endpoint=endpoint, model=model, prompt=prompt)
    if not ok:
        base.feedback = f"{text}\n\n(Used Offline Smart Check: {base.feedback})"
        return base
    m = re.search(r"\b(\d{1,3})\s*/\s*100\b", text)
    score = min(100, int(m.group(1))) if m else base.score_pct
    return CheckResult(score_pct=score, verdict="Graded by Online AI Tutor", mode="Online AI Tutor", matched=base.matched, missing=base.missing, feedback=text, model_answer=model_answer)
