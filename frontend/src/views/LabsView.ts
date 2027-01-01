import { escapeHtml } from "../components/MathRender";
import type { LabManifest } from "../types";

export function renderLabsView(opts: {
  labs: LabManifest[];
  schema: Record<string, unknown>;
  onLaunchPreset: (presetId: string) => void;
}): HTMLElement {
  const wrap = document.createElement("div");
  wrap.className = "h-full overflow-y-auto px-7 py-6";

  wrap.innerHTML = `
    <div class="max-w-4xl mx-auto space-y-5 pb-12">
      <div class="pb-4 border-b" style="border-color: var(--border-subtle)">
        <div class="flex flex-wrap items-center gap-2 mb-1">
          <span class="badge badge-accent font-mono">Plugin Slot</span>
          <span class="badge font-mono">data/labs/*.json</span>
        </div>
        <h1 class="text-2xl font-bold tracking-tight">Hands-On Labs (Pluggable Manifests)</h1>
        <p class="text-xs mt-1" style="color: var(--text-secondary)">
          Labs are discovered dynamically from JSON manifests in <code>data/labs/</code> without modifying application code.
          No rigid grading locks — author your own experiments anytime!
        </p>
      </div>

      <div class="grid md:grid-cols-2 gap-4">
        ${opts.labs
          .map(
            (lab) => `
            <article class="surface border rounded-xl p-5 flex flex-col gap-3">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div class="flex flex-wrap gap-1.5">
                  <span class="badge badge-accent font-mono">Level ${lab.level}</span>
                  ${lab.domain ? `<span class="badge">${escapeHtml(lab.domain)}</span>` : ""}
                </div>
                ${lab.estimated_minutes ? `<span class="text-[10px] font-mono" style="color:var(--text-muted)">~${lab.estimated_minutes} min</span>` : ""}
              </div>
              <h2 class="text-base font-bold leading-snug">${escapeHtml(lab.title)}</h2>
              <ul class="list-disc list-inside text-xs space-y-1" style="color: var(--text-secondary)">
                ${lab.objectives.map((o) => `<li>${escapeHtml(o)}</li>`).join("")}
              </ul>
              ${
                lab.expected_telemetry_assertions?.length
                  ? `<div class="rounded-lg p-2.5 border text-[11px]" style="background: var(--bg-app); border-color: var(--border-subtle)">
                       <div class="font-mono text-[10px] uppercase mb-1" style="color: var(--text-muted)">Optional Telemetry Hints</div>
                       ${lab.expected_telemetry_assertions
                         .map(
                           (a) => `<div class="font-mono" style="color: var(--ok)">• ${escapeHtml(a.label)} (${escapeHtml(a.metric)} ${escapeHtml(a.operator)} ${a.value} ${escapeHtml(a.unit)})</div>`,
                         )
                         .join("")}
                     </div>`
                  : ""
              }
              <p class="text-[11px]" style="color: var(--text-muted)">${escapeHtml(lab.notes)}</p>
              <div class="mt-auto pt-2 flex items-center justify-between">
                <div class="flex flex-wrap gap-1">
                  ${(lab.standards ?? []).map((s) => `<span class="badge font-mono text-[10px]">${escapeHtml(s)}</span>`).join("")}
                </div>
                <button data-launch="${escapeHtml(lab.starter_circuit)}" class="btn btn-primary text-xs">Open in Sim Lab</button>
              </div>
            </article>`,
          )
          .join("")}
      </div>

      <section class="rounded-xl p-5 border space-y-2.5" style="background: var(--bg-surface); border-color: var(--border-strong); border-style: dashed;">
        <div class="text-xs font-mono uppercase tracking-wider font-bold" style="color: var(--accent)">
          Coming Soon / Add Your Custom Lab
        </div>
        <p class="text-xs leading-relaxed" style="color: var(--text-secondary)">
          Drop any JSON file validating against <code>data/labs/lab_schema.json</code> into <code>data/labs/</code>.
          Full guide available in <code>docs/EXTENDING_LABS.md</code>.
        </p>
        <pre class="text-[11px] font-mono p-3 rounded-lg overflow-x-auto border"
          style="background: var(--bg-app); border-color: var(--border-subtle); color: var(--text-secondary)">${escapeHtml(JSON.stringify(opts.schema, null, 2).slice(0, 750))}...</pre>
      </section>
    </div>
  `;

  wrap.querySelectorAll("[data-launch]").forEach((btn) => {
    btn.addEventListener("click", () => {
      opts.onLaunchPreset(btn.getAttribute("data-launch") || "preset_basic_5_2");
    });
  });

  return wrap;
}
