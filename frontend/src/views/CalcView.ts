import { renderTex } from "../components/MathRender";

export function renderCalcView(initialCalc = "pascal"): HTMLElement {
  const wrap = document.createElement("div");
  wrap.className = "h-full overflow-y-auto px-7 py-6";

  const cards = [
    { id: "pascal", label: "Pascal's Law" },
    { id: "continuity", label: "Continuity Q = Av" },
    { id: "reynolds", label: "Reynolds & ISO VG" },
    { id: "accumulator", label: "Accumulator Sizing" },
  ];

  let active = cards.some((c) => c.id === initialCalc) ? initialCalc : "pascal";

  const render = () => {
    wrap.innerHTML = `
      <div class="max-w-4xl mx-auto space-y-5 pb-12">
        <div class="pb-4 border-b" style="border-color: var(--border-subtle)">
          <h1 class="text-2xl font-bold tracking-tight">Interactive Sizing &amp; Unit Calculators</h1>
          <p class="text-xs mt-1" style="color: var(--text-secondary)">
            Live offline engineering calculators aligned with ISO 3448 / IS 9466, ISO 4413, and Unit 1–4 theory.
          </p>
        </div>

        <div class="flex flex-wrap gap-2">
          ${cards
            .map(
              (c) => `<button data-tab-c="${c.id}" class="btn text-xs ${c.id === active ? "btn-primary" : ""}">${c.label}</button>`,
            )
            .join("")}
        </div>

        <div data-calc-body class="surface border rounded-xl p-6 space-y-4"></div>
      </div>
    `;

    wrap.querySelectorAll("[data-tab-c]").forEach((btn) => {
      btn.addEventListener("click", () => {
        active = btn.getAttribute("data-tab-c") || "pascal";
        render();
      });
    });

    const body = wrap.querySelector("[data-calc-body]") as HTMLElement;

    if (active === "pascal") {
      body.innerHTML = `
        <div class="flex items-center justify-between gap-2">
          <h2 class="text-lg font-bold">Pascal's Law — Cylinder Force &amp; Pressure</h2>
          <span class="badge badge-accent font-mono">ISO 1219-1</span>
        </div>
        <div>${renderTex("F_{\\text{ext}} = P \\cdot \\frac{\\pi D^2}{4}, \\qquad F_{\\text{ret}} = P \\cdot \\frac{\\pi(D^2 - d^2)}{4}")}</div>
        <div class="grid sm:grid-cols-3 gap-3 text-xs">
          <label class="space-y-1"><span>Working Pressure (bar)</span><input id="p-bar" type="number" value="100" step="5" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
          <label class="space-y-1"><span>Bore Diameter D (mm)</span><input id="p-bore" type="number" value="80" step="5" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
          <label class="space-y-1"><span>Rod Diameter d (mm)</span><input id="p-rod" type="number" value="36" step="2" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
        </div>
        <div id="p-out" class="grid sm:grid-cols-3 gap-3 pt-2"></div>
      `;
      const calc = () => {
        const p = Number((body.querySelector("#p-bar") as HTMLInputElement).value) || 0;
        const D = (Number((body.querySelector("#p-bore") as HTMLInputElement).value) || 0) * 1e-3;
        const d = (Number((body.querySelector("#p-rod") as HTMLInputElement).value) || 0) * 1e-3;
        const aCap = Math.PI * D * D * 0.25;
        const aAnn = Math.max(0, Math.PI * (D * D - d * d) * 0.25);
        const fExt = p * 1e5 * aCap / 1000;
        const fRet = p * 1e5 * aAnn / 1000;
        body.querySelector("#p-out")!.innerHTML = `
          <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">EXTEND FORCE</div><div class="text-xl font-bold font-mono" style="color:var(--accent)">${fExt.toFixed(2)} kN</div></div>
          <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">RETRACT FORCE</div><div class="text-xl font-bold font-mono" style="color:var(--ok)">${fRet.toFixed(2)} kN</div></div>
          <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">PRESSURE (MPa)</div><div class="text-xl font-bold font-mono">${(p * 0.1).toFixed(2)} MPa</div></div>
        `;
      };
      body.querySelectorAll("input").forEach((i) => i.addEventListener("input", calc));
      calc();
    } else if (active === "continuity") {
      body.innerHTML = `
        <div class="flex items-center justify-between gap-2">
          <h2 class="text-lg font-bold">Continuity Equation &amp; Hydraulic Line Velocity</h2>
          <span class="badge badge-accent font-mono">ISO 4413</span>
        </div>
        <div>${renderTex("Q = A \\cdot v \\implies v = \\frac{4 Q}{\\pi d^2}")}</div>
        <div class="grid sm:grid-cols-2 gap-3 text-xs">
          <label class="space-y-1"><span>Flow Rate Q (L/min)</span><input id="c-q" type="number" value="30" step="2" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
          <label class="space-y-1"><span>Pipe Inner Diameter d (mm)</span><input id="c-d" type="number" value="12" step="1" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
        </div>
        <div id="c-out" class="grid sm:grid-cols-2 gap-3 pt-2"></div>
      `;
      const calc = () => {
        const qL = Number((body.querySelector("#c-q") as HTMLInputElement).value) || 0;
        const dMm = Math.max(1, Number((body.querySelector("#c-d") as HTMLInputElement).value) || 1);
        const qM3s = qL / 60000;
        const area = Math.PI * (dMm * 1e-3) ** 2 * 0.25;
        const v = qM3s / area;
        const note = v <= 1.2 ? "Safe for suction lines" : v <= 6.0 ? "Safe for pressure lines" : "High velocity — excess ΔP & heat!";
        const col = v <= 6.0 ? "var(--ok)" : "var(--danger)";
        body.querySelector("#c-out")!.innerHTML = `
          <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">AVERAGE VELOCITY</div><div class="text-xl font-bold font-mono" style="color:${col}">${v.toFixed(2)} m/s</div></div>
          <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">GUIDELINE (ISO 4413)</div><div class="text-sm font-semibold mt-1" style="color:${col}">${note}</div></div>
        `;
      };
      body.querySelectorAll("input").forEach((i) => i.addEventListener("input", calc));
      calc();
    } else if (active === "reynolds") {
      body.innerHTML = `
        <div class="flex items-center justify-between gap-2">
          <h2 class="text-lg font-bold">Reynolds Number &amp; ISO VG Pressure-Drop Estimator</h2>
          <span class="badge badge-accent font-mono">ISO 3448 / IS 9466</span>
        </div>
        <div>${renderTex("Re = \\frac{v \\cdot D}{\\nu}, \\qquad \\Delta P_{\\text{lam}} = \\frac{128\\,\\mu L Q}{\\pi D^4}")}</div>
        <div class="grid sm:grid-cols-4 gap-3 text-xs">
          <label class="space-y-1"><span>ISO VG Grade</span>
            <select id="r-vg" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)">
              <option value="22">VG 22 (22 cSt)</option>
              <option value="32">VG 32 (32 cSt)</option>
              <option value="46" selected>VG 46 (46 cSt)</option>
              <option value="68">VG 68 (68 cSt)</option>
              <option value="100">VG 100 (100 cSt)</option>
            </select>
          </label>
          <label class="space-y-1"><span>Velocity v (m/s)</span><input id="r-v" type="number" value="3.2" step="0.2" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
          <label class="space-y-1"><span>Pipe ID D (mm)</span><input id="r-d" type="number" value="16" step="1" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
          <label class="space-y-1"><span>Pipe Length L (m)</span><input id="r-l" type="number" value="5" step="1" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
        </div>
        <div id="r-out" class="space-y-3 pt-2"></div>
      `;
      const calc = () => {
        const nuCst = Number((body.querySelector("#r-vg") as HTMLSelectElement).value);
        const v = Number((body.querySelector("#r-v") as HTMLInputElement).value) || 0;
        const D = (Number((body.querySelector("#r-d") as HTMLInputElement).value) || 1) * 1e-3;
        const L = Number((body.querySelector("#r-l") as HTMLInputElement).value) || 1;
        const nu = nuCst * 1e-6;
        const mu = 870 * nu;
        const re = (v * D) / nu;
        const q = Math.PI * D * D * 0.25 * v;
        const dpBar = (128 * mu * L * q) / (Math.PI * D ** 4) * 1e-5;
        const regime = re < 2000 ? "Laminar" : re <= 4000 ? "Transitional" : "Turbulent";
        const col = re < 2000 ? "var(--ok)" : re <= 4000 ? "var(--warn)" : "var(--danger)";
        const pct = Math.min(100, (re / 6000) * 100);
        body.querySelector("#r-out")!.innerHTML = `
          <div class="grid sm:grid-cols-3 gap-3">
            <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">REYNOLDS NO.</div><div class="text-xl font-bold font-mono" style="color:${col}">${Math.round(re)}</div></div>
            <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">FLOW REGIME</div><div class="text-xl font-bold" style="color:${col}">${regime}</div></div>
            <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">LAMINAR ΔP EST.</div><div class="text-xl font-bold font-mono">${dpBar.toFixed(2)} bar</div></div>
          </div>
          <div class="space-y-1">
            <div class="flex justify-between text-[10px] font-mono" style="color:var(--text-muted)"><span>0</span><span>2000 (Laminar)</span><span>4000 (Turbulent)</span><span>6000+</span></div>
            <div class="h-3 rounded-full overflow-hidden" style="background:var(--bg-app);border:1px solid var(--border-subtle)">
              <div class="h-full transition-all" style="width:${pct}%;background:${col}"></div>
            </div>
          </div>
        `;
      };
      body.querySelectorAll("input, select").forEach((i) => i.addEventListener("input", calc));
      calc();
    } else {
      body.innerHTML = `
        <div class="flex items-center justify-between gap-2">
          <h2 class="text-lg font-bold">Hydraulic Accumulator Sizing (N₂ Gas Law)</h2>
          <span class="badge badge-accent font-mono">ISO 4413</span>
        </div>
        <div>${renderTex("V_0 = \\frac{\\Delta V \\cdot (p_1 / p_0)^{1/n}}{1 - (p_1 / p_2)^{1/n}}")}</div>
        <div class="grid sm:grid-cols-4 gap-3 text-xs">
          <label class="space-y-1"><span>Usable ΔV (L)</span><input id="a-dv" type="number" value="2" step="0.5" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
          <label class="space-y-1"><span>Min p₁ (bar abs)</span><input id="a-p1" type="number" value="80" step="5" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
          <label class="space-y-1"><span>Max p₂ (bar abs)</span><input id="a-p2" type="number" value="140" step="5" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)"/></label>
          <label class="space-y-1"><span>Process Exponent n</span>
            <select id="a-n" class="w-full p-2 rounded border font-mono" style="background:var(--bg-app);border-color:var(--border-strong)">
              <option value="1.4" selected>1.4 (Adiabatic / fast)</option>
              <option value="1.0">1.0 (Isothermal / slow)</option>
            </select>
          </label>
        </div>
        <div id="a-out" class="grid sm:grid-cols-2 gap-3 pt-2"></div>
      `;
      const calc = () => {
        const dv = Number((body.querySelector("#a-dv") as HTMLInputElement).value) || 0;
        const p1 = Number((body.querySelector("#a-p1") as HTMLInputElement).value) || 1;
        const p2 = Number((body.querySelector("#a-p2") as HTMLInputElement).value) || 2;
        const n = Number((body.querySelector("#a-n") as HTMLSelectElement).value);
        const p0 = 0.9 * p1;
        const v0 = p2 > p1 ? (dv * (p1 / p0) ** (1 / n)) / (1 - (p1 / p2) ** (1 / n)) : 0;
        body.querySelector("#a-out")!.innerHTML = `
          <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">PRE-CHARGE p₀ (0.9 × p₁)</div><div class="text-xl font-bold font-mono" style="color:var(--accent-2)">${p0.toFixed(1)} bar abs</div></div>
          <div class="p-3 rounded-lg border" style="background:var(--bg-app);border-color:var(--border-subtle)"><div class="text-[10px] font-mono" style="color:var(--text-muted)">REQUIRED GAS VOLUME V₀</div><div class="text-xl font-bold font-mono" style="color:var(--accent)">${v0.toFixed(2)} L</div></div>
        `;
      };
      body.querySelectorAll("input, select").forEach((i) => i.addEventListener("input", calc));
      calc();
    }
  };

  render();
  return wrap;
}
