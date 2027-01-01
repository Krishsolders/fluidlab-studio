import type { SimTelemetry } from "../types";

/**
 * Deterministic 1 kHz lumped-parameter simulation mirror of `fluid-core` + `control-core`.
 * Keeps browser preview identical in behavior to the Tauri Rust backend.
 */
export class SimEngine {
  time_s = 0;
  dt = 0.001;
  isHydraulic = false;
  supplyBar = 6.0;
  meterInPct = 100;
  meterOutPct = 45;

  // Cylinder A state
  posA = 0; // m
  velA = 0;
  pA = 0;
  pB = 6.0;
  strokeA = 0.1;
  boreA = 0.04;
  rodA = 0.016;

  // Cylinder B state (for cascade A+B+B-A-)
  posB = 0;
  velB = 0;
  pBA = 0;
  pBB = 6.0;
  strokeB = 0.1;

  // DCV states
  spoolA: "retract" | "extend" | "center" = "retract";
  spoolB: "retract" | "extend" | "center" = "retract";
  pilotA14 = 0;
  pilotA12 = 0;
  pilotB14 = 0;
  pilotB12 = 0;
  overlapA = false;
  overlapB = false;

  // Control engine (24V DC relay & cascade group memory)
  relayK1 = false;
  relayK2 = false;
  sol1M1 = false;
  sol1M2 = false;
  sol2M1 = false;
  sol2M2 = false;

  lastFlowLMin = 0;

  configurePreset(domain: string, supplyBar: number) {
    this.isHydraulic = domain === "hydraulic" || domain === "electro-hydraulic";
    this.supplyBar = supplyBar;
    if (this.isHydraulic) {
      this.boreA = 0.063;
      this.rodA = 0.032;
      this.strokeA = 0.12;
      this.meterOutPct = 70;
    } else {
      this.boreA = 0.04;
      this.rodA = 0.016;
      this.strokeA = 0.1;
      this.meterOutPct = 45;
    }
    this.reset();
  }

  reset() {
    this.time_s = 0;
    this.posA = 0;
    this.velA = 0;
    this.pA = 0;
    this.pB = this.supplyBar;
    this.posB = 0;
    this.velB = 0;
    this.pBA = 0;
    this.pBB = this.supplyBar;
    this.spoolA = "retract";
    this.spoolB = "retract";
    this.pilotA14 = 0;
    this.pilotA12 = 0;
    this.pilotB14 = 0;
    this.pilotB12 = 0;
    this.overlapA = false;
    this.overlapB = false;
    this.relayK1 = false;
    this.relayK2 = false;
    this.sol1M1 = false;
    this.sol1M2 = false;
    this.sol2M1 = false;
    this.sol2M2 = false;
    this.lastFlowLMin = 0;
  }

  stepFrame(input: {
    substeps?: number;
    mode: "manual" | "electro_recip" | "cascade_abba";
    manualP14: boolean;
    manualP12: boolean;
    startBtn: boolean;
    stopBtn: boolean;
    dominantOff: boolean;
  }): SimTelemetry {
    const substeps = input.substeps ?? 16;
    const rho = this.isHydraulic ? 870 : 1.225;
    const cd = this.isHydraulic ? 0.65 : 0.72;
    const aCap = Math.PI * this.boreA * this.boreA * 0.25;
    const aAnn = Math.PI * (this.boreA * this.boreA - this.rodA * this.rodA) * 0.25;
    const deadVol = 1.5e-5;
    const maxArea = this.isHydraulic ? 2.8e-5 : 1.8e-5;
    const areaIn = maxArea * Math.max(0.06, this.meterInPct / 100);
    const areaOut = maxArea * Math.max(0.06, this.meterOutPct / 100);
    const mass = this.isHydraulic ? 35 : 4.5;
    const damp = this.isHydraulic ? 4500 : 120;
    const load = this.isHydraulic ? 18000 : 180;
    const shiftThr = 1.5;

    const orificeFlow = (area: number, dpBar: number) => {
      if (Math.abs(dpBar) < 1e-6) return 0;
      const effRho = this.isHydraulic ? rho : rho * (this.supplyBar + 1.013);
      return Math.sign(dpBar) * cd * area * Math.sqrt((2 * Math.abs(dpBar) * 1e5) / effRho);
    };

    for (let i = 0; i < substeps; i++) {
      // 1. Control Layer (VirtualIOBus equivalent)
      const a0 = this.posA <= this.strokeA * 0.03;
      const a1 = this.posA >= this.strokeA * 0.97;
      const b0 = this.posB <= this.strokeB * 0.03;
      const b1 = this.posB >= this.strokeB * 0.97;

      if (input.mode === "manual") {
        this.relayK1 = false;
        this.relayK2 = false;
        this.sol1M1 = false;
        this.sol1M2 = false;
        this.sol2M1 = false;
        this.sol2M2 = false;
        this.pilotA14 = input.manualP14 ? this.supplyBar : 0;
        this.pilotA12 = input.manualP12 ? this.supplyBar : 0;
        this.pilotB14 = 0;
        this.pilotB12 = 0;
      } else {
        const stopNc = !input.stopBtn;
        this.relayK1 = input.dominantOff
          ? stopNc && (input.startBtn || this.relayK1)
          : input.startBtn || (stopNc && this.relayK1);

        if (!this.relayK1) {
          this.relayK2 = false;
          this.sol1M1 = false;
          this.sol1M2 = false;
          this.sol2M1 = false;
          this.sol2M2 = false;
        } else if (input.mode === "electro_recip") {
          this.sol1M1 = a0;
          this.sol1M2 = a1;
          this.sol2M1 = false;
          this.sol2M2 = false;
        } else {
          // A+ B+ | B- A- 2-group cascade
          if (!this.relayK2 && b1) this.relayK2 = true;
          else if (this.relayK2 && a0 && b0) this.relayK2 = false;

          this.sol1M1 = !this.relayK2 && a0 && b0;
          this.sol2M1 = !this.relayK2 && a1;
          this.sol2M2 = this.relayK2 && b1;
          this.sol1M2 = this.relayK2 && b0 && a1;
        }

        this.pilotA14 = this.sol1M1 ? this.supplyBar : 0;
        this.pilotA12 = this.sol1M2 ? this.supplyBar : 0;
        this.pilotB14 = this.sol2M1 ? this.supplyBar : 0;
        this.pilotB12 = this.sol2M2 ? this.supplyBar : 0;
      }

      // 2. Valve spool switching + signal overlap diagnostics
      const p14A = this.pilotA14 >= shiftThr;
      const p12A = this.pilotA12 >= shiftThr;
      if (p14A && p12A) {
        this.overlapA = true;
      } else {
        this.overlapA = false;
        if (p14A) this.spoolA = "extend";
        else if (p12A) this.spoolA = "retract";
      }

      const p14B = this.pilotB14 >= shiftThr;
      const p12B = this.pilotB12 >= shiftThr;
      if (p14B && p12B) {
        this.overlapB = true;
      } else {
        this.overlapB = false;
        if (p14B) this.spoolB = "extend";
        else if (p12B) this.spoolB = "retract";
      }

      // 3. Cylinder A nodal pressure & kinematics
      const tPA = this.spoolA === "extend" ? this.supplyBar : 0;
      const tPB = this.spoolA === "extend" ? 0 : this.supplyBar;
      const aA = this.spoolA === "extend" ? areaIn : areaOut;
      const aB = this.spoolA === "extend" ? areaOut : areaIn;

      const qA = orificeFlow(aA, tPA - this.pA);
      const qB = orificeFlow(aB, tPB - this.pB);
      const volA = deadVol + aCap * this.posA;
      const volB = deadVol + aAnn * (this.strokeA - this.posA);
      const betaA = this.isHydraulic ? 1.45e9 * 0.08 : 1.4 * (this.pA + 1.013) * 1e5;
      const betaB = this.isHydraulic ? 1.45e9 * 0.08 : 1.4 * (this.pB + 1.013) * 1e5;

      this.pA = Math.max(0, Math.min(this.supplyBar * 1.15, this.pA + ((betaA / volA) * (qA - aCap * this.velA)) * this.dt * 1e-5));
      this.pB = Math.max(0, Math.min(this.supplyBar * 1.15, this.pB + ((betaB / volB) * (qB + aAnn * this.velA)) * this.dt * 1e-5));

      const fA = this.pA * 1e5 * aCap;
      const fB = this.pB * 1e5 * aAnn;
      const fLoad = Math.abs(this.velA) > 1e-5 ? Math.sign(this.velA) * load : Math.max(-Math.abs(fA - fB), Math.min(Math.abs(fA - fB), load));
      const accel = (fA - fB - fLoad - damp * this.velA) / mass;
      this.velA += accel * this.dt;
      this.posA += this.velA * this.dt;
      if (this.posA <= 0) {
        this.posA = 0;
        if (this.velA < 0) this.velA = 0;
      } else if (this.posA >= this.strokeA) {
        this.posA = this.strokeA;
        if (this.velA > 0) this.velA = 0;
      }

      // 4. Cylinder B simplified coupled dynamics (cascade mode)
      if (input.mode === "cascade_abba") {
        const tB1 = this.spoolB === "extend" ? this.supplyBar : 0;
        const tB2 = this.spoolB === "extend" ? 0 : this.supplyBar;
        const qBA = orificeFlow(this.spoolB === "extend" ? areaIn : areaOut, tB1 - this.pBA);
        const qBB = orificeFlow(this.spoolB === "extend" ? areaOut : areaIn, tB2 - this.pBB);
        const vBA = deadVol + aCap * this.posB;
        const vBB = deadVol + aAnn * (this.strokeB - this.posB);
        const bA = 1.4 * (this.pBA + 1.013) * 1e5;
        const bB = 1.4 * (this.pBB + 1.013) * 1e5;
        this.pBA = Math.max(0, Math.min(this.supplyBar * 1.15, this.pBA + ((bA / vBA) * (qBA - aCap * this.velB)) * this.dt * 1e-5));
        this.pBB = Math.max(0, Math.min(this.supplyBar * 1.15, this.pBB + ((bB / vBB) * (qBB + aAnn * this.velB)) * this.dt * 1e-5));
        const accB = (this.pBA * 1e5 * aCap - this.pBB * 1e5 * aAnn - 120 * this.velB) / mass;
        this.velB += accB * this.dt;
        this.posB += this.velB * this.dt;
        if (this.posB <= 0) {
          this.posB = 0;
          if (this.velB < 0) this.velB = 0;
        } else if (this.posB >= this.strokeB) {
          this.posB = this.strokeB;
          if (this.velB > 0) this.velB = 0;
        }
      }

      this.lastFlowLMin = Math.max(Math.abs(qA), Math.abs(qB)) * 60_000;
      this.time_s += this.dt;
    }

    const diagnostics: string[] = [];
    if (this.overlapA) {
      diagnostics.push("Signal overlap on 1V1: opposing pilots 14/X & 12/Y both pressurized! Spool locked.");
    }
    if (this.overlapB) {
      diagnostics.push("Signal overlap on 2V1: opposing pilots 14/X & 12/Y both pressurized! Spool locked.");
    }

    return {
      time_s: this.time_s,
      posA_mm: this.posA * 1000,
      velA_mms: this.velA * 1000,
      pA_bar: this.pA,
      pB_bar: this.pB,
      posB_mm: this.posB * 1000,
      flow_l_min: this.lastFlowLMin,
      spoolA: this.spoolA,
      spoolB: this.spoolB,
      overlapA: this.overlapA,
      overlapB: this.overlapB,
      relayK1: this.relayK1,
      relayK2: this.relayK2,
      sol1M1: this.sol1M1,
      sol1M2: this.sol1M2,
      sol2M1: this.sol2M1,
      sol2M2: this.sol2M2,
      diagnostics,
    };
  }
}
