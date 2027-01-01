import { escapeHtml } from "../components/MathRender";
import { Api, isDesktopTauri } from "../services/api";

export function renderResourcesView(): HTMLElement {
  const wrap = document.createElement("div");
  wrap.className = "h-full overflow-y-auto px-7 py-6";

  const extract = Api.getPdfExtract();

  const standards = [
    ["ISO 1219-1 / 1219-2", "BIS IS 7513", "Fluid power graphic symbols & circuit diagrams"],
    ["ISO 5599", "BIS IS 12994", "Pneumatic port numbering (1, 2, 3, 4, 5, 12, 14)"],
    ["ISO 1219 (Hyd)", "BIS IS 7513", "Hydraulic port lettering (P, T, A, B, X, Y, L)"],
    ["IEC 60617", "BIS IS 12032", "Electrical control symbols, relays & contact numbering"],
    ["ISO 3448", "BIS IS 9466", "ISO VG industrial liquid lubricant viscosity grades (@ 40 °C)"],
    ["ISO 4413 / ISO 4414", "BIS Safety", "General rules & safety requirements for hydraulic/pneumatic systems"],
    ["IEC 61131-3", "International", "PLC languages & scan cycle (bridge via VirtualIOBus)"],
  ];

  wrap.innerHTML = `
    <div class="max-w-4xl mx-auto space-y-5 pb-12">
      <div class="flex flex-wrap items-center justify-between gap-3 pb-4 border-b" style="border-color: var(--border-subtle)">
        <div>
          <h1 class="text-2xl font-bold tracking-tight">Standards, PDF Backbone &amp; Sync</h1>
          <p class="text-xs mt-1" style="color: var(--text-secondary)">
            Runtime Mode: <span class="font-mono font-semibold" style="color: var(--accent)">${isDesktopTauri() ? "Tauri v2 Desktop (SQLite + Rust Core)" : "Browser Preview (Embedded Seed + localStorage)"}</span>
          </p>
        </div>
        <button data-sync class="btn text-xs">Check Optional Online Sync</button>
      </div>

      <div data-sync-msg class="hidden rounded-lg p-3 border text-xs" style="background: rgba(52,211,153,0.1); border-color: rgba(52,211,153,0.35); color: var(--ok)"></div>

      <section class="surface border rounded-xl p-5 space-y-3">
        <div class="text-xs font-mono uppercase tracking-wider" style="color: var(--accent)">BIS / ISO / IEC Standards Alignment</div>
        <div class="overflow-x-auto">
          <table class="w-full text-xs border-collapse">
            <thead>
              <tr style="border-bottom: 1px solid var(--border-strong)">
                <th class="text-left py-2 px-3">International</th>
                <th class="text-left py-2 px-3">Indian Standard (BIS)</th>
                <th class="text-left py-2 px-3">Scope</th>
              </tr>
            </thead>
            <tbody>
              ${standards
                .map(
                  (r) => `<tr style="border-bottom: 1px solid var(--border-subtle); color: var(--text-secondary)">
                    <td class="py-2 px-3 font-mono font-semibold" style="color: var(--text-primary)">${escapeHtml(r[0])}</td>
                    <td class="py-2 px-3 font-mono">${escapeHtml(r[1])}</td>
                    <td class="py-2 px-3">${escapeHtml(r[2])}</td>
                  </tr>`,
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </section>

      <section class="surface border rounded-xl p-5 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="text-xs font-mono uppercase tracking-wider" style="color: var(--accent)">Ingested Local Academic PDFs (Read-Only)</div>
          <span class="badge font-mono">${extract.total_pdfs} PDFs • ${extract.total_pages} pages</span>
        </div>
        <div class="grid gap-2.5">
          ${extract.documents
            .map(
              (doc) => `
              <div class="rounded-lg p-3 border text-xs space-y-1" style="background: var(--bg-app); border-color: var(--border-subtle)">
                <div class="flex flex-wrap items-center justify-between gap-2">
                  <span class="font-bold font-mono">${escapeHtml(doc.file)}</span>
                  <span class="badge font-mono">${doc.pages} pp • ${doc.components_detected.length} topics</span>
                </div>
                ${doc.lectures.length ? `<div style="color: var(--text-secondary)"><strong>Lectures:</strong> ${escapeHtml(doc.lectures.slice(0, 6).join(" • "))}</div>` : ""}
                ${doc.sequences.length ? `<div class="font-mono text-[11px]" style="color: var(--accent)"><strong>Sequences:</strong> ${escapeHtml(doc.sequences.join(", "))}</div>` : ""}
              </div>`,
            )
            .join("")}
        </div>
      </section>
    </div>
  `;

  wrap.querySelector("[data-sync]")?.addEventListener("click", async () => {
    const res = await Api.syncOnlineResources();
    const box = wrap.querySelector("[data-sync-msg]") as HTMLElement;
    box.classList.remove("hidden");
    box.textContent = `[${res.status}] ${res.message}`;
  });

  return wrap;
}
