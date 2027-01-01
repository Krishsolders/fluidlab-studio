import { Icons } from "../components/Icons";
import { Oscilloscope } from "../components/Oscilloscope";
import { escapeHtml } from "../components/MathRender";
import { pressureColor, renderIsoSymbol } from "../components/SymbolSvg";
import { SimEngine } from "../services/simEngine";
import type { CircuitNode, PortNotation, PresetCircuit, SimTelemetry } from "../types";

const PALETTE_GROUPS = [
  {
    group: "Pneumatic",
    items: [
      { type: "air_supply", label: "FRL Source" },
      { type: "cyl_dac", label: "DAC Cylinder" },
      { type: "cyl_sac", label: "SAC Cylinder" },
      { type: "dcv_5_2", label: "5/2 DCV" },
      { type: "dcv_3_2", label: "3/2 DCV" },
      { type: "flow_control_ow", label: "Flow Control" },
      { type: "shuttle_or", label: "Shuttle (OR)" },
      { type: "dual_press_and", label: "Dual-P (AND)" },
      { type: "quick_exhaust", label: "Quick Exhaust" },
    ],
  },
  {
    group: "Hydraulic",
    items: [
      { type: "hyd_pump_unit", label: "HPU Pump" },
      { type: "dcv_4_2", label: "4/2 DCV" },
      { type: "dcv_5_3_cc", label: "5/3 Closed" },
      { type: "check_valve", label: "Check Valve" },
      { type: "relief_valve", label: "Relief Valve" },
      { type: "accumulator", label: "N₂ Accum." },
    ],
  },
  {
    group: "Electrical (24V DC)",
    items: [
      { type: "relay_coil", label: "Relay K1" },
      { type: "solenoid_coil", label: "Solenoid 1M1" },
      { type: "pushbutton", label: "Pushbutton" },
      { type: "limit_switch", label: "Limit Switch" },
    ],
  },
  {
    group: "Instruments",
    items: [
      { type: "gauge", label: "Pressure Gauge" },
    ],
  },
];

export function renderSimLabView(opts: {
  presets: PresetCircuit[];
  initialPresetId?: string;
}): HTMLElement {
  const root = document.createElement("div");
  root.className = "h-full flex flex-col overflow-hidden";

  let activePreset =
    opts.presets.find((p) => p.id === opts.initialPresetId) ?? opts.presets[0];
  let nodes: CircuitNode[] = structuredClone(activePreset.nodes);
  let connections = structuredClone(activePreset.connections);

  // Undo/redo stacks
  const undoStack: string[] = [];
  const redoStack: string[] = [];
  const pushUndo = () => {
    undoStack.push(JSON.stringify({ nodes, connections }));
    if (undoStack.length > 30) undoStack.shift();
    redoStack.length = 0;
  };

  let notation: PortNotation =
    activePreset.domain === "hydraulic" || activePreset.domain === "electro-hydraulic"
      ? "hydraulic"
      : "pneumatic";
  let running = true;
  let showScope = true;
  let probeEnabled = true;
  let zoom = 1;
  let panX = 20;
  let panY = 16;

  // Control states
  let manualP14 = false;
  let manualP12 = false;
  let startBtn = false;
  let stopBtn = false;
  let dominantOff = true;

  const engine = new SimEngine();
  engine.configurePreset(activePreset.domain, activePreset.supply_pressure_bar);

  let rafId = 0;
  let lastTel: SimTelemetry = engine.stepFrame({
    substeps: 1,
    mode: activePreset.control_mode ?? "manual",
    manualP14,
    manualP12,
    startBtn,
    stopBtn,
    dominantOff,
  });

  root.innerHTML = `
    <!-- Top Toolbar -->
    <div class="h-12 px-3 border-b panel flex items-center justify-between gap-2 shrink-0 overflow-x-auto">
      <div class="flex items-center gap-1.5">
        <button data-run class="btn btn-primary text-xs">${Icons.pause()} <span>Pause</span></button>
        <button data-reset class="btn text-xs">${Icons.reset()} <span>Reset</span></button>
        <button data-undo class="btn px-2" title="Undo">${Icons.undo()}</button>
        <button data-redo class="btn px-2" title="Redo">${Icons.redo()}</button>
        <select data-preset class="text-xs rounded-md px-2 py-1.5 border font-medium"
          style="background: var(--bg-elevated); border-color: var(--border-strong); color: var(--text-primary)">
          ${opts.presets.map((p) => `<option value="${p.id}" ${p.id === activePreset.id ? "selected" : ""}>${escapeHtml(p.name)}</option>`).join("")}
        </select>
      </div>

      <div class="flex items-center gap-1.5">
        <button data-notation class="btn font-mono text-[11px]">
          ${notation === "pneumatic" ? "ISO 5599 (1,2,3,4,5,12,14)" : "ISO 1219 (P,T,A,B,X,Y)"}
        </button>
        <button data-probe class="btn text-xs" style="border-color: var(--accent); color: var(--accent)">
          ${Icons.probe()} <span>Probe</span>
        </button>
        <button data-scope-toggle class="btn text-xs">Oscilloscope</button>
        <button data-save-json class="btn px-2" title="Export circuit JSON">${Icons.save()}</button>
        <label class="btn px-2 cursor-pointer" title="Import circuit JSON">
          ${Icons.upload()}
          <input data-load-json type="file" accept=".json" class="hidden" />
        </label>
      </div>
    </div>

    <!-- Main Body -->
    <div class="flex-1 flex min-h-0 overflow-hidden">
      <!-- Palette -->
      <div class="w-48 border-r panel overflow-y-auto p-2.5 flex flex-col gap-3 shrink-0">
        <div class="text-[10px] font-mono uppercase tracking-wider" style="color: var(--text-muted)">
          Drag onto Canvas
        </div>
        ${PALETTE_GROUPS.map(
          (g) => `
          <div>
            <div class="text-[10px] font-bold uppercase tracking-wider mb-1.5" style="color: var(--text-secondary)">${g.group}</div>
            <div class="grid grid-cols-1 gap-1">
              ${g.items
                .map(
                  (it) => `
                  <div draggable="true" data-palette-type="${it.type}" data-palette-label="${it.label}"
                    class="px-2 py-1.5 rounded border text-[11px] font-medium cursor-grab active:cursor-grabbing flex items-center justify-between hover:opacity-90"
                    style="background: var(--bg-surface); border-color: var(--border-subtle)">
                    <span>${it.label}</span>
                    <span class="font-mono text-[9px]" style="color: var(--text-muted)">+</span>
                  </div>`,
                )
                .join("")}
            </div>
          </div>`,
        ).join("")}
      </div>

      <!-- Canvas & Right Controls -->
      <div class="flex-1 flex flex-col min-w-0">
        <!-- Signal Overlap / Diagnostic Banner -->
        <div data-diag-banner class="hidden px-3 py-1.5 text-xs font-semibold flex items-center gap-2 border-b"
          style="background: rgba(239,68,68,0.18); border-color: rgba(239,68,68,0.45); color: var(--danger)">
          ${Icons.alert()} <span data-diag-text></span>
        </div>

        <div class="flex-1 flex min-h-0">
          <!-- Interactive Schematic Viewport -->
          <div data-viewport class="flex-1 schematic-grid relative overflow-hidden select-none">
            <div data-stage class="absolute inset-0 origin-top-left" style="transform: translate(${panX}px, ${panY}px) scale(${zoom});">
              <svg data-wires width="1100" height="650" class="absolute top-0 left-0 pointer-events-auto"></svg>
              <div data-nodes class="absolute top-0 left-0 w-[1100px] h-[650px] pointer-events-none"></div>
            </div>

            <!-- Floating Virtual Probe Tooltip -->
            <div data-probe-tip class="hidden pointer-events-none absolute z-30 px-2.5 py-1.5 rounded-md border font-mono text-[11px] shadow-lg"
              style="background: var(--bg-panel); border-color: var(--accent); color: var(--text-primary)"></div>

            <!-- Zoom Controls -->
            <div class="absolute bottom-2.5 right-2.5 flex items-center gap-1 surface border rounded-md p-1">
              <button data-zoom-out class="px-2 py-0.5 text-xs font-mono cursor-pointer">−</button>
              <span data-zoom-lbl class="text-[10px] font-mono px-1" style="color: var(--text-muted)">100%</span>
              <button data-zoom-in class="px-2 py-0.5 text-xs font-mono cursor-pointer">+</button>
            </div>
          </div>

          <!-- Operator Control Panel -->
          <div class="w-60 border-l panel overflow-y-auto p-3 flex flex-col gap-3 shrink-0">
            <div>
              <div class="text-[11px] font-mono uppercase tracking-wider" style="color: var(--accent)">Active Controls</div>
              <div class="text-[11px] mt-0.5" style="color: var(--text-secondary)">${escapeHtml(activePreset.description)}</div>
            </div>

            <div class="surface border rounded-lg p-2.5 space-y-2">
              <div class="text-[10px] font-mono uppercase" style="color: var(--text-muted)">Manual Pilots (1V1)</div>
              <div class="grid grid-cols-2 gap-1.5">
                <button data-p14 class="btn text-[11px]">Pilot 14 (+)</button>
                <button data-p12 class="btn text-[11px]">Pilot 12 (−)</button>
              </div>
              <button data-conflict-test class="btn btn-danger w-full text-[11px]">
                Inject Overlap (14 &amp; 12)
              </button>
            </div>

            <div class="surface border rounded-lg p-2.5 space-y-2">
              <div class="text-[10px] font-mono uppercase" style="color: var(--text-muted)">24V DC Control Rung</div>
              <div class="grid grid-cols-2 gap-1.5">
                <button data-start class="btn text-[11px]" style="border-color: var(--ok); color: var(--ok)">START (NO)</button>
                <button data-stop class="btn btn-danger text-[11px]">STOP (NC)</button>
              </div>
              <label class="flex items-center gap-2 text-[11px] cursor-pointer" style="color: var(--text-secondary)">
                <input data-dom-off type="checkbox" ${dominantOff ? "checked" : ""} />
                Dominant-OFF safety latch
              </label>
              <div class="grid grid-cols-3 gap-1 pt-1 text-[10px] font-mono text-center">
                <div data-led-k1 class="rounded py-1 border">K1</div>
                <div data-led-k2 class="rounded py-1 border">K2</div>
                <div data-led-sol class="rounded py-1 border">1M1</div>
              </div>
            </div>

            <div class="surface border rounded-lg p-2.5 space-y-2">
              <div class="text-[10px] font-mono uppercase" style="color: var(--text-muted)">Physics Parameters</div>
              <label class="block text-[11px]">
                <div class="flex justify-between"><span>Supply Pressure</span><span data-lbl-p class="font-mono">${engine.supplyBar} bar</span></div>
                <input data-sl-p type="range" min="2" max="${engine.isHydraulic ? 220 : 10}" step="${engine.isHydraulic ? 5 : 0.5}" value="${engine.supplyBar}" class="w-full" />
              </label>
              <label class="block text-[11px]">
                <div class="flex justify-between"><span>Meter-In Throttle</span><span data-lbl-in class="font-mono">${engine.meterInPct}%</span></div>
                <input data-sl-in type="range" min="10" max="100" value="${engine.meterInPct}" class="w-full" />
              </label>
              <label class="block text-[11px]">
                <div class="flex justify-between"><span>Meter-Out Throttle</span><span data-lbl-out class="font-mono">${engine.meterOutPct}%</span></div>
                <input data-sl-out type="range" min="10" max="100" value="${engine.meterOutPct}" class="w-full" />
              </label>
            </div>
          </div>
        </div>

        <!-- Telemetry Strip + Toggleable Oscilloscope -->
        <div data-scope-panel class="border-t panel shrink-0">
          <div class="px-3 py-1.5 flex flex-wrap items-center justify-between gap-2 border-b text-[11px] font-mono" style="border-color: var(--border-subtle)">
            <div class="flex flex-wrap items-center gap-4">
              <span style="color: #38bdf8">x(t): <strong data-t-x>0.0</strong> mm</span>
              <span style="color: #34d399">v(t): <strong data-t-v>0.0</strong> mm/s</span>
              <span style="color: #ef4444">P_A: <strong data-t-pa>0.0</strong> bar</span>
              <span style="color: #f59e0b">P_B: <strong data-t-pb>0.0</strong> bar</span>
              <span style="color: var(--text-secondary)">Q: <strong data-t-q>0.0</strong> L/min</span>
            </div>
            <span style="color: var(--text-muted)">1 kHz sub-step • 60 FPS stream • Hover pipes for Probe</span>
          </div>
          <div class="h-28 w-full relative">
            <canvas data-oscilloscope class="w-full h-full block"></canvas>
          </div>
        </div>
      </div>
    </div>
  `;

  const stageEl = root.querySelector("[data-stage]") as HTMLElement;
  const wiresSvg = root.querySelector("[data-wires]") as SVGSVGElement;
  const nodesLayer = root.querySelector("[data-nodes]") as HTMLElement;
  const viewport = root.querySelector("[data-viewport]") as HTMLElement;
  const probeTip = root.querySelector("[data-probe-tip]") as HTMLElement;
  const scopeCanvas = root.querySelector("[data-oscilloscope]") as HTMLCanvasElement;
  const scopePanel = root.querySelector("[data-scope-panel]") as HTMLElement;
  const diagBanner = root.querySelector("[data-diag-banner]") as HTMLElement;
  const diagText = root.querySelector("[data-diag-text]") as HTMLElement;
  const scope = new Oscilloscope(scopeCanvas);

  const renderWires = () => {
    wiresSvg.innerHTML = connections
      .map((c) => {
        let bar = 0;
        let isElec = c.kind === "electric";
        if (isElec) {
          bar = c.to_port === "14" ? (lastTel.sol1M1 ? 24 : 0) : lastTel.sol1M2 ? 24 : 0;
        } else if (c.kind === "pilot") {
          bar = c.to_port === "14" ? engine.pilotA14 : engine.pilotA12;
        } else if (c.from === "src1") {
          bar = engine.supplyBar;
        } else if (c.to_port === "A") {
          bar = lastTel.pA_bar;
        } else if (c.to_port === "B") {
          bar = lastTel.pB_bar;
        } else {
          bar = engine.supplyBar * 0.5;
        }
        const col = pressureColor(bar, engine.supplyBar, isElec);
        const pts = c.points.map((p) => `${p[0]},${p[1]}`).join(" ");
        const unitLabel = isElec
          ? `${bar.toFixed(0)}V DC`
          : `${bar.toFixed(2)} bar (${(bar * 0.1).toFixed(2)} MPa) • ${lastTel.flow_l_min.toFixed(1)} L/min`;
        const dash = isElec ? `stroke-dasharray="5 3"` : c.kind === "pilot" ? `stroke-dasharray="4 4"` : "";
        return `<polyline data-probe-val="${escapeHtml(`${c.from}.${c.from_port} → ${c.to}.${c.to_port}: ${unitLabel}`)}"
          points="${pts}" fill="none" stroke="${col}" stroke-width="${isElec ? 2.2 : 3.2}" ${dash}
          stroke-linejoin="round" stroke-linecap="round" class="cursor-crosshair" />`;
      })
      .join("");

    wiresSvg.querySelectorAll("polyline").forEach((pl) => {
      pl.addEventListener("mousemove", (ev) => {
        if (!probeEnabled) return;
        const me = ev as MouseEvent;
        const rect = viewport.getBoundingClientRect();
        probeTip.classList.remove("hidden");
        probeTip.style.left = `${me.clientX - rect.left + 12}px`;
        probeTip.style.top = `${me.clientY - rect.top - 28}px`;
        probeTip.textContent = pl.getAttribute("data-probe-val") || "";
      });
      pl.addEventListener("mouseleave", () => probeTip.classList.add("hidden"));
    });
  };

  const renderNodes = () => {
    nodesLayer.innerHTML = nodes
      .map((n) => {
        const isCylB = n.id === "cyl_b";
        const isDcvB = n.id === "dcv_b";
        const strokePct = isCylB
          ? lastTel.posB_mm / (engine.strokeB * 1000)
          : lastTel.posA_mm / (engine.strokeA * 1000);
        const spool = isDcvB ? lastTel.spoolB : lastTel.spoolA;
        const overlap = isDcvB ? lastTel.overlapB : lastTel.overlapA;
        const energized =
          n.type === "relay_coil"
            ? lastTel.relayK1
            : n.id === "sol1"
              ? lastTel.sol1M1
              : n.id === "sol2"
                ? lastTel.sol1M2
                : false;
        const opening = n.id === "fc_in" ? engine.meterInPct : engine.meterOutPct;
        const svg =
          n.type === "gauge"
            ? `<div class="w-12 h-12 rounded-full border-2 flex items-center justify-center font-mono text-[10px] font-bold"
                 style="background: var(--bg-panel); border-color: ${pressureColor(lastTel.pA_bar, engine.supplyBar)}; color: var(--text-primary)">
                 ${lastTel.pA_bar.toFixed(1)}b
               </div>`
            : renderIsoSymbol(n.type, {
                notation,
                strokePct,
                spool,
                overlap,
                energized,
                openingPct: opening,
                pA: isCylB ? engine.pBA : lastTel.pA_bar,
                pB: isCylB ? engine.pBB : lastTel.pB_bar,
                maxBar: engine.supplyBar,
              });
        return `
          <div data-node-id="${n.id}" class="absolute pointer-events-auto cursor-move flex flex-col items-center group"
            style="left: ${n.x}px; top: ${n.y}px; transform: translate(-50%, -50%);">
            ${svg}
            <span class="text-[10px] font-mono px-1.5 py-0.5 rounded mt-0.5 border"
              style="background: var(--bg-panel); border-color: ${overlap ? "var(--danger)" : "var(--border-subtle)"}; color: ${overlap ? "var(--danger)" : "var(--text-secondary)"}">
              ${escapeHtml(n.label)}
            </span>
          </div>
        `;
      })
      .join("");

    // Enable node drag with 20px snap-to-grid
    nodesLayer.querySelectorAll("[data-node-id]").forEach((el) => {
      el.addEventListener("pointerdown", (ev) => {
        const pe = ev as PointerEvent;
        pe.stopPropagation();
        const id = el.getAttribute("data-node-id");
        const node = nodes.find((nd) => nd.id === id);
        if (!node) return;
        pushUndo();
        const startX = pe.clientX;
        const startY = pe.clientY;
        const origX = node.x;
        const origY = node.y;
        const move = (me: PointerEvent) => {
          node.x = Math.round((origX + (me.clientX - startX) / zoom) / 20) * 20;
          node.y = Math.round((origY + (me.clientY - startY) / zoom) / 20) * 20;
          (el as HTMLElement).style.left = `${node.x}px`;
          (el as HTMLElement).style.top = `${node.y}px`;
        };
        const up = () => {
          window.removeEventListener("pointermove", move);
          window.removeEventListener("pointerup", up);
        };
        window.addEventListener("pointermove", move);
        window.addEventListener("pointerup", up);
      });
    });
  };

  // Drag from palette onto canvas
  root.querySelectorAll("[data-palette-type]").forEach((item) => {
    item.addEventListener("dragstart", (ev) => {
      const de = ev as DragEvent;
      de.dataTransfer?.setData("type", item.getAttribute("data-palette-type") || "");
      de.dataTransfer?.setData("label", item.getAttribute("data-palette-label") || "");
    });
  });
  viewport.addEventListener("dragover", (ev) => ev.preventDefault());
  viewport.addEventListener("drop", (ev) => {
    ev.preventDefault();
    const type = ev.dataTransfer?.getData("type");
    const label = ev.dataTransfer?.getData("label");
    if (!type) return;
    pushUndo();
    const rect = viewport.getBoundingClientRect();
    const x = Math.round(((ev.clientX - rect.left - panX) / zoom) / 20) * 20;
    const y = Math.round(((ev.clientY - rect.top - panY) / zoom) / 20) * 20;
    nodes.push({ id: `n_${Date.now()}`, type, label: label || type, x, y, state: {} });
    renderNodes();
  });

  // Update LEDs & telemetry text
  const updateReadouts = () => {
    const q = (sel: string) => root.querySelector(sel) as HTMLElement;
    q("[data-t-x]").textContent = lastTel.posA_mm.toFixed(1);
    q("[data-t-v]").textContent = lastTel.velA_mms.toFixed(1);
    q("[data-t-pa]").textContent = lastTel.pA_bar.toFixed(2);
    q("[data-t-pb]").textContent = lastTel.pB_bar.toFixed(2);
    q("[data-t-q]").textContent = lastTel.flow_l_min.toFixed(1);

    const setLed = (sel: string, on: boolean, color: string) => {
      const el = q(sel);
      el.style.background = on ? color : "transparent";
      el.style.color = on ? "#061220" : "var(--text-muted)";
      el.style.borderColor = on ? color : "var(--border-subtle)";
    };
    setLed("[data-led-k1]", lastTel.relayK1, "#34d399");
    setLed("[data-led-k2]", lastTel.relayK2, "#38bdf8");
    setLed("[data-led-sol]", lastTel.sol1M1, "#f59e0b");

    if (lastTel.diagnostics.length > 0) {
      diagBanner.classList.remove("hidden");
      diagText.textContent = lastTel.diagnostics[0];
    } else {
      diagBanner.classList.add("hidden");
    }
  };

  // Animation loop (60 FPS synced to 1 kHz solver)
  const tick = () => {
    if (!root.isConnected) return;
    if (running) {
      lastTel = engine.stepFrame({
        substeps: 16,
        mode: activePreset.control_mode ?? "manual",
        manualP14,
        manualP12,
        startBtn,
        stopBtn,
        dominantOff,
      });
      scope.push(lastTel);
      renderWires();
      renderNodes();
      updateReadouts();
      if (showScope) scope.draw(engine.strokeA * 1000, engine.supplyBar * 1.15);
    }
    rafId = requestAnimationFrame(tick);
  };

  // Toolbar bindings
  const runBtn = root.querySelector("[data-run]") as HTMLButtonElement;
  runBtn.addEventListener("click", () => {
    running = !running;
    runBtn.innerHTML = running ? `${Icons.pause()} <span>Pause</span>` : `${Icons.play()} <span>Run</span>`;
  });

  root.querySelector("[data-reset]")?.addEventListener("click", () => {
    manualP14 = false;
    manualP12 = false;
    startBtn = false;
    stopBtn = false;
    engine.reset();
    scope.clear();
  });

  root.querySelector("[data-undo]")?.addEventListener("click", () => {
    const snap = undoStack.pop();
    if (!snap) return;
    redoStack.push(JSON.stringify({ nodes, connections }));
    const parsed = JSON.parse(snap);
    nodes = parsed.nodes;
    connections = parsed.connections;
    renderNodes();
    renderWires();
  });

  root.querySelector("[data-redo]")?.addEventListener("click", () => {
    const snap = redoStack.pop();
    if (!snap) return;
    undoStack.push(JSON.stringify({ nodes, connections }));
    const parsed = JSON.parse(snap);
    nodes = parsed.nodes;
    connections = parsed.connections;
    renderNodes();
    renderWires();
  });

  root.querySelector("[data-preset]")?.addEventListener("change", (ev) => {
    const pid = (ev.target as HTMLSelectElement).value;
    const found = opts.presets.find((p) => p.id === pid);
    if (!found) return;
    activePreset = found;
    nodes = structuredClone(found.nodes);
    connections = structuredClone(found.connections);
    engine.configurePreset(found.domain, found.supply_pressure_bar);
    notation = found.domain === "hydraulic" || found.domain === "electro-hydraulic" ? "hydraulic" : "pneumatic";
    scope.clear();
    renderNodes();
    renderWires();
  });

  root.querySelector("[data-notation]")?.addEventListener("click", (ev) => {
    notation = notation === "pneumatic" ? "hydraulic" : "pneumatic";
    (ev.currentTarget as HTMLButtonElement).textContent =
      notation === "pneumatic" ? "ISO 5599 (1,2,3,4,5,12,14)" : "ISO 1219 (P,T,A,B,X,Y)";
    renderNodes();
  });

  root.querySelector("[data-probe]")?.addEventListener("click", (ev) => {
    probeEnabled = !probeEnabled;
    const btn = ev.currentTarget as HTMLButtonElement;
    btn.style.color = probeEnabled ? "var(--accent)" : "var(--text-muted)";
    btn.style.borderColor = probeEnabled ? "var(--accent)" : "var(--border-strong)";
    if (!probeEnabled) probeTip.classList.add("hidden");
  });

  root.querySelector("[data-scope-toggle]")?.addEventListener("click", () => {
    showScope = !showScope;
    scopePanel.classList.toggle("hidden", !showScope);
  });

  // Save/load JSON
  root.querySelector("[data-save-json]")?.addEventListener("click", () => {
    const blob = new Blob([JSON.stringify({ name: activePreset.name, domain: activePreset.domain, nodes, connections }, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${activePreset.id}.json`;
    a.click();
  });

  root.querySelector("[data-load-json]")?.addEventListener("change", (ev) => {
    const file = (ev.target as HTMLInputElement).files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const data = JSON.parse(String(reader.result));
        if (Array.isArray(data.nodes)) {
          pushUndo();
          nodes = data.nodes;
          connections = Array.isArray(data.connections) ? data.connections : [];
          renderNodes();
          renderWires();
        }
      } catch {
        alert("Invalid circuit JSON file.");
      }
    };
    reader.readAsText(file);
  });

  // Operator controls
  root.querySelector("[data-p14]")?.addEventListener("click", () => {
    activePreset = { ...activePreset, control_mode: undefined };
    manualP14 = true;
    manualP12 = false;
  });
  root.querySelector("[data-p12]")?.addEventListener("click", () => {
    activePreset = { ...activePreset, control_mode: undefined };
    manualP14 = false;
    manualP12 = true;
  });
  root.querySelector("[data-conflict-test]")?.addEventListener("click", () => {
    activePreset = { ...activePreset, control_mode: undefined };
    manualP14 = true;
    manualP12 = true;
  });

  const startEl = root.querySelector("[data-start]") as HTMLButtonElement;
  const stopEl = root.querySelector("[data-stop]") as HTMLButtonElement;
  startEl.addEventListener("pointerdown", () => {
    if (!activePreset.control_mode) activePreset = { ...activePreset, control_mode: "electro_recip" };
    startBtn = true;
  });
  startEl.addEventListener("pointerup", () => (startBtn = false));
  startEl.addEventListener("pointerleave", () => (startBtn = false));
  stopEl.addEventListener("pointerdown", () => (stopBtn = true));
  stopEl.addEventListener("pointerup", () => (stopBtn = false));
  stopEl.addEventListener("pointerleave", () => (stopBtn = false));

  root.querySelector("[data-dom-off]")?.addEventListener("change", (ev) => {
    dominantOff = (ev.target as HTMLInputElement).checked;
  });

  // Sliders
  root.querySelector("[data-sl-p]")?.addEventListener("input", (ev) => {
    engine.supplyBar = Number((ev.target as HTMLInputElement).value);
    (root.querySelector("[data-lbl-p]") as HTMLElement).textContent = `${engine.supplyBar} bar`;
  });
  root.querySelector("[data-sl-in]")?.addEventListener("input", (ev) => {
    engine.meterInPct = Number((ev.target as HTMLInputElement).value);
    (root.querySelector("[data-lbl-in]") as HTMLElement).textContent = `${engine.meterInPct}%`;
  });
  root.querySelector("[data-sl-out]")?.addEventListener("input", (ev) => {
    engine.meterOutPct = Number((ev.target as HTMLInputElement).value);
    (root.querySelector("[data-lbl-out]") as HTMLElement).textContent = `${engine.meterOutPct}%`;
  });

  // Zoom controls
  const updateTransform = () => {
    stageEl.style.transform = `translate(${panX}px, ${panY}px) scale(${zoom})`;
    (root.querySelector("[data-zoom-lbl]") as HTMLElement).textContent = `${Math.round(zoom * 100)}%`;
  };
  root.querySelector("[data-zoom-in]")?.addEventListener("click", () => {
    zoom = Math.min(1.8, zoom + 0.1);
    updateTransform();
  });
  root.querySelector("[data-zoom-out]")?.addEventListener("click", () => {
    zoom = Math.max(0.6, zoom - 0.1);
    updateTransform();
  });

  renderNodes();
  renderWires();
  rafId = requestAnimationFrame(tick);
  // Cleanup helper stored on node if needed
  (root as unknown as { __dispose?: () => void }).__dispose = () => cancelAnimationFrame(rafId);

  return root;
}
