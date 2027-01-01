export type NavTab =
  | "learn"
  | "sim"
  | "mcq"
  | "calc"
  | "labs"
  | "resources";

export type PortNotation = "pneumatic" | "hydraulic";

export interface ResearchSpotlight {
  title: string;
  summary: string;
  themes: string[];
}

export interface FormulaBlock {
  label: string;
  latex: string;
}

export interface ComparisonTable {
  caption: string;
  headers: string[];
  rows: string[][];
}

export interface ModuleSection {
  heading: string;
  body: string;
}

export interface ModuleDoc {
  id: string;
  title: string;
  summary: string;
  standards: string[];
  pdf_ref: string;
  calculator_id?: string;
  sections: ModuleSection[];
  formulas?: FormulaBlock[];
  table?: ComparisonTable;
  real_world: string;
}

export interface LevelDoc {
  level: number;
  slug: string;
  title: string;
  subtitle: string;
  pdf_sources: string[];
  research_spotlight: ResearchSpotlight;
  modules: ModuleDoc[];
}

export interface McqItem {
  id: string;
  level: number;
  module_id: string;
  question: string;
  options: string[];
  correct_index: number;
  explanation: string;
  standards: string[];
}

export interface SymbolSpec {
  id: string;
  category: "pneumatic" | "hydraulic" | "electrical";
  name: string;
  iso_ref: string;
  bis_ref: string;
  pneumatic_ports: string[];
  hydraulic_ports: string[];
  description: string;
  typical_range: string;
  notes: string;
}

export interface TelemetryAssertion {
  metric: string;
  operator: string;
  value: number;
  max_value?: number;
  unit: string;
  label: string;
}

export interface LabManifest {
  id: string;
  level: number;
  title: string;
  domain?: string;
  estimated_minutes?: number;
  standards?: string[];
  objectives: string[];
  starter_circuit: string;
  expected_telemetry_assertions?: TelemetryAssertion[];
  notes: string;
  author?: string;
  version?: string;
}

export interface CircuitNode {
  id: string;
  type: string;
  label: string;
  x: number;
  y: number;
  state: Record<string, unknown>;
}

export interface CircuitConnection {
  id: string;
  from: string;
  from_port: string;
  to: string;
  to_port: string;
  kind: "fluid" | "pilot" | "electric";
  points: [number, number][];
}

export interface PresetCircuit {
  id: string;
  name: string;
  domain: "pneumatic" | "hydraulic" | "electro-pneumatic" | "electro-hydraulic";
  description: string;
  supply_pressure_bar: number;
  nodes: CircuitNode[];
  connections: CircuitConnection[];
  control_mode?: "electro_recip" | "cascade_abba";
}

export interface SimTelemetry {
  time_s: number;
  posA_mm: number;
  velA_mms: number;
  pA_bar: number;
  pB_bar: number;
  posB_mm: number;
  flow_l_min: number;
  spoolA: "retract" | "extend" | "center";
  spoolB: "retract" | "extend" | "center";
  overlapA: boolean;
  overlapB: boolean;
  relayK1: boolean;
  relayK2: boolean;
  sol1M1: boolean;
  sol1M2: boolean;
  sol2M1: boolean;
  sol2M2: boolean;
  diagnostics: string[];
}

export interface UserNote {
  module_id: string;
  content: string;
  bookmarked: boolean;
  updated_at: string;
}

export interface McqProgress {
  mcq_id: string;
  level: number;
  correct: boolean;
}
