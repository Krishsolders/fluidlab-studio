import curriculumJson from "@data/seed/curriculum.json";
import mcqsJson from "@data/seed/mcqs.json";
import symbolsJson from "@data/seed/symbols.json";
import pdfExtractJson from "@data/seed/pdf_extract.json";
import presetsJson from "@data/presets/presets.json";
import lab01 from "@data/labs/lab_01_basic_dac_speed.json";
import lab02 from "@data/labs/lab_02_electro_latching.json";
import labSchema from "@data/labs/lab_schema.json";

import type {
  LabManifest,
  LevelDoc,
  McqItem,
  McqProgress,
  PresetCircuit,
  SymbolSpec,
  UserNote,
} from "../types";

const NOTES_KEY = "fluidlab_notes_v1";
const MCQ_KEY = "fluidlab_mcq_progress_v1";

function hasTauri(): boolean {
  return typeof window !== "undefined" && "__TAURI_INTERNALS__" in window;
}

async function tauriInvoke<T>(cmd: string, args?: Record<string, unknown>): Promise<T> {
  const internals = (window as unknown as {
    __TAURI_INTERNALS__: { invoke: <R>(c: string, a?: Record<string, unknown>) => Promise<R> };
  }).__TAURI_INTERNALS__;
  return internals.invoke<T>(cmd, args);
}

export const isDesktopTauri = hasTauri;

export const Api = {
  async getLevels(): Promise<LevelDoc[]> {
    if (hasTauri()) {
      try {
        return await tauriInvoke<LevelDoc[]>("get_levels");
      } catch {
        // Fallback cleanly to bundled seed JSON
      }
    }
    return curriculumJson.levels as LevelDoc[];
  },

  async getMcqs(level?: number): Promise<McqItem[]> {
    if (hasTauri()) {
      try {
        return await tauriInvoke<McqItem[]>("get_mcqs", { level: level ?? null });
      } catch {
        // Fallback cleanly
      }
    }
    const all = mcqsJson as McqItem[];
    return level ? all.filter((m) => m.level === level) : all;
  },

  async getSymbols(): Promise<SymbolSpec[]> {
    if (hasTauri()) {
      try {
        return await tauriInvoke<SymbolSpec[]>("get_symbols");
      } catch {
        // Fallback cleanly
      }
    }
    return symbolsJson as SymbolSpec[];
  },

  async getLabs(): Promise<LabManifest[]> {
    if (hasTauri()) {
      try {
        return await tauriInvoke<LabManifest[]>("get_labs");
      } catch {
        // Fallback cleanly
      }
    }
    return [lab01 as LabManifest, lab02 as LabManifest];
  },

  getLabSchema(): Record<string, unknown> {
    return labSchema as Record<string, unknown>;
  },

  getPresets(): PresetCircuit[] {
    return presetsJson as unknown as PresetCircuit[];
  },

  getPdfExtract() {
    return pdfExtractJson;
  },

  async listNotes(): Promise<UserNote[]> {
    if (hasTauri()) {
      try {
        return await tauriInvoke<UserNote[]>("list_notes");
      } catch {
        // Fallback
      }
    }
    try {
      const raw = localStorage.getItem(NOTES_KEY);
      return raw ? (JSON.parse(raw) as UserNote[]) : [];
    } catch {
      return [];
    }
  },

  async saveNote(moduleId: string, content: string, bookmarked: boolean): Promise<void> {
    if (hasTauri()) {
      try {
        await tauriInvoke("save_note", { moduleId, content, bookmarked });
        return;
      } catch {
        // Fallback to localStorage
      }
    }
    const list = await this.listNotes();
    const idx = list.findIndex((n) => n.module_id === moduleId);
    const rec: UserNote = {
      module_id: moduleId,
      content,
      bookmarked,
      updated_at: new Date().toISOString(),
    };
    if (idx >= 0) list[idx] = rec;
    else list.push(rec);
    localStorage.setItem(NOTES_KEY, JSON.stringify(list));
  },

  async listMcqProgress(): Promise<McqProgress[]> {
    if (hasTauri()) {
      try {
        return await tauriInvoke<McqProgress[]>("list_mcq_progress");
      } catch {
        // Fallback
      }
    }
    try {
      const raw = localStorage.getItem(MCQ_KEY);
      return raw ? (JSON.parse(raw) as McqProgress[]) : [];
    } catch {
      return [];
    }
  },

  async recordMcqAttempt(mcqId: string, level: number, correct: boolean): Promise<void> {
    if (hasTauri()) {
      try {
        await tauriInvoke("record_mcq_attempt", { mcqId, level, correct });
        return;
      } catch {
        // Fallback
      }
    }
    const list = await this.listMcqProgress();
    const idx = list.findIndex((p) => p.mcq_id === mcqId);
    const rec: McqProgress = { mcq_id: mcqId, level, correct };
    if (idx >= 0) list[idx] = rec;
    else list.push(rec);
    localStorage.setItem(MCQ_KEY, JSON.stringify(list));
  },

  async syncOnlineResources(): Promise<{ status: string; message: string }> {
    if (hasTauri()) {
      try {
        return await tauriInvoke("sync_online_resources");
      } catch {
        // Fallback
      }
    }
    return {
      status: "offline_ready",
      message:
        "All 5 curriculum levels, 20 modules, 30 MCQs, ISO 1219 symbols, and 5 starter presets are embedded locally for 100% offline use.",
    };
  },
};
