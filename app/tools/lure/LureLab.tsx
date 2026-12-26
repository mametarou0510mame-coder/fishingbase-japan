"use client";

// ルアーの泳ぎシミュレーター（まずミノー）。計算は lib/lure、3D は scene.ts
import { useCallback, useDeferredValue, useEffect, useMemo, useRef, useState } from "react";
import { ENV0, PRESETS, simulate, type Env, type Result } from "../../../lib/lure/physics.ts";
import type { Minnow } from "../../../lib/lure/shape.ts";
import type { Scene } from "./scene";
import css from "./lure.module.css";

type Tab = "lure" | "line" | "sea" | "reel";
const TABS: [Tab, string][] = [["lure", "ルアー"], ["line", "糸"], ["sea", "風・潮"], ["reel", "巻き方"]];
const KEY = "lure-lab-1";
const m1 = (v: number) => (v < 0.95 ? `${Math.max(0, Math.round(v * 10) * 10)}cm` : `${v.toFixed(1)}m`);
const span = (a: number, b: number) => (b < 0.1 ? "水面のすぐ下" : a < 0.05 ? `水面〜${m1(b)}` : m1(a) === m1(b) ? `約${m1(b)}` : `${m1(a)}〜${m1(b)}`);

function swimName(r: Result) {
  if (!r.swim.hz) return "ほぼ揺れない";
  if (r.swim.tumble) return "横倒しになって回る";
  return r.swim.ratio > 1.3 ? "ローリング寄り" : r.swim.ratio < 0.6 ? "ウォブリング寄り" : "ウォブンロール";
}
const driftText = (d: number) => (Math.abs(d) < 0.03 ? "ほぼその場に止まる" : `1秒に約${Math.round(Math.abs(d) * 100)}cm${d > 0 ? "浮く" : "沈む"}`);

function Slider(p: { id: string; label: string; unit: string; v: number; min: number; max: number; step: number; lo?: string; hi?: string; on: (v: number) => void }) {
  const d = p.step < 0.1 ? 2 : p.step < 1 ? 1 : 0;
  return (
    <div className={css.slider}>
      <label htmlFor={p.id}>{p.label}</label>
      <output htmlFor={p.id}>{p.v.toFixed(d)}{p.unit}</output>
      <input id={p.id} type="range" min={p.min} max={p.max} step={p.step} value={p.v} onChange={(e) => p.on(Number(e.target.value))} />
      {p.lo && <span className={css.ends}><span>{p.lo}</span><span>{p.hi}</span></span>}
    </div>
  );
}
function Pick<T extends string | number>(p: { label: string; v: T; opts: [T, string][]; on: (v: T) => void }) {
  return (
    <div className={css.pick} role="group" aria-label={p.label}>
      <span>{p.label}</span>
      <div>{p.opts.map(([k, n]) => <button key={String(k)} type="button" aria-pressed={p.v === k} onClick={() => p.on(k)}>{n}</button>)}</div>
    </div>
  );
}

/** 横から見た図。左が自分、右が沖 */
function Side({ r, env, keep }: { r: Result; env: Env; keep: Result | null }) {
  const box = useRef<SVGSVGElement>(null), dot = useRef<SVGGElement>(null), [w, setW] = useState(640);
  useEffect(() => {
    const el = box.current; if (!el) return;
    const ro = new ResizeObserver(() => setW(el.clientWidth || 640)); ro.observe(el);
    return () => ro.disconnect();
  }, []);
  const h = 230, L = 44, R = 14, sea = 40, H = h - sea - 26;
  const far = Math.max(env.cast, r.track[0]?.x ?? 0, ...(keep?.track.map((p) => p.x) ?? [0]));
  const deep = Math.max(1, Math.ceil(Math.max(r.max, keep?.max ?? 0) * 1.3 * 2) / 2);
  const X = useCallback((x: number) => L + (x / far) * (w - L - R), [far, w]), Y = useCallback((z: number) => sea + (z / deep) * H, [deep, H]);
  const path = (t: Result["track"], k = 1) => t.map((p, i) => `${i ? "L" : "M"}${X(p.x).toFixed(1)} ${Y(Math.min(deep, p.z * k)).toFixed(1)}`).join("");
  const band = path(r.track, 0.75) + [...r.track].reverse().map((p) => `L${X(p.x).toFixed(1)} ${Y(Math.min(deep, env.depth, p.z * 1.25)).toFixed(1)}`).join("") + "Z";
  useEffect(() => {
    const n = r.track.length; if (!n) return;
    const put = (i: number) => { const p = r.track[Math.min(n - 1, i)]; dot.current?.setAttribute("transform", `translate(${X(p.x).toFixed(1)} ${Y(p.z).toFixed(1)})`); };
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return put(n >> 1);
    let id = 0; const t0 = performance.now();
    const go = (t: number) => { put(Math.floor((((t - t0) / 9000 + 0.4) % 1) * n)); id = requestAnimationFrame(go); };
    id = requestAnimationFrame(go);
    return () => cancelAnimationFrame(id);
  }, [r, X, Y]);
  const step = deep <= 1.5 ? 0.5 : deep <= 4 ? 1 : deep <= 8 ? 2 : 5, ys: number[] = [];
  for (let z = step; z <= deep + 1e-6; z += step) ys.push(z);
  return (
    <svg ref={box} className={css.side} height={h} viewBox={`0 0 ${w} ${h}`} role="img" aria-label={`横から見た図。いちばん深い所は約${m1(r.max)}`}>
      <rect x={L} y={sea} width={w - L - R} height={H} className={css.water} />
      {ys.map((z) => <g key={z}><line x1={L} x2={w - R} y1={Y(z)} y2={Y(z)} className={css.grid} /><text x={L - 6} y={Y(z) + 4} textAnchor="end">{z}m</text></g>)}
      <text x={L - 6} y={sea + 4} textAnchor="end">水面</text>
      {env.depth <= deep && <rect x={L} y={Y(env.depth)} width={w - L - R} height={h - 26 - Y(env.depth)} className={css.floor} />}
      <path d={band} className={css.band} />
      {keep && <path d={path(keep.track)} className={css.keep} />}
      <path d={path(r.track)} className={css.path} />
      <line x1={L} x2={w - R} y1={sea} y2={sea} className={css.surface} />
      <g ref={dot}><circle r="6" className={css.dot} /></g>
      <text x={L} y={h - 8}>足もと</text>
      <text x={w - R} y={h - 8} textAnchor="end">{Math.round(far)}m 先</text>
      <text x={(L + w - R) / 2} y={h - 8} textAnchor="middle">← 巻く向き</text>
      <text x={w - R} y={22} textAnchor="end">うすい帯は推定の幅（±25%）{keep ? "・点線は残した設定" : ""}</text>
    </svg>
  );
}

export default function LureLab() {
  const [m, setM] = useState<Minnow>(PRESETS[0].m), [env, setEnv] = useState<Env>(ENV0), [tab, setTab] = useState<Tab>("lure");
  const [more, setMore] = useState(false), [slow, setSlow] = useState(true), [keep, setKeep] = useState<Result | null>(null), [no3d, setNo3d] = useState(false);
  const canvas = useRef<HTMLCanvasElement>(null), scene = useRef<Scene | null>(null), loaded = useRef(false);
  const dm = useDeferredValue(m), de = useDeferredValue(env);
  const r = useMemo(() => simulate(dm, de), [dm, de]);
  const latest = useRef({ m: dm, r, slow }); latest.current = { m: dm, r, slow };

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
      s.set(l.m, l.r.V, slope(l.r)); s.slow(l.slow ? 0.25 : 1);
      const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
      const go = (t: number) => { if (seen) s.frame(still ? 0 : (t - last) / 1000); last = t; id = requestAnimationFrame(go); };
      id = requestAnimationFrame(go);
    }).catch(() => setNo3d(true));
    return () => { dead = true; cancelAnimationFrame(id); io.disconnect(); scene.current?.dispose(); scene.current = null; };
  }, []);
  useEffect(() => { scene.current?.set(dm, r.V, slope(r)); }, [dm, r]);
  useEffect(() => { scene.current?.slow(slow ? 0.25 : 1); }, [slow]);

  const L = (k: keyof Minnow) => (v: number) => setM((o) => ({ ...o, [k]: v }));
  const E = (k: keyof Env) => (v: number) => setEnv((o) => ({ ...o, [k]: v }));
  const preset = PRESETS.find((p) => JSON.stringify(p.m) === JSON.stringify(m))?.id;
  const still = r.V < 0.05;

  return (
    <article className={`wide ${css.lab}`}>
      <header className={css.head}>
        <h1>ルアーの泳ぎシミュレーター</h1>
        <p>ミノーの形と、糸・風・潮を動かすと、泳ぐ層と泳ぎ方の推定が変わります。</p>
      </header>

      <div className={css.stage}>
        <div className={css.view}>
          <canvas ref={canvas} aria-label="泳ぐミノーの3D表示。ドラッグで向きを変えられます" />
          {no3d && <p className={css.no3d}>この端末では3Dを表示できません。数字と図はそのまま使えます。</p>}
          <p className={css.big}><span>泳ぐ層</span><strong>{still ? "泳がない" : span(r.lo, r.hi)}</strong></p>
          <button type="button" className={css.slow} aria-pressed={slow} onClick={() => setSlow(!slow)}>{slow ? "4分の1の速さ" : "実際の速さ"}</button>
        </div>
      </div>

      <div className={css.out}>
        <dl className={css.facts}>
          <div><dt>泳ぎ方</dt><dd>{still ? "潮に負けて糸が張らない" : swimName(r)}</dd><dd>{r.swim.tumble ? "ウエイトを低く、またはリップを小さく" : r.swim.hz ? `1秒に約${r.swim.hz.toFixed(1)}往復・尾の振り±${Math.round(r.swim.yaw)}度・傾き±${Math.round(r.swim.roll)}度` : "リップが水をつかめていません"}</dd></div>
          <div><dt>いちばん深い所</dt><dd>{still ? "—" : `約${m1(r.max)}`}</dd><dd>{r.bottom ? "底に当たります" : `${Math.round(env.cast)}m 投げて巻いたとき`}</dd></div>
          <div><dt>巻くのを止めると</dt><dd>{driftText(r.drift)}</dd><dd>糸をゆるめたとき</dd></div>
          <div><dt>体の角度</dt><dd>{Math.abs(r.swim.pitch) < 1.5 ? "ほぼ水平" : `${Math.round(Math.abs(r.swim.pitch))}度 ${r.swim.pitch > 0 ? "頭下がり" : "尾下がり"}`}</dd><dd>竿に伝わる重さ 約{Math.round((r.tension / 9.81) * 1000)}g</dd></div>
        </dl>
        <Side r={r} env={de} keep={keep} />
        <div className={css.acts}>
          <button type="button" onClick={() => setKeep(keep ? null : r)}>{keep ? "残した線を消す" : "この線を残して比べる"}</button>
          <button type="button" onClick={() => { setM(PRESETS[0].m); setEnv(ENV0); setKeep(null); }}>最初にもどす</button>
        </div>
      </div>

      <div className={css.ctl}>
        <div className={css.presets} role="group" aria-label="ミノーの型">
          {PRESETS.map((p) => <button key={p.id} type="button" aria-pressed={preset === p.id} onClick={() => setM(p.m)}><b>{p.name}</b><span>{p.note}</span></button>)}
        </div>
        <div className={css.tabs} role="group" aria-label="動かす項目">
          {TABS.map(([k, n]) => <button key={k} type="button" aria-pressed={tab === k} onClick={() => setTab(k)}>{n}</button>)}
        </div>
        {tab === "lure" && <>
          <Slider id="mass" label="重さ" unit="g" v={m.mass} min={4} max={45} step={0.5} lo="浮く" hi="沈む" on={L("mass")} />
          <Slider id="lipL" label="リップの長さ" unit="mm" v={m.lipL} min={5} max={35} step={1} lo="浅く泳ぐ" hi="深くもぐる" on={L("lipL")} />
          <Slider id="lipA" label="リップの角度" unit="度" v={m.lipA} min={10} max={90} step={1} lo="前へ寝る" hi="真下へ立つ" on={L("lipA")} />
          <Slider id="cg" label="ウエイトの前後" unit="%" v={m.cg} min={35} max={58} step={1} lo="頭寄り" hi="尾寄り" on={L("cg")} />
          <button type="button" className={css.more} aria-expanded={more} onClick={() => setMore(!more)}>{more ? "体の寸法を閉じる" : "体の寸法も変える"}</button>
          {more && <>
            <Slider id="len" label="全長" unit="mm" v={m.L} min={50} max={180} step={1} on={L("L")} />
            <Slider id="hei" label="体高" unit="mm" v={m.H} min={8} max={32} step={0.5} on={L("H")} />
            <Slider id="wid" label="体幅" unit="mm" v={m.B} min={6} max={28} step={0.5} on={L("B")} />
            <Slider id="lipW" label="リップの幅" unit="mm" v={m.lipW} min={5} max={30} step={1} on={L("lipW")} />
            <Slider id="low" label="ウエイトの低さ" unit="mm" v={m.low} min={0.5} max={6} step={0.5} lo="高い" hi="低い" on={L("low")} />
          </>}
        </>}
        {tab === "line" && <>
          <Slider id="pe" label="PE" unit="号" v={env.pe} min={0.4} max={4} step={0.1} lo="細い" hi="太い" on={E("pe")} />
          <Slider id="ld" label="リーダー" unit="号" v={env.leader} min={1} max={16} step={0.5} lo="細い" hi="太い" on={E("leader")} />
          <Slider id="ldl" label="リーダーの長さ" unit="m" v={env.leaderLen} min={0} max={5} step={0.5} on={E("leaderLen")} />
          <Pick label="リーダーの素材" v={env.leaderMat} opts={[["fluoro", "フロロ"], ["nylon", "ナイロン"]]} on={(v) => setEnv((o) => ({ ...o, leaderMat: v }))} />
        </>}
        {tab === "sea" && <>
          <Slider id="wind" label="風" unit="m/s" v={env.wind} min={0} max={15} step={0.5} on={E("wind")} />
          <Pick label="風の向き" v={env.windDir} opts={[[0, "向かい風"], [90, "横風"], [180, "追い風"]]} on={E("windDir")} />
          <Slider id="cur" label="潮の速さ" unit="m/s" v={env.current} min={0} max={1.5} step={0.05} lo="止まる" hi="約3ノット" on={E("current")} />
          <Pick label="潮の向き" v={env.currentDir} opts={[[0, "手前へ"], [90, "横へ"], [180, "沖へ"]]} on={E("currentDir")} />
          <Slider id="dep" label="水深" unit="m" v={env.depth} min={0.5} max={20} step={0.5} on={E("depth")} />
        </>}
        {tab === "reel" && <>
          <Slider id="spd" label="巻く速さ" unit="m/s" v={env.speed} min={0.2} max={2.5} step={0.05} lo="デッドスロー" hi="早巻き" on={E("speed")} />
          <Slider id="cast" label="投げた距離" unit="m" v={env.cast} min={10} max={100} step={1} on={E("cast")} />
          <Slider id="tip" label="竿先の高さ" unit="m" v={env.tip} min={0} max={8} step={0.1} lo="水面" hi="高い足場" on={E("tip")} />
        </>}
      </div>

      <details className={css.note}>
        <summary>どこまでが計算で、どこが推定か</summary>
        <p><b>計算で出しているもの：</b>体積と浮力（形から）、重さとのつり合い、糸が水と風から受ける力、糸の形とルアーの深さ。</p>
        <p><b>実験に合わせたもの：</b>1秒あたりの往復の数、尾の振りと傾き。112mm のミノー1つを使った<a href="https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/1900-14.pdf">回流水槽の実験</a>の図に合わせました。形が大きくちがうミノーでは推定になります。</p>
        <p><b>推定の係数を使っているもの：</b>リップが水から受ける力の強さ、フックの抵抗、図の±25%の帯。実物のルアーで測った値ではありません。</p>
        <p><b>入っていないもの：</b>波、竿のしなり、トゥイッチなどの竿の操作、深さで変わる潮、早巻きで泳ぎが破綻する限界。横向きの潮は、ルアーに当たる水の速さとしてだけ計算しています。</p>
      </details>
    </article>
  );
}
