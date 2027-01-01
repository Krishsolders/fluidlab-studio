import { escapeHtml, renderTex } from "../components/MathRender";
import { Icons } from "../components/Icons";
import { renderIsoSymbol } from "../components/SymbolSvg";
import type { LevelDoc, PortNotation, SymbolSpec, UserNote } from "../types";

export function renderLearnView(opts: {
  levels: LevelDoc[];
  symbols: SymbolSpec[];
  notes: UserNote[];
  activeLevel: number;
  activeModuleId: string;
  onSelectLevel: (lvl: number) => void;
  onSelectModule: (modId: string) => void;
  onSaveNote: (moduleId: string, content: string, bookmarked: boolean) => Promise<void>;
  onJumpCalc: (calcId: string) => void;
  onJumpSim: () => void;
}): HTMLElement {
  const wrap = document.createElement("div");
  wrap.className = "h-full flex overflow-hidden";

  const currentLevel = opts.levels.find((l) => l.level === opts.activeLevel) ?? opts.levels[0];
  const currentMod =
    currentLevel.modules.find((m) => m.id === opts.activeModuleId) ?? currentLevel.modules[0];
  const savedNote = opts.notes.find((n) => n.module_id === currentMod.id);
  let bookmarked = savedNote?.bookmarked ?? false;
  let symNotation: PortNotation = "pneumatic";

  const levelRail = document.createElement("div");
  levelRail.className = "w-72 border-r panel overflow-y-auto p-3 flex flex-col gap-3 shrink-0";
  levelRail.innerHTML = `
    <div>
      <div class="text-[11px] font-mono uppercase tracking-wider" style="color: var(--text-muted)">
        Open 5-Level Curriculum
      </div>
      <div class="text-[11px] mt-0.5" style="color: var(--text-secondary)">
        All levels freely accessible — no locks or gates.
      </div>
    </div>
    ${opts.levels
      .map((lvl) => {
        const isCurrentLvl = lvl.level === currentLevel.level;
        return `
          <div class="rounded-lg border p-2.5" style="background: ${isCurrentLvl ? "var(--bg-surface)" : "transparent"}; border-color: ${isCurrentLvl ? "var(--border-strong)" : "var(--border-subtle)"}">
            <button data-lvl="${lvl.level}" class="w-full text-left cursor-pointer">
              <div class="flex items-center justify-between gap-2">
                <span class="badge badge-accent font-mono">L${lvl.level}</span>
                <span class="text-[10px] font-mono" style="color: var(--ok)">OPEN</span>
              </div>
              <div class="text-xs font-bold mt-1.5 leading-snug">${escapeHtml(lvl.title)}</div>
            </button>
            ${
              isCurrentLvl
                ? `<div class="mt-2 pt-2 border-t flex flex-col gap-1" style="border-color: var(--border-subtle)">
                     ${lvl.modules
                       .map((m) => {
                         const active = m.id === currentMod.id;
                         const isBm = opts.notes.some((n) => n.module_id === m.id && n.bookmarked);
                         return `
                           <button data-mod="${m.id}" class="text-left text-[11px] px-2 py-1.5 rounded flex items-center justify-between gap-1 cursor-pointer"
                             style="background: ${active ? "var(--accent-soft)" : "transparent"}; color: ${active ? "var(--accent)" : "var(--text-secondary)"};">
                             <span class="truncate">${escapeHtml(m.title)}</span>
                             ${isBm ? `<span style="color: var(--accent-2)">★</span>` : ""}
                           </button>
                         `;
                       })
                       .join("")}
                   </div>`
                : ""
            }
          </div>
        `;
      })
      .join("")}
  `;

  levelRail.querySelectorAll("[data-lvl]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const lvlNum = Number(btn.getAttribute("data-lvl"));
      opts.onSelectLevel(lvlNum);
    });
  });
  levelRail.querySelectorAll("[data-mod]").forEach((btn) => {
    btn.addEventListener("click", () => {
      opts.onSelectModule(btn.getAttribute("data-mod") || "");
    });
  });

  const main = document.createElement("div");
  main.className = "flex-1 overflow-y-auto px-7 py-6";
  main.innerHTML = `
    <div class="max-w-4xl mx-auto flex flex-col gap-5 pb-12">
      <!-- Header -->
      <div class="flex flex-wrap items-start justify-between gap-3 pb-4 border-b" style="border-color: var(--border-subtle)">
        <div class="space-y-1.5">
          <div class="flex flex-wrap items-center gap-2">
            <span class="badge badge-accent font-mono">Level ${currentLevel.level}</span>
            <span class="badge font-mono">${escapeHtml(currentMod.pdf_ref)}</span>
            ${currentMod.standards.map((s) => `<span class="badge">${escapeHtml(s)}</span>`).join("")}
          </div>
          <h1 class="text-2xl font-bold tracking-tight">${escapeHtml(currentMod.title)}</h1>
          <p class="text-sm" style="color: var(--text-secondary)">${escapeHtml(currentMod.summary)}</p>
        </div>
        <div class="flex items-center gap-2">
          <button data-bookmark class="btn" title="Bookmark module">
            ${Icons.bookmark(bookmarked)} <span>${bookmarked ? "Saved" : "Bookmark"}</span>
          </button>
          ${
            currentMod.calculator_id
              ? `<button data-jump-calc="${currentMod.calculator_id}" class="btn">Open Calculator</button>`
              : ""
          }
          <button data-jump-sim class="btn btn-primary">Open Lab</button>
        </div>
      </div>

      <!-- Theory Sections -->
      <div class="grid gap-4">
        ${currentMod.sections
          .map(
            (sec) => `
              <section class="surface border rounded-xl p-5 space-y-2">
                <h2 class="text-base font-bold">${escapeHtml(sec.heading)}</h2>
                <p class="text-sm leading-relaxed" style="color: var(--text-secondary)">${escapeHtml(sec.body)}</p>
              </section>
            `,
          )
          .join("")}
      </div>

      <!-- Equations -->
      ${
        currentMod.formulas && currentMod.formulas.length
          ? `<section class="surface border rounded-xl p-5 space-y-3">
               <div class="text-xs font-mono uppercase tracking-wider" style="color: var(--accent)">Key Equations (KaTeX)</div>
               <div class="grid gap-3">
                 ${currentMod.formulas
                   .map(
                     (f) => `
                       <div class="rounded-lg p-3 border" style="background: var(--bg-app); border-color: var(--border-subtle)">
                         <div class="text-[11px] font-semibold mb-1" style="color: var(--text-muted)">${escapeHtml(f.label)}</div>
                         <div class="text-sm overflow-x-auto">${renderTex(f.latex, true)}</div>
                       </div>
                     `,
                   )
                   .join("")}
               </div>
             </section>`
          : ""
      }

      <!-- Comparison Table -->
      ${
        currentMod.table
          ? `<section class="surface border rounded-xl p-5 space-y-3">
               <div class="text-xs font-mono uppercase tracking-wider" style="color: var(--text-muted)">${escapeHtml(currentMod.table.caption)}</div>
               <div class="overflow-x-auto">
                 <table class="w-full text-xs border-collapse">
                   <thead>
                     <tr style="border-bottom: 1px solid var(--border-strong); color: var(--text-primary)">
                       ${currentMod.table.headers.map((h) => `<th class="text-left py-2 px-3 font-semibold">${escapeHtml(h)}</th>`).join("")}
                     </tr>
                   </thead>
                   <tbody>
                     ${currentMod.table.rows
                       .map(
                         (row) => `<tr style="border-bottom: 1px solid var(--border-subtle); color: var(--text-secondary)">
                           ${row.map((c) => `<td class="py-2 px-3">${escapeHtml(c)}</td>`).join("")}
                         </tr>`,
                       )
                       .join("")}
                   </tbody>
                 </table>
               </div>
             </section>`
          : ""
      }

      <!-- Real-World Industrial Example -->
      <section class="rounded-xl p-4 border" style="background: rgba(52, 211, 153, 0.08); border-color: rgba(52, 211, 153, 0.3)">
        <div class="text-[11px] font-mono uppercase tracking-wider font-bold mb-1" style="color: var(--ok)">
          Real-World Industrial Application
        </div>
        <p class="text-sm leading-relaxed">${escapeHtml(currentMod.real_world)}</p>
      </section>

      <!-- Level 2 Interactive Symbol Inspector -->
      ${
        currentLevel.level === 2
          ? `<section class="surface border rounded-xl p-5 space-y-3">
               <div class="flex flex-wrap items-center justify-between gap-2">
                 <div>
                   <div class="text-xs font-mono uppercase tracking-wider" style="color: var(--accent)">Interactive ISO 1219 / IS 7513 Symbol Inspector</div>
                   <div class="text-xs" style="color: var(--text-muted)">Toggle between pneumatic numeric ports (ISO 5599) and hydraulic letter ports (ISO 1219).</div>
                 </div>
                 <button data-sym-notation class="btn font-mono text-xs">
                   Notation: ${symNotation === "pneumatic" ? "ISO 5599 (1,2,3,4,5)" : "ISO 1219 (P,T,A,B)"}
                 </button>
               </div>
               <div id="symbol-grid" class="grid sm:grid-cols-2 lg:grid-cols-3 gap-3"></div>
             </section>`
          : ""
      }

      <!-- Research Spotlight -->
      <section class="rounded-xl p-5 border space-y-2.5" style="background: var(--accent-soft); border-color: rgba(56, 189, 248, 0.35)">
        <div class="text-[11px] font-mono uppercase tracking-wider font-bold" style="color: var(--accent)">
          Further Reading &amp; Research Spotlight — Level ${currentLevel.level}
        </div>
        <div class="text-base font-bold">${escapeHtml(currentLevel.research_spotlight.title)}</div>
        <p class="text-xs leading-relaxed" style="color: var(--text-secondary)">${escapeHtml(currentLevel.research_spotlight.summary)}</p>
        <ul class="list-disc list-inside text-xs space-y-1" style="color: var(--text-secondary)">
          ${currentLevel.research_spotlight.themes.map((t) => `<li>${escapeHtml(t)}</li>`).join("")}
        </ul>
      </section>

      <!-- Personal Notes (Offline SQLite / localStorage) -->
      <section class="surface border rounded-xl p-5 space-y-2">
        <div class="flex items-center justify-between">
          <div class="text-xs font-mono uppercase tracking-wider" style="color: var(--text-muted)">Personal Study Notes (Offline)</div>
          <span data-note-status class="text-[11px] font-mono" style="color: var(--ok)"></span>
        </div>
        <textarea data-note-input rows="3" placeholder="Write formulas, exam cues, or lab observations for this module..."
          class="w-full rounded-lg p-3 text-xs border focus:outline-none"
          style="background: var(--bg-app); border-color: var(--border-strong); color: var(--text-primary)">${escapeHtml(savedNote?.content ?? "")}</textarea>
        <div class="flex justify-end">
          <button data-save-note class="btn">Save Note</button>
        </div>
      </section>
    </div>
  `;

  const paintSymbols = () => {
    const grid = main.querySelector("#symbol-grid");
    if (!grid) return;
    grid.innerHTML = opts.symbols
      .map(
        (s) => `
        <div class="rounded-lg p-3 border flex flex-col gap-2" style="background: var(--bg-app); border-color: var(--border-subtle)">
          <div class="h-16 flex items-center justify-center rounded" style="background: var(--canvas-bg)">
            ${renderIsoSymbol(s.id, { notation: symNotation, mini: true })}
          </div>
          <div>
            <div class="text-xs font-bold leading-snug">${escapeHtml(s.name)}</div>
            <div class="text-[10px] font-mono mt-0.5" style="color: var(--accent)">${escapeHtml(s.iso_ref)} • ${escapeHtml(s.bis_ref)}</div>
          </div>
          <div class="text-[11px] leading-snug" style="color: var(--text-secondary)">${escapeHtml(s.description)}</div>
          <div class="flex flex-wrap gap-1 mt-auto">
            ${(symNotation === "pneumatic" ? s.pneumatic_ports : s.hydraulic_ports)
              .map((p) => `<span class="badge font-mono">${escapeHtml(p)}</span>`)
              .join("")}
          </div>
        </div>`,
      )
      .join("");
  };
  paintSymbols();

  main.querySelector("[data-sym-notation]")?.addEventListener("click", (e) => {
    symNotation = symNotation === "pneumatic" ? "hydraulic" : "pneumatic";
    (e.currentTarget as HTMLButtonElement).textContent =
      `Notation: ${symNotation === "pneumatic" ? "ISO 5599 (1,2,3,4,5)" : "ISO 1219 (P,T,A,B)"}`;
    paintSymbols();
  });

  main.querySelector("[data-jump-calc]")?.addEventListener("click", (e) => {
    const cid = (e.currentTarget as HTMLButtonElement).getAttribute("data-jump-calc") || "pascal";
    opts.onJumpCalc(cid);
  });
  main.querySelector("[data-jump-sim]")?.addEventListener("click", opts.onJumpSim);

  const noteInput = main.querySelector("[data-note-input]") as HTMLTextAreaElement;
  const noteStatus = main.querySelector("[data-note-status]") as HTMLElement;
  const bmBtn = main.querySelector("[data-bookmark]") as HTMLButtonElement;

  const persist = async (msg: string) => {
    await opts.onSaveNote(currentMod.id, noteInput.value, bookmarked);
    noteStatus.textContent = msg;
    setTimeout(() => (noteStatus.textContent = ""), 2000);
  };

  bmBtn.addEventListener("click", async () => {
    bookmarked = !bookmarked;
    bmBtn.innerHTML = `${Icons.bookmark(bookmarked)} <span>${bookmarked ? "Saved" : "Bookmark"}</span>`;
    await persist(bookmarked ? "Bookmarked" : "Bookmark removed");
  });

  main.querySelector("[data-save-note]")?.addEventListener("click", () => persist("Saved offline ✓"));

  wrap.appendChild(levelRail);
  wrap.appendChild(main);
  return wrap;
}
