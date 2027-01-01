import { Icons } from "./Icons";
import type { NavTab } from "../types";

const NAV_ITEMS: { id: NavTab; label: string; icon: () => string }[] = [
  { id: "learn", label: "Learn", icon: Icons.learn },
  { id: "sim", label: "Simulation Lab", icon: Icons.sim },
  { id: "mcq", label: "MCQ Bank", icon: Icons.mcq },
  { id: "calc", label: "Calculators", icon: Icons.calc },
  { id: "labs", label: "Hands-On Labs", icon: Icons.labs },
  { id: "resources", label: "Resources & Sync", icon: Icons.resources },
];

export function renderSidebar(
  activeTab: NavTab,
  collapsed: boolean,
  theme: "dark" | "blueprint",
  onSelect: (tab: NavTab) => void,
  onToggleCollapse: () => void,
  onToggleTheme: () => void,
): HTMLElement {
  const aside = document.createElement("aside");
  aside.className = `panel border-r flex flex-col justify-between shrink-0 transition-all duration-150 ${
    collapsed ? "w-16" : "w-60"
  }`;

  aside.innerHTML = `
    <div class="flex flex-col">
      <div class="h-14 px-3 border-b flex items-center justify-between" style="border-color: var(--border-subtle)">
        <div class="flex items-center gap-2.5 overflow-hidden">
          <div class="w-8 h-8 rounded-lg flex items-center justify-center shrink-0 font-mono font-bold text-xs"
               style="background: var(--accent-soft); color: var(--accent); border: 1px solid rgba(56,189,248,0.4);">
            FL
          </div>
          ${
            collapsed
              ? ""
              : `<div class="truncate">
                   <div class="text-sm font-bold leading-tight">FluidLab Studio</div>
                   <div class="text-[10px] font-mono" style="color: var(--text-muted)">ISO 1219 • BIS IS 7513</div>
                 </div>`
          }
        </div>
        <button data-collapse class="p-1 rounded hover:opacity-80 cursor-pointer" style="color: var(--text-muted)" title="Toggle sidebar">
          ${collapsed ? Icons.expand() : Icons.collapse()}
        </button>
      </div>

      <nav class="p-2 flex flex-col gap-1">
        ${NAV_ITEMS.map((item) => {
          const active = item.id === activeTab;
          return `
            <button data-tab="${item.id}"
              class="w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-xs font-semibold cursor-pointer transition-colors"
              style="
                background: ${active ? "var(--accent-soft)" : "transparent"};
                color: ${active ? "var(--accent)" : "var(--text-secondary)"};
                border: 1px solid ${active ? "rgba(56,189,248,0.35)" : "transparent"};
              "
              title="${item.label}">
              <span class="shrink-0">${item.icon()}</span>
              ${collapsed ? "" : `<span class="truncate">${item.label}</span>`}
            </button>
          `;
        }).join("")}
      </nav>
    </div>

    <div class="p-2 border-t flex flex-col gap-1.5" style="border-color: var(--border-subtle)">
      ${
        collapsed
          ? ""
          : `<div class="px-2 py-1.5 rounded-md text-[10px] leading-snug" style="background: var(--bg-surface); color: var(--text-muted); border: 1px solid var(--border-subtle)">
               <div class="font-semibold" style="color: var(--ok)">● 100% Offline Ready</div>
               <div>All 5 levels open • No gating</div>
             </div>`
      }
      <button data-theme class="btn w-full justify-center" title="Toggle Dark / Blueprint theme">
        ${theme === "dark" ? Icons.sun() : Icons.moon()}
        ${collapsed ? "" : `<span>${theme === "dark" ? "Blueprint Theme" : "Dark Slate Theme"}</span>`}
      </button>
    </div>
  `;

  aside.querySelectorAll("[data-tab]").forEach((btn) => {
    btn.addEventListener("click", () => onSelect(btn.getAttribute("data-tab") as NavTab));
  });
  aside.querySelector("[data-collapse]")?.addEventListener("click", onToggleCollapse);
  aside.querySelector("[data-theme]")?.addEventListener("click", onToggleTheme);

  return aside;
}
