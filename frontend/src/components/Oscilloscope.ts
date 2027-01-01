import type { SimTelemetry } from "../types";

/**
 * Lightweight HTML5 Canvas oscilloscope plotting cylinder stroke x(t),
 * velocity v(t), and chamber pressures P_A(t), P_B(t).
 */
export class Oscilloscope {
  private canvas: HTMLCanvasElement;
  private ctx: CanvasRenderingContext2D;
  private history: SimTelemetry[] = [];
  private maxPoints = 240;

  constructor(canvas: HTMLCanvasElement) {
    this.canvas = canvas;
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("2D canvas unavailable");
    this.ctx = ctx;
  }

  push(sample: SimTelemetry) {
    this.history.push(sample);
    if (this.history.length > this.maxPoints) this.history.shift();
  }

  clear() {
    this.history = [];
    this.draw(100, 10);
  }

  draw(strokeMaxMm: number, pressureMaxBar: number) {
    const dpr = window.devicePixelRatio || 1;
    const rect = this.canvas.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) return;

    if (this.canvas.width !== Math.round(rect.width * dpr) || this.canvas.height !== Math.round(rect.height * dpr)) {
      this.canvas.width = Math.round(rect.width * dpr);
      this.canvas.height = Math.round(rect.height * dpr);
    }

    const ctx = this.ctx;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const W = rect.width;
    const H = rect.height;
    ctx.clearRect(0, 0, W, H);

    const isLight = document.documentElement.getAttribute("data-theme") === "blueprint";
    ctx.fillStyle = isLight ? "#f4f8fc" : "#090f1a";
    ctx.fillRect(0, 0, W, H);

    // Grid
    ctx.strokeStyle = isLight ? "rgba(15,33,54,0.08)" : "rgba(148,163,184,0.1)";
    ctx.lineWidth = 1;
    for (let i = 1; i < 4; i++) {
      const y = (H / 4) * i;
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(W, y);
      ctx.stroke();
    }
    for (let i = 1; i < 8; i++) {
      const x = (W / 8) * i;
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, H);
      ctx.stroke();
    }

    if (this.history.length < 2) {
      ctx.fillStyle = isLight ? "#5a7490" : "#6c809e";
      ctx.font = "11px monospace";
      ctx.fillText("Oscilloscope ready — press Run to capture x(t), v(t), P_A(t), P_B(t)", 12, H / 2 + 4);
      return;
    }

    const plotSeries = (
      color: string,
      getVal: (s: SimTelemetry) => number,
      min: number,
      max: number,
      dashed = false,
    ) => {
      ctx.save();
      ctx.strokeStyle = color;
      ctx.lineWidth = 1.8;
      if (dashed) ctx.setLineDash([4, 3]);
      ctx.beginPath();
      const span = Math.max(1e-6, max - min);
      this.history.forEach((s, idx) => {
        const px = (idx / (this.maxPoints - 1)) * W;
        const norm = Math.max(0, Math.min(1, (getVal(s) - min) / span));
        const py = H - 8 - norm * (H - 16);
        if (idx === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      });
      ctx.stroke();
      ctx.restore();
    };

    plotSeries("#38bdf8", (s) => s.posA_mm, 0, strokeMaxMm);
    plotSeries("#34d399", (s) => s.velA_mms, -450, 450, true);
    plotSeries("#ef4444", (s) => s.pA_bar, 0, pressureMaxBar);
    plotSeries("#f59e0b", (s) => s.pB_bar, 0, pressureMaxBar);
  }
}
