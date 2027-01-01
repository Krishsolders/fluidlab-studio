import "./styles/main.css";

import { renderSidebar } from "./components/Sidebar";
import { Api } from "./services/api";
import type { LabManifest, LevelDoc, McqItem, McqProgress, NavTab, SymbolSpec, UserNote } from "./types";
import { renderCalcView } from "./views/CalcView";
import { renderLabsView } from "./views/LabsView";
import { renderLearnView } from "./views/LearnView";
import { renderMcqView } from "./views/McqView";
import { renderResourcesView } from "./views/ResourcesView";
import { renderSimLabView } from "./views/SimLabView";

async function bootstrap() {
  const root = document.getElementById("app")!;

  let activeTab: NavTab = "learn";
  let sidebarCollapsed = false;
  let theme: "dark" | "blueprint" = "dark";
  let activeLevel = 1;
  let activeModuleId = "l1-m1";
  let activeCalc = "pascal";
  let activePresetId = "preset_meter_out";

  const [levels, mcqs, symbols, labs, notes, progress] = await Promise.all([
    Api.getLevels(),
    Api.getMcqs(),
    Api.getSymbols(),
    Api.getLabs(),
    Api.listNotes(),
    Api.listMcqProgress(),
  ]);
  const presets = Api.getPresets();
  const schema = Api.getLabSchema();

  let currentViewDispose: (() => void) | undefined;

  const render = () => {
    document.documentElement.setAttribute("data-theme", theme);
    if (currentViewDispose) {
      currentViewDispose();
      currentViewDispose = undefined;
    }

    root.innerHTML = "";
    const sidebar = renderSidebar(
      activeTab,
      sidebarCollapsed,
      theme,
      (tab) => {
        activeTab = tab;
        render();
      },
      () => {
        sidebarCollapsed = !sidebarCollapsed;
        render();
      },
      () => {
        theme = theme === "dark" ? "blueprint" : "dark";
        render();
      },
    );

    const content = document.createElement("main");
    content.className = "flex-1 min-w-0 h-full overflow-hidden";

    let view: HTMLElement;
    switch (activeTab) {
      case "learn":
        view = renderLearnView({
          levels: levels as LevelDoc[],
          symbols: symbols as SymbolSpec[],
          notes: notes as UserNote[],
          activeLevel,
          activeModuleId,
          onSelectLevel: (lvl) => {
            activeLevel = lvl;
            const found = levels.find((l) => l.level === lvl);
            if (found?.modules[0]) activeModuleId = found.modules[0].id;
            render();
          },
          onSelectModule: (modId) => {
            activeModuleId = modId;
            render();
          },
          onSaveNote: async (moduleId, contentText, bookmarked) => {
            await Api.saveNote(moduleId, contentText, bookmarked);
            const idx = notes.findIndex((n) => n.module_id === moduleId);
            const updated: UserNote = {
              module_id: moduleId,
              content: contentText,
              bookmarked,
              updated_at: new Date().toISOString(),
            };
            if (idx >= 0) notes[idx] = updated;
            else notes.push(updated);
          },
          onJumpCalc: (cid) => {
            activeCalc = cid;
            activeTab = "calc";
            render();
          },
          onJumpSim: () => {
            activeTab = "sim";
            render();
          },
        });
        break;
      case "sim":
        view = renderSimLabView({ presets, initialPresetId: activePresetId });
        break;
      case "mcq":
        view = renderMcqView({
          mcqs: mcqs as McqItem[],
          progress: progress as McqProgress[],
          onRecordAttempt: (id, lvl, ok) => Api.recordMcqAttempt(id, lvl, ok),
        });
        break;
      case "calc":
        view = renderCalcView(activeCalc);
        break;
      case "labs":
        view = renderLabsView({
          labs: labs as LabManifest[],
          schema,
          onLaunchPreset: (presetId) => {
            activePresetId = presetId;
            activeTab = "sim";
            render();
          },
        });
        break;
      case "resources":
        view = renderResourcesView();
        break;
    }

    currentViewDispose = (view as unknown as { __dispose?: () => void }).__dispose;
    content.appendChild(view);
    root.appendChild(sidebar);
    root.appendChild(content);
  };

  render();
}

bootstrap();
