import type { PortNotation } from "../types";

export function portLabel(role: string, notation: PortNotation): string {
  const map: Record<string, [string, string]> = {
    supply: ["1", "P"],
    work_a: ["4", "A"],
    work_b: ["2", "B"],
    exhaust_a: ["5", "T1"],
    exhaust_b: ["3", "T2"],
    pilot_ext: ["14", "X"],
    pilot_ret: ["12", "Y"],
  };
  const pair = map[role];
  if (!pair) return role;
  return notation === "pneumatic" ? pair[0] : pair[1];
}

/** Pressure-to-color mapping matching FluidSIM engineering aesthetics. */
export function pressureColor(bar: number, maxBar: number, isElectric = false): string {
  if (isElectric) {
    return bar > 12 ? "#f59e0b" : "#475569";
  }
  const ratio = Math.max(0, Math.min(1, bar / Math.max(1, maxBar)));
  if (ratio > 0.7) return "#ef4444"; // high pressure (red)
  if (ratio > 0.35) return "#f97316"; // medium pressure (amber-orange)
  if (ratio > 0.08) return "#38bdf8"; // low / exhaust cushion (cyan)
  return "#64748b"; // vented / ambient
}

/** Render a crisp ISO 1219 / IS 7513 vector symbol as inline SVG markup. */
export function renderIsoSymbol(
  type: string,
  opts: {
    notation?: PortNotation;
    strokePct?: number;
    spool?: "retract" | "extend" | "center";
    energized?: boolean;
    overlap?: boolean;
    openingPct?: number;
    pA?: number;
    pB?: number;
    maxBar?: number;
    mini?: boolean;
  } = {},
): string {
  const notation = opts.notation ?? "pneumatic";
  const strokePct = Math.max(0, Math.min(1, opts.strokePct ?? 0));
  const spool = opts.spool ?? "retract";
  const maxBar = opts.maxBar ?? 6;
  const sc = "var(--sym-stroke)";
  const fl = "var(--sym-fill)";
  const w = opts.mini ? 74 : 132;
  const h = opts.mini ? 48 : 76;

  switch (type) {
    case "cyl_dac": {
      const rodOffset = strokePct * 44;
      const pistonX = 18 + rodOffset;
      const aCol = pressureColor(opts.pA ?? 0, maxBar);
      const bCol = pressureColor(opts.pB ?? 0, maxBar);
      return `<svg width="${opts.mini ? 86 : 168}" height="${opts.mini ? 44 : 68}" viewBox="0 0 168 68">
        <rect x="8" y="16" width="82" height="34" rx="2" fill="${fl}" stroke="${sc}" stroke-width="2"/>
        <rect x="10" y="18" width="${Math.max(2, pistonX - 10)}" height="30" fill="${aCol}" opacity="0.30"/>
        <rect x="${pistonX + 8}" y="18" width="${Math.max(2, 88 - (pistonX + 8))}" height="30" fill="${bCol}" opacity="0.28"/>
        <rect x="${pistonX}" y="18" width="8" height="30" fill="${sc}"/>
        <rect x="${pistonX + 8}" y="29" width="54" height="8" fill="${sc}" opacity="0.9"/>
        <rect x="${pistonX + 60}" y="24" width="6" height="18" rx="1" fill="${sc}"/>
        <line x1="16" y1="50" x2="16" y2="62" stroke="${aCol}" stroke-width="2.5"/>
        <line x1="82" y1="50" x2="82" y2="62" stroke="${bCol}" stroke-width="2.5"/>
        <text x="16" y="66" font-size="9" text-anchor="middle" fill="${sc}" font-family="monospace">${portLabel("work_a", notation)}</text>
        <text x="82" y="66" font-size="9" text-anchor="middle" fill="${sc}" font-family="monospace">${portLabel("work_b", notation)}</text>
      </svg>`;
    }

    case "cyl_sac": {
      const rodOffset = strokePct * 38;
      const pistonX = 18 + rodOffset;
      return `<svg width="${w}" height="${h}" viewBox="0 0 140 68">
        <rect x="10" y="18" width="76" height="32" rx="2" fill="${fl}" stroke="${sc}" stroke-width="2"/>
        <rect x="${pistonX}" y="20" width="8" height="28" fill="${sc}"/>
        <rect x="${pistonX + 8}" y="30" width="42" height="8" fill="${sc}"/>
        <polyline points="${pistonX + 8},24 ${pistonX + 16},44 ${pistonX + 24},24 ${pistonX + 32},44" fill="none" stroke="${sc}" stroke-width="1.3" opacity="0.7"/>
        <line x1="18" y1="50" x2="18" y2="62" stroke="${sc}" stroke-width="2"/>
      </svg>`;
    }

    case "dcv_5_2":
    case "dcv_4_2":
    case "dcv_5_3_cc": {
      const is3 = type === "dcv_5_3_cc";
      const shiftX = spool === "extend" ? 18 : 0;
      const borderCol = opts.overlap ? "#ef4444" : sc;
      const glow = opts.overlap ? `filter:drop-shadow(0 0 6px #ef4444);` : "";
      const leftLabel = portLabel("pilot_ext", notation);
      const rightLabel = portLabel("pilot_ret", notation);
      return `<svg width="${opts.mini ? 92 : 148}" height="${opts.mini ? 48 : 74}" viewBox="0 0 148 74" style="${glow}">
        <rect x="14" y="24" width="20" height="26" fill="${spool === "extend" ? "rgba(245,158,11,0.35)" : fl}" stroke="${borderCol}" stroke-width="1.6"/>
        <text x="24" y="40" font-size="9" text-anchor="middle" fill="${borderCol}" font-family="monospace">${leftLabel}</text>
        <rect x="114" y="24" width="20" height="26" fill="${spool === "retract" && opts.overlap ? "rgba(239,68,68,0.45)" : fl}" stroke="${borderCol}" stroke-width="1.6"/>
        <text x="124" y="40" font-size="9" text-anchor="middle" fill="${borderCol}" font-family="monospace">${rightLabel}</text>
        <g transform="translate(${shiftX > 0 ? 0 : 0},0)">
          <rect x="34" y="18" width="40" height="38" fill="${spool === "extend" ? "rgba(56,189,248,0.18)" : fl}" stroke="${borderCol}" stroke-width="2"/>
          <rect x="74" y="18" width="40" height="38" fill="${spool === "retract" ? "rgba(56,189,248,0.18)" : fl}" stroke="${borderCol}" stroke-width="2"/>
          ${is3 ? `<line x1="74" y1="18" x2="74" y2="56" stroke="${borderCol}" stroke-width="2"/>` : ""}
          <!-- Left box (parallel arrows: 1->4, 2->3) -->
          <line x1="46" y1="54" x2="46" y2="20" stroke="${sc}" stroke-width="1.8"/>
          <polyline points="43,25 46,20 49,25" fill="none" stroke="${sc}" stroke-width="1.6"/>
          <line x1="62" y1="20" x2="62" y2="54" stroke="${sc}" stroke-width="1.8"/>
          <polyline points="59,49 62,54 65,49" fill="none" stroke="${sc}" stroke-width="1.6"/>
          <!-- Right box (crossed arrows: 1->2, 4->5) -->
          <line x1="86" y1="54" x2="102" y2="20" stroke="${sc}" stroke-width="1.8"/>
          <polyline points="98,23 102,20 103,26" fill="none" stroke="${sc}" stroke-width="1.6"/>
          <line x1="86" y1="20" x2="102" y2="54" stroke="${sc}" stroke-width="1.8"/>
          <polyline points="97,52 102,54 103,48" fill="none" stroke="${sc}" stroke-width="1.6"/>
        </g>
        <text x="54" y="13" font-size="9" text-anchor="middle" fill="${sc}" font-family="monospace">${portLabel("work_a", notation)}</text>
        <text x="94" y="13" font-size="9" text-anchor="middle" fill="${sc}" font-family="monospace">${portLabel("work_b", notation)}</text>
        <text x="74" y="69" font-size="9" text-anchor="middle" fill="${sc}" font-family="monospace">${portLabel("supply", notation)}</text>
      </svg>`;
    }

    case "dcv_3_2":
      return `<svg width="${w}" height="${h}" viewBox="0 0 120 68">
        <rect x="20" y="16" width="40" height="36" fill="${fl}" stroke="${sc}" stroke-width="2"/>
        <rect x="60" y="16" width="40" height="36" fill="${fl}" stroke="${sc}" stroke-width="2"/>
        <line x1="34" y1="50" x2="34" y2="18" stroke="${sc}" stroke-width="1.8"/>
        <polyline points="31,23 34,18 37,23" fill="none" stroke="${sc}" stroke-width="1.6"/>
        <line x1="74" y1="18" x2="74" y2="50" stroke="${sc}" stroke-width="1.8"/>
        <line x1="88" y1="42" x2="88" y2="50" stroke="${sc}" stroke-width="1.8"/>
        <line x1="82" y1="42" x2="94" y2="42" stroke="${sc}" stroke-width="1.8"/>
        <text x="74" y="64" font-size="9" text-anchor="middle" fill="${sc}" font-family="monospace">${portLabel("supply", notation)}</text>
      </svg>`;

    case "air_supply":
      return `<svg width="${opts.mini ? 48 : 66}" height="${opts.mini ? 44 : 58}" viewBox="0 0 66 58">
        <polygon points="33,10 17,36 49,36" fill="${fl}" stroke="#38bdf8" stroke-width="2.2"/>
        <circle cx="33" cy="27" r="4" fill="#38bdf8"/>
        <line x1="33" y1="36" x2="33" y2="50" stroke="#38bdf8" stroke-width="2.2"/>
        <text x="33" y="57" font-size="9" text-anchor="middle" fill="${sc}" font-family="monospace">${portLabel("supply", notation)}</text>
      </svg>`;

    case "hyd_pump_unit":
      return `<svg width="${opts.mini ? 52 : 70}" height="${opts.mini ? 44 : 60}" viewBox="0 0 70 60">
        <circle cx="35" cy="28" r="18" fill="${fl}" stroke="#ef4444" stroke-width="2.2"/>
        <polygon points="35,10 27,22 43,22" fill="#ef4444"/>
        <line x1="35" y1="46" x2="35" y2="56" stroke="${sc}" stroke-width="2"/>
        <text x="58" y="31" font-size="9" fill="${sc}" font-family="monospace">P</text>
      </svg>`;

    case "flow_control_ow": {
      const pct = Math.round(opts.openingPct ?? 50);
      return `<svg width="${opts.mini ? 58 : 82}" height="${opts.mini ? 36 : 48}" viewBox="0 0 82 48">
        <rect x="10" y="8" width="62" height="32" rx="4" fill="${fl}" stroke="${sc}" stroke-width="1.6"/>
        <path d="M10 18 Q41 30 72 18" fill="none" stroke="${sc}" stroke-width="1.6"/>
        <line x1="30" y1="30" x2="52" y2="10" stroke="#f59e0b" stroke-width="1.6"/>
        <polyline points="47,10 52,10 52,15" fill="none" stroke="#f59e0b" stroke-width="1.4"/>
        <circle cx="41" cy="32" r="5" fill="${fl}" stroke="${sc}" stroke-width="1.4"/>
        <text x="41" y="46" font-size="8.5" text-anchor="middle" fill="${sc}" font-family="monospace">${pct}%</text>
      </svg>`;
    }

    case "check_valve":
    case "shuttle_or":
    case "dual_press_and":
    case "quick_exhaust":
      return `<svg width="${opts.mini ? 56 : 74}" height="${opts.mini ? 34 : 46}" viewBox="0 0 74 46">
        <rect x="12" y="10" width="50" height="26" rx="3" fill="${fl}" stroke="${sc}" stroke-width="1.8"/>
        <circle cx="37" cy="23" r="6" fill="none" stroke="${sc}" stroke-width="1.8"/>
        <polyline points="46,16 37,23 46,30" fill="none" stroke="${sc}" stroke-width="1.8"/>
        <line x1="4" y1="23" x2="12" y2="23" stroke="${sc}" stroke-width="1.8"/>
        <line x1="62" y1="23" x2="70" y2="23" stroke="${sc}" stroke-width="1.8"/>
      </svg>`;

    case "relief_valve":
      return `<svg width="${opts.mini ? 52 : 70}" height="${opts.mini ? 44 : 58}" viewBox="0 0 70 58">
        <rect x="17" y="12" width="36" height="34" fill="${fl}" stroke="${sc}" stroke-width="1.8"/>
        <line x1="25" y1="44" x2="45" y2="16" stroke="${sc}" stroke-width="1.8"/>
        <polyline points="39,16 45,16 45,22" fill="none" stroke="${sc}" stroke-width="1.6"/>
        <polyline points="53,22 60,26 53,30 60,34" fill="none" stroke="#f59e0b" stroke-width="1.4"/>
      </svg>`;

    case "accumulator":
      return `<svg width="${opts.mini ? 44 : 56}" height="${opts.mini ? 48 : 66}" viewBox="0 0 56 66">
        <rect x="14" y="8" width="28" height="44" rx="14" fill="${fl}" stroke="${sc}" stroke-width="2"/>
        <path d="M16 30 Q28 22 40 30" fill="none" stroke="#f59e0b" stroke-width="1.8"/>
        <text x="28" y="23" font-size="9" text-anchor="middle" fill="#f59e0b" font-family="monospace">N₂</text>
        <line x1="28" y1="52" x2="28" y2="62" stroke="${sc}" stroke-width="2"/>
      </svg>`;

    case "relay_coil":
    case "solenoid_coil": {
      const col = opts.energized ? "#f59e0b" : sc;
      const bg = opts.energized ? "rgba(245,158,11,0.22)" : fl;
      return `<svg width="${opts.mini ? 56 : 78}" height="${opts.mini ? 38 : 50}" viewBox="0 0 78 50">
        <rect x="16" y="10" width="46" height="28" rx="3" fill="${bg}" stroke="${col}" stroke-width="2"/>
        ${type === "solenoid_coil" ? `<line x1="26" y1="38" x2="52" y2="10" stroke="${col}" stroke-width="1.6"/>` : ""}
        <text x="39" y="28" font-size="10" text-anchor="middle" fill="${col}" font-family="monospace">${type === "solenoid_coil" ? "SOL" : "K1"}</text>
        <text x="10" y="28" font-size="8" text-anchor="middle" fill="${sc}" font-family="monospace">A1</text>
        <text x="68" y="28" font-size="8" text-anchor="middle" fill="${sc}" font-family="monospace">A2</text>
      </svg>`;
    }

    case "pushbutton":
    case "limit_switch":
      return `<svg width="${opts.mini ? 52 : 70}" height="${opts.mini ? 34 : 44}" viewBox="0 0 70 44">
        <rect x="16" y="12" width="38" height="20" rx="3" fill="${opts.energized ? "rgba(52,211,153,0.25)" : fl}" stroke="${opts.energized ? "#34d399" : sc}" stroke-width="1.8"/>
        <circle cx="35" cy="22" r="5" fill="none" stroke="${opts.energized ? "#34d399" : sc}" stroke-width="1.8"/>
      </svg>`;

    default:
      return `<svg width="${opts.mini ? 52 : 72}" height="${opts.mini ? 34 : 46}" viewBox="0 0 72 46">
        <rect x="6" y="6" width="60" height="34" rx="4" fill="${fl}" stroke="${sc}" stroke-width="1.8"/>
        <text x="36" y="27" font-size="8" text-anchor="middle" fill="${sc}" font-family="monospace">ISO</text>
      </svg>`;
  }
}
