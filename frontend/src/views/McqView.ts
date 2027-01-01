import { escapeHtml } from "../components/MathRender";
import type { McqItem, McqProgress } from "../types";

export function renderMcqView(opts: {
  mcqs: McqItem[];
  progress: McqProgress[];
  onRecordAttempt: (mcqId: string, level: number, correct: boolean) => Promise<void>;
}): HTMLElement {
  const wrap = document.createElement("div");
  wrap.className = "h-full overflow-y-auto px-7 py-6";

  let filterLevel = 0; // 0 = all
  let shuffled = [...opts.mcqs];
  let selectedMap = new Map<string, number>();

  const render = () => {
    const items = filterLevel === 0 ? shuffled : shuffled.filter((m) => m.level === filterLevel);
    const totalAttempted = opts.progress.length;
    const totalCorrect = opts.progress.filter((p) => p.correct).length;

    wrap.innerHTML = `
      <div class="max-w-4xl mx-auto space-y-5 pb-12">
        <div class="flex flex-wrap items-center justify-between gap-3 pb-4 border-b" style="border-color: var(--border-subtle)">
          <div>
            <h1 class="text-2xl font-bold tracking-tight">Topic-Tagged MCQ Bank</h1>
            <p class="text-xs mt-1" style="color: var(--text-secondary)">
              Self-assessment only — scores never lock curriculum levels. BIS/ISO/IEC references shown after each answer.
            </p>
          </div>
          <div class="flex items-center gap-2">
            <span class="badge badge-ok font-mono">Score: ${totalCorrect}/${totalAttempted}</span>
            <button data-shuffle class="btn text-xs">Shuffle Order</button>
          </div>
        </div>

        <div class="flex flex-wrap gap-1.5">
          ${[0, 1, 2, 3, 4, 5]
            .map(
              (lv) => `
              <button data-fl="${lv}" class="btn text-xs ${lv === filterLevel ? "btn-primary" : ""}">
                ${lv === 0 ? "All Levels" : `Level ${lv}`}
              </button>`,
            )
            .join("")}
        </div>

        <div class="space-y-4">
          ${items
            .map((q, idx) => {
              const chosen = selectedMap.get(q.id);
              const answered = chosen !== undefined;
              return `
                <article class="surface border rounded-xl p-5 space-y-3">
                  <div class="flex flex-wrap items-center justify-between gap-2">
                    <div class="flex items-center gap-1.5">
                      <span class="badge badge-accent font-mono">Q${idx + 1} • L${q.level}</span>
                      ${q.standards.map((s) => `<span class="badge font-mono">${escapeHtml(s)}</span>`).join("")}
                    </div>
                    <span class="text-[10px] font-mono" style="color: var(--text-muted)">${escapeHtml(q.module_id)}</span>
                  </div>
                  <div class="text-sm font-semibold leading-snug">${escapeHtml(q.question)}</div>
                  <div class="grid sm:grid-cols-2 gap-2">
                    ${q.options
                      .map((opt, oi) => {
                        let style = `background: var(--bg-app); border-color: var(--border-subtle); color: var(--text-primary);`;
                        if (answered) {
                          if (oi === q.correct_index) {
                            style = `background: rgba(52,211,153,0.16); border-color: var(--ok); color: var(--ok);`;
                          } else if (oi === chosen) {
                            style = `background: rgba(248,113,113,0.16); border-color: var(--danger); color: var(--danger);`;
                          }
                        }
                        return `
                          <button data-q="${q.id}" data-oi="${oi}" class="text-left text-xs px-3 py-2.5 rounded-lg border cursor-pointer transition-all"
                            style="${style}">
                            <span class="font-mono mr-1.5 opacity-70">${String.fromCharCode(65 + oi)}.</span>${escapeHtml(opt)}
                          </button>`;
                      })
                      .join("")}
                  </div>
                  ${
                    answered
                      ? `<div class="rounded-lg p-3 text-xs border leading-relaxed"
                           style="background: var(--bg-panel); border-color: ${chosen === q.correct_index ? "rgba(52,211,153,0.4)" : "rgba(248,113,113,0.4)"}; color: var(--text-secondary)">
                           <strong style="color: ${chosen === q.correct_index ? "var(--ok)" : "var(--danger)"}">
                             ${chosen === q.correct_index ? "Correct ✓" : "Review Explanation"}
                           </strong> — ${escapeHtml(q.explanation)}
                         </div>`
                      : ""
                  }
                </article>
              `;
            })
            .join("")}
        </div>
      </div>
    `;

    wrap.querySelectorAll("[data-fl]").forEach((btn) => {
      btn.addEventListener("click", () => {
        filterLevel = Number(btn.getAttribute("data-fl"));
        render();
      });
    });

    wrap.querySelector("[data-shuffle]")?.addEventListener("click", () => {
      shuffled = [...shuffled].sort(() => Math.random() - 0.5);
      render();
    });

    wrap.querySelectorAll("[data-q]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const qid = btn.getAttribute("data-q")!;
        const oi = Number(btn.getAttribute("data-oi"));
        const item = opts.mcqs.find((m) => m.id === qid);
        if (!item) return;
        selectedMap.set(qid, oi);
        const correct = oi === item.correct_index;
        await opts.onRecordAttempt(qid, item.level, correct);
        const ex = opts.progress.find((p) => p.mcq_id === qid);
        if (ex) ex.correct = correct;
        else opts.progress.push({ mcq_id: qid, level: item.level, correct });
        render();
      });
    });
  };

  render();
  return wrap;
}
