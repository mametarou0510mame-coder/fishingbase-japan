"use client";

// 手でさわる部品：ミノーの図面（リップ・ウエイト・背・尾をつかんで動かす）と、風・潮の向きの盤
import { useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import { lipRoot, section, type Minnow } from "../../../lib/lure/shape.ts";
import css from "./lure.module.css";

const lim = (v: number, a: number, b: number, s: number) => Math.min(b, Math.max(a, Math.round(v / s) * s));
const RAD = Math.PI / 180;

/** 横から見た輪郭（mm、頭が右、上が −y） */
export function outline(m: Minnow) {
  const t: string[] = [], b: string[] = [];
  for (let i = 0; i <= 40; i++) {
    const u = 0.5 - 0.5 * Math.cos((Math.PI * i) / 40), s = section(m, u), x = ((0.5 - u) * m.L).toFixed(2);
    t.push(`${x} ${(-s.top).toFixed(2)}`); b.unshift(`${x} ${(-s.bot).toFixed(2)}`);
  }
  return `M${t.join("L")}L${b.join("L")}Z`;
}
export function lipPath(m: Minnow, w = 1.3) {
  const r = lipRoot(m), c = Math.cos(m.lipA * RAD), s = Math.sin(m.lipA * RAD), x = r.x + c * m.lipL, y = -r.y + s * m.lipL;
  return { x, y, rx: r.x, ry: -r.y, d: `M${r.x - s * w} ${-r.y - c * w}L${x - s * w * 0.6} ${y - c * w * 0.6}L${x + s * w * 0.6} ${y + c * w * 0.6}L${r.x + s * w} ${-r.y + c * w}Z` };
}

export function Mini({ m }: { m: Minnow }) {
  return <svg viewBox="-68 -13 158 34" aria-hidden="true"><path d={outline(m)} /><path d={lipPath(m).d} /></svg>;
}

type Grab = "lip" | "cg" | "back" | "tail";
export function Bench({ m, set }: { m: Minnow; set: (p: Partial<Minnow>) => void }) {
  const svg = useRef<SVGSVGElement>(null), held = useRef<Grab | null>(null), [hold, setHold] = useState<number[] | null>(null);
  const l = lipPath(m), r = lipRoot(m), top = section(m, 0.45), cx = (0.5 - m.cg / 100) * m.L, base = -(section(m, m.cg / 100).top + section(m, m.cg / 100).bot) / 2, cy = base + m.low * 1.3;
  // つかんでいる間は図の縮尺を止める（動かすたびに縮尺が変わると、指から離れていく）
  const x0 = -m.L / 2 - 16, x1 = Math.max(m.L / 2 + 14, l.x + 12), w = x1 - x0, h = Math.max(w * 0.42, l.y + m.H * 0.7 + 22), y0 = -m.H * 0.62 - (h - (l.y + m.H * 0.62)) * 0.42;
  const box = hold ?? [x0, y0, w, h], k = box[2] / 340; // 画面での大きさをそろえる
  const move = (e: PointerEvent) => {
    const g = held.current, el = svg.current; if (!g || !el) return;
    const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(el.getScreenCTM()!.inverse());
    if (g === "lip") set({ lipL: lim(Math.hypot(p.x - r.x, p.y + r.y), 5, 35, 1), lipA: lim(Math.atan2(p.y + r.y, p.x - r.x) / RAD, 10, 90, 1) });
    if (g === "cg") set({ cg: lim((0.5 - p.x / m.L) * 100, 35, 58, 1), low: lim((p.y - base) / 1.3, 0.5, 6, 0.5) });
    if (g === "back") set({ H: lim((-p.y / top.top) * m.H, 8, 32, 0.5) });
    if (g === "tail") set({ L: lim(m.L + (-m.L / 2 - p.x) * 0.5, 50, 180, 1) });
  };
  const drop = () => { held.current = null; setHold(null); };
  const key = (g: Grab) => (e: KeyboardEvent) => {
    const x = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0, y = e.key === "ArrowUp" ? 1 : e.key === "ArrowDown" ? -1 : 0;
    if (!x && !y) return; e.preventDefault();
    if (g === "lip") set({ lipL: lim(m.lipL + x, 5, 35, 1), lipA: lim(m.lipA - y * 2, 10, 90, 1) });
    if (g === "cg") set({ cg: lim(m.cg - x, 35, 58, 1), low: lim(m.low - y * 0.5, 0.5, 6, 0.5) });
    if (g === "back") set({ H: lim(m.H + (y || x) * 0.5, 8, 32, 0.5) });
    if (g === "tail") set({ L: lim(m.L - (x || -y), 50, 180, 1) });
  };
  const grip = (g: Grab, x: number, y: number, name: string, now: string) => (
    <g className={css.grip} transform={`translate(${x} ${y})`} tabIndex={0} role="slider" aria-label={`${name}（矢印キーで動く）`} aria-valuenow={0} aria-valuetext={now} onKeyDown={key(g)}
      onPointerDown={(e) => { held.current = g; setHold(box); (e.currentTarget as Element).setPointerCapture(e.pointerId); }} onPointerMove={move} onPointerUp={drop} onPointerCancel={drop}>
      <circle r={19 * k} className={css.hit} /><circle r={6.5 * k} className={css.knob} />
    </g>
  );
  const fs = 12.5 * k, belly = -section(m, 0.36).bot;
  return (
    <svg ref={svg} className={css.bench} viewBox={box.join(" ")} role="group" aria-label="ミノーの図面。赤い点をつかんで形を変えます">
      <path d={outline(m)} className={css.body} />
      <path d={lipPath(m).d} className={css.lip} />
      <circle cx={m.L * 0.41} cy={-section(m, 0.09).top * 0.3} r={m.H * 0.13} className={css.eye} />
      {[0.36, 1].map((u) => { const x = (0.5 - u) * m.L, y = u === 1 ? 0 : belly, q = m.L / 125; return <path key={u} className={css.hook} d={`M${x} ${y}v${8 * q}q0 ${5 * q} ${4 * q} ${5 * q}t${4 * q} ${-5 * q}M${x} ${y + 8 * q}q0 ${5 * q} ${-4 * q} ${5 * q}t${-4 * q} ${-5 * q}`} />; })}
      <circle cx={cx} cy={cy} r={Math.max(2.4, Math.cbrt(m.mass) * 1.5)} className={css.sinker} />
      <g fontSize={fs} className={css.tags}>
        <text x={Math.min(l.x, box[0] + box[2] - 4 * k)} y={l.y + 24 * k} textAnchor="end">リップ {m.lipL}mm・{m.lipA}°</text>
        <text x={cx} y={-top.top - 26 * k} textAnchor="middle">体高 {m.H}mm</text>
        <text x={cx - 13 * k} y={cy + 4 * k} textAnchor="end" className={css.inside}>ウエイト</text>
        <text x={box[0] + 4 * k} y={-top.top - 26 * k}>全長 {m.L}mm</text>
      </g>
      {grip("tail", -m.L / 2, 0, "全長", `${m.L}ミリ`)}
      {grip("back", 0.05 * m.L, -top.top, "体高", `${m.H}ミリ`)}
      {grip("cg", cx, cy, "ウエイトの位置", `頭から${m.cg}パーセント、低さ${m.low}ミリ`)}
      {grip("lip", l.x, l.y, "リップの長さと角度", `${m.lipL}ミリ、${m.lipA}度`)}
    </svg>
  );
}

/** 上から見た盤。下が自分、上が沖。矢印の先をつかんで向きと強さを決める。dir は「どちらから/どちらへ」を from で切りかえる */
export function Compass(p: { name: string; unit: string; v: number; max: number; step: number; deg: number; set: (v: number, deg: number) => void; words: (deg: number) => string }) {
  const svg = useRef<SVGSVGElement>(null), held = useRef(false);
  // deg: 0=沖から手前へ, 90=横, 180=手前から沖へ（矢印の進む向き）
  const a = p.deg * RAD, len = (p.v / p.max) * 40, x = Math.sin(a) * len, y = Math.cos(a) * len;
  const put = (v: number, d: number) => { const n = ((Math.round(d / 5) * 5) % 360 + 360) % 360; p.set(lim(v, 0, p.max, p.step), n); };
  const move = (e: PointerEvent) => {
    if (!held.current || !svg.current) return;
    const q = new DOMPoint(e.clientX, e.clientY).matrixTransform(svg.current.getScreenCTM()!.inverse());
    put((Math.hypot(q.x, q.y) / 40) * p.max, Math.atan2(q.x, q.y) / RAD);
  };
  const key = (e: KeyboardEvent) => {
    const d = e.key === "ArrowRight" ? 15 : e.key === "ArrowLeft" ? -15 : 0, s = e.key === "ArrowUp" ? 1 : e.key === "ArrowDown" ? -1 : 0;
    if (!d && !s) return; e.preventDefault(); put(p.v + s * p.step * 2, p.deg + d);
  };
  return (
    <div className={css.compass}>
      <svg ref={svg} viewBox="-52 -52 104 104" tabIndex={0} role="slider" aria-label={`${p.name}（左右で向き、上下で強さ）`} aria-valuemin={0} aria-valuemax={p.max} aria-valuenow={p.v} aria-valuetext={`${p.v}${p.unit} ${p.words(p.deg)}`} onKeyDown={key}
        onPointerDown={(e) => { held.current = true; e.currentTarget.setPointerCapture(e.pointerId); move(e); }} onPointerMove={move} onPointerUp={() => (held.current = false)} onPointerCancel={() => (held.current = false)}>
        <circle r="46" className={css.dial} /><circle r="23" className={css.ring} />
        <text y="-35" textAnchor="middle">沖</text><text y="42" textAnchor="middle">自分</text>
        {len > 1 && <line x1={-x * 0.25} y1={-y * 0.25} x2={x} y2={y} className={css.arrow} />}
        <circle cx={x} cy={y} r="6" className={css.knob} />
      </svg>
      <p><span>{p.name}</span><b>{p.v ? p.v.toFixed(p.step < 0.1 ? 2 : 1) : "0"}<small>{p.unit}</small></b><span>{p.v ? p.words(p.deg) : "なし"}</span></p>
    </div>
  );
}
