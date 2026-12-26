"use client";

// ルアーの泳ぎシミュレーター（まずミノー）。計算は lib/lure、3D は scene.ts、図面と盤は Draw.tsx
import { useCallback, useDeferredValue, useEffect, useMemo, useRef, useState } from "react";
import { ENV0, PRESETS, simulate, type Env, type Result } from "../../../lib/lure/physics.ts";
import type { Minnow } from "../../../lib/lure/shape.ts";
import { Bench, Compass, Mini } from "./Draw";
import type { Scene, View } from "./scene";
import css from "./lure.module.css";

const KEY = "lure-lab-2";
const m1 = (v: number) => (v < 0.95 ? `${Math.max(0, Math.round(v * 10) * 10)}cm` : `${v.toFixed(1)}m`);
const VIEWS: [View, string][] = [["free", "ななめ"], ["side", "横"], ["front", "正面"], ["top", "上"]];

function swimName(r: Result) {
  if (r.V < 0.05) return "潮に負けて泳がない";
  if (!r.swim.hz) return "ほぼ揺れない";
  if (r.swim.tumble) return "横倒しになって回る";
  return r.swim.ratio > 1.4 ? "ローリング寄り" : r.swim.ratio < 0.6 ? "ウォブリング寄り" : "ウォブンロール";
}
const windWords = (d: number) => { const a = d > 180 ? 360 - d : d; return a <= 30 ? "向かい風" : a >= 150 ? "追い風" : a < 75 ? "ななめ向かい風" : a > 105 ? "ななめ追い風" : "横風"; };
const tideWords = (d: number) => { const a = d > 180 ? 360 - d : d; return a <= 30 ? "手前へ流れる" : a >= 150 ? "沖へ流れる" : a < 75 ? "ななめ手前へ" : a > 105 ? "ななめ沖へ" : "横へ流れる"; };

function Range(p: { id: string; label: string; unit: string; v: number; min: number; max: number; step: number; on: (v: number) => void }) {
  const d = p.step < 0.1 ? 2 : p.step < 1 ? 1 : 0;
  return (
    <div className={css.range}>
      <label htmlFor={p.id}>{p.label}</label>
      <output htmlFor={p.id}>{p.v.toFixed(d)}<small>{p.unit}</small></output>
      <input id={p.id} type="range" min={p.min} max={p.max} step={p.step} value={p.v} style={{ "--p": `${((p.v - p.min) / (p.max - p.min)) * 100}%` } as React.CSSProperties} onChange={(e) => p.on(Number(e.target.value))} />
    </div>
  );
}

/** 横から見た水の中。右が自分、左が沖（3D と同じ向きに泳ぐ） */
function Side({ r, env, keep }: { r: Result; env: Env; keep: Result | null }) {
  const box = useRef<SVGSVGElement>(null), dot = useRef<SVGGElement>(null), cord = useRef<SVGLineElement>(null), [w, setW] = useState(640);
  useEffect(() => {
    const el = box.current; if (!el) return;
    const ro = new ResizeObserver(() => setW(el.clientWidth || 640)); ro.observe(el);
    return () => ro.disconnect();
  }, []);
  const h = w > 700 ? 340 : 210, L = 16, R = 58, sea = 38, H = h - sea - 24;
  const far = Math.max(env.cast, r.track[0]?.x ?? 0, ...(keep?.track.map((p) => p.x) ?? [0]));
  const deep = Math.max(1, Math.ceil(Math.max(r.max, keep?.max ?? 0) * 1.3 * 2) / 2);
  const X = useCallback((x: number) => w - R - (x / far) * (w - L - R), [far, w]), Y = useCallback((z: number) => sea + (z / deep) * H, [deep, H]);
  const path = (t: Result["track"], k = 1) => t.map((p, i) => `${i ? "L" : "M"}${X(p.x).toFixed(1)} ${Y(Math.min(deep, p.z * k)).toFixed(1)}`).join("");
  const band = path(r.track, 0.75) + [...r.track].reverse().map((p) => `L${X(p.x).toFixed(1)} ${Y(Math.min(deep, env.depth, p.z * 1.25)).toFixed(1)}`).join("") + "Z";
  useEffect(() => {
    const n = r.track.length; if (!n) return;
    const put = (i: number) => {
      const p = r.track[Math.min(n - 1, i)], x = X(p.x), y = Y(p.z);
      dot.current?.setAttribute("transform", `translate(${x.toFixed(1)} ${y.toFixed(1)})`); cord.current?.setAttribute("x1", String(x)); cord.current?.setAttribute("y1", String(y));
    };
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return put(n >> 1);
    let id = 0; const t0 = performance.now();
    const go = (t: number) => { put(Math.floor((((t - t0) / 9000 + 0.3) % 1) * n)); id = requestAnimationFrame(go); };
    id = requestAnimationFrame(go);
    return () => cancelAnimationFrame(id);
  }, [r, X, Y]);
  const step = deep <= 1.5 ? 0.5 : deep <= 4 ? 1 : deep <= 8 ? 2 : 5, ys: number[] = [];
  for (let z = step; z <= deep + 1e-6; z += step) ys.push(z);
  return (
    <svg ref={box} className={css.side} height={h} viewBox={`0 0 ${w} ${h}`} role="img" aria-label={`横から見た泳ぐ深さ。いちばん深い所は約${m1(r.max)}`}>
      {ys.map((z) => <g key={z}><line x1={0} x2={w - 44} y1={Y(z)} y2={Y(z)} className={css.grid} /><text x={w - 12} y={Y(z) + 4} textAnchor="end">{z}m</text></g>)}
      {env.depth <= deep && <rect x={0} y={Y(env.depth)} width={w} height={h - Y(env.depth)} className={css.floor} />}
      <path d={band} className={css.band} />
      {keep && <path d={path(keep.track)} className={css.keep} />}
      <line ref={cord} x2={w - R + 6} y2={12} x1={X(0)} y1={sea} className={css.cord} />
      <path d={path(r.track)} className={css.path} />
      <line x1={0} x2={w} y1={sea} y2={sea} className={css.surface} />
      <path d={`M${w - R + 6} 12L${w - 14} ${sea - 5}`} className={css.rod} />
      <g ref={dot}><circle r="6" className={css.dot} /></g>
      <text x={L} y={h - 6}>{Math.round(far)}m 沖</text>
      <text x={w - R} y={h - 6} textAnchor="end">足もと</text>
      <text x={L} y={24}>帯は推定の幅（±25%）{keep ? "、点線は前の設定" : ""}</text>
    </svg>
  );
}

export default function LureLab() {
  const [m, setM] = useState<Minnow>(PRESETS[0].m), [env, setEnv] = useState<Env>(ENV0), [view, setView] = useState<View>("free");
  const [slow, setSlow] = useState(true), [keep, setKeep] = useState<Result | null>(null), [no3d, setNo3d] = useState(false);
  const canvas = useRef<HTMLCanvasElement>(null), scene = useRef<Scene | null>(null), loaded = useRef(false);
  const dm = useDeferredValue(m), de = useDeferredValue(env);
  const r = useMemo(() => simulate(dm, de), [dm, de]);
  const latest = useRef({ m: dm, r, slow, view }); latest.current = { m: dm, r, slow, view };

  useEffect(() => {
    try {
      const s = JSON.parse(localStorage.getItem(KEY) ?? "null");
      const ok = (a: object, b: object) => Object.entries(a).every(([k, v]) => typeof (b as Record<string, unknown>)?.[k] === typeof v);
      if (s && ok(PRESETS[0].m, s.m) && ok(ENV0, s.env)) { setM(s.m); setEnv(s.env); }
    } catch { /* 保存が使えない端末 */ }
    loaded.current = true;
  }, []);
  useEffect(() => { if (loaded.current) try { localStorage.setItem(KEY, JSON.stringify({ m, env })); } catch { /* 同上 */ } }, [m, env]);

  const slope = (x: Result) => { const p = x.track[x.track.length >> 1]; return p ? Math.min(0.9, Math.atan2(p.z + 0.5, Math.max(1, p.x)) + 0.12) : 0.2; };
  useEffect(() => {
    let id = 0, dead = false, last = 0, seen = true;
    const io = new IntersectionObserver((e) => { seen = e[e.length - 1].isIntersecting; });
    if (canvas.current) io.observe(canvas.current);
    import("./scene").then(({ createScene }) => {
      if (dead || !canvas.current) return;
      const s = (scene.current = createScene(canvas.current)), l = latest.current;
      s.set(l.m, l.r.V, slope(l.r)); s.slow(l.slow ? 0.25 : 1); s.view(l.view);
      const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
      const go = (t: number) => { if (seen) s.frame(still ? 0 : (t - last) / 1000); last = t; id = requestAnimationFrame(go); };
      id = requestAnimationFrame(go);
    }).catch(() => setNo3d(true));
    return () => { dead = true; cancelAnimationFrame(id); io.disconnect(); scene.current?.dispose(); scene.current = null; };
  }, []);
  useEffect(() => { scene.current?.set(dm, r.V, slope(r)); }, [dm, r]);
  useEffect(() => { scene.current?.view(view); }, [view]);
  useEffect(() => { scene.current?.slow(slow ? 0.25 : 1); }, [slow]);

  const L = (k: keyof Minnow) => (v: number) => setM((o) => ({ ...o, [k]: v }));
  const E = (k: keyof Env) => (v: number) => setEnv((o) => ({ ...o, [k]: v }));
  const preset = PRESETS.find((p) => JSON.stringify(p.m) === JSON.stringify(m))?.id;
  const dead = r.V < 0.05, d = Math.abs(r.drift);
  const facts: [string, string, string][] = [
    ["往復", r.swim.hz ? r.swim.hz.toFixed(1) : "0", "回/秒"],
    ["尾の振り", `±${Math.round(r.swim.yaw)}`, "度"],
    ["左右の傾き", `±${Math.round(r.swim.roll)}`, "度"],
    [r.swim.pitch >= 0 ? "頭下がり" : "尾下がり", `${Math.round(Math.abs(r.swim.pitch))}`, "度"],
    [d < 0.03 ? "止めると" : r.drift > 0 ? "止めると浮く" : "止めると沈む", d < 0.03 ? "静止" : `${Math.round(d * 100)}`, d < 0.03 ? "" : "cm/秒"],
  ];

  return (
    <article className={`wide ${css.lab}`}>
      <div className={css.stage}>
        <canvas ref={canvas} aria-label="泳ぐミノーの3D表示。ドラッグで向きを変えられます" />
        <h1>ルアーの泳ぎシミュレーター</h1>
        {no3d && <p className={css.no3d}>この端末では3Dを表示できません。数字と図はそのまま使えます。</p>}
        <div className={css.answer}>
          <p>{swimName(r)}</p>
          <strong>{dead ? "—" : r.hi < 0.1 ? "水面直下" : <>{Math.max(0, r.lo).toFixed(1)}<i>–</i>{r.hi.toFixed(1)}<small>m</small></>}</strong>
          <span>{r.bottom ? "を泳ぎ、底に当たります" : "を泳ぐ"}</span>
        </div>
        <div className={css.views}>
          <div role="group" aria-label="見る向き">{VIEWS.map(([k, n]) => <button key={k} type="button" aria-pressed={view === k} onClick={() => { setView(k); scene.current?.view(k); }}>{n}</button>)}</div>
          <button type="button" aria-pressed={slow} onClick={() => setSlow(!slow)}>スロー</button>
        </div>
      </div>

      <div className={css.read}>
        <dl>{facts.map(([a, b, c], i) => <div key={i}><dt>{a}</dt><dd>{b}<small>{c}</small></dd></div>)}</dl>
        <Side r={r} env={de} keep={keep} />
      </div>

      <div className={css.ctl}>
        <section>
          <div className={css.presets} role="group" aria-label="ミノーの型">
            {PRESETS.map((p) => <button key={p.id} type="button" aria-pressed={preset === p.id} onClick={() => setM(p.m)}><Mini m={p.m} />{p.name}</button>)}
          </div>
          <Bench m={m} set={(p) => setM((o) => ({ ...o, ...p }))} />
          <p className={css.tip}>赤い点をつかんで、形とウエイトの位置を変えられます。</p>
          <Range id="mass" label="重さ" unit="g" v={m.mass} min={4} max={45} step={0.5} on={L("mass")} />
          <details>
            <summary>数字で決める</summary>
            <Range id="len" label="全長" unit="mm" v={m.L} min={50} max={180} step={1} on={L("L")} />
            <Range id="hei" label="体高" unit="mm" v={m.H} min={8} max={32} step={0.5} on={L("H")} />
            <Range id="wid" label="体幅" unit="mm" v={m.B} min={6} max={28} step={0.5} on={L("B")} />
            <Range id="lipL" label="リップの長さ" unit="mm" v={m.lipL} min={5} max={35} step={1} on={L("lipL")} />
            <Range id="lipW" label="リップの幅" unit="mm" v={m.lipW} min={5} max={30} step={1} on={L("lipW")} />
            <Range id="lipA" label="リップの角度" unit="度" v={m.lipA} min={10} max={90} step={1} on={L("lipA")} />
            <Range id="cg" label="ウエイトの前後（頭から）" unit="%" v={m.cg} min={35} max={58} step={1} on={L("cg")} />
            <Range id="low" label="ウエイトの低さ" unit="mm" v={m.low} min={0.5} max={6} step={0.5} on={L("low")} />
          </details>
        </section>
        <section>
          <div className={css.pads}>
            <Compass name="風" unit="m/s" v={env.wind} max={15} step={0.5} deg={env.windDir} words={windWords} set={(v, g) => setEnv((o) => ({ ...o, wind: v, windDir: g }))} />
            <Compass name="潮" unit="m/s" v={env.current} max={1.5} step={0.05} deg={env.currentDir} words={tideWords} set={(v, g) => setEnv((o) => ({ ...o, current: v, currentDir: g }))} />
          </div>
          <Range id="spd" label="巻く速さ" unit="m/s" v={env.speed} min={0.2} max={2.5} step={0.05} on={E("speed")} />
          <Range id="cast" label="投げた距離" unit="m" v={env.cast} min={10} max={100} step={1} on={E("cast")} />
          <Range id="pe" label="PE" unit="号" v={env.pe} min={0.4} max={4} step={0.1} on={E("pe")} />
          <Range id="ld" label="リーダー" unit="号" v={env.leader} min={1} max={16} step={0.5} on={E("leader")} />
          <details>
            <summary>足場・水深・リーダーの種類</summary>
            <Range id="tip" label="竿先の高さ" unit="m" v={env.tip} min={0} max={8} step={0.1} on={E("tip")} />
            <Range id="dep" label="水深" unit="m" v={env.depth} min={0.5} max={20} step={0.5} on={E("depth")} />
            <Range id="ldl" label="リーダーの長さ" unit="m" v={env.leaderLen} min={0} max={5} step={0.5} on={E("leaderLen")} />
            <div className={css.pick} role="group" aria-label="リーダーの素材">
              {([["fluoro", "フロロ"], ["nylon", "ナイロン"]] as const).map(([k, n]) => <button key={k} type="button" aria-pressed={env.leaderMat === k} onClick={() => setEnv((o) => ({ ...o, leaderMat: k }))}>{n}</button>)}
            </div>
          </details>
        </section>
        <div className={css.acts}>
          <button type="button" onClick={() => setKeep(keep ? null : r)}>{keep ? "くらべるのをやめる" : "今の設定を残してくらべる"}</button>
          <button type="button" onClick={() => { setM(PRESETS[0].m); setEnv(ENV0); setKeep(null); }}>最初にもどす</button>
        </div>
        <details className={css.note}>
          <summary>計算の根拠と推定</summary>
          <p>体の形から出した浮力、重さ、リップが受ける水の力、糸が水と風から受ける力をつり合わせて、深さを計算しています。</p>
          <p>揺れは、112mm のミノー1つを使った<a href="https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/1900-14.pdf">回流水槽の実験</a>と、市販ミノーの水中映像に合わせました。深さと体の角度は、市販ミノー5つの公表値と見くらべています。レンジ0.5〜0.8mの129mmでは1.2mと出るなど、深めに出る型があります。</p>
          <p>フックの抵抗と、図の±25%の帯は推定です。波、竿の操作、早巻きで泳ぎが破綻する限界は入っていません。横向きの潮は、ルアーに当たる水の速さとしてだけ計算しています。</p>
        </details>
      </div>
    </article>
  );
}
