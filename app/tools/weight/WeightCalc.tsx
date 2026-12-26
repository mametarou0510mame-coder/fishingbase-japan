"use client";

// ジグ・オモリの重さ：水深 → 潮 → 糸 → 種類 を選ぶと、底が取れる重さ・糸の傾き・着底の秒数が変わる
import { useState } from "react";
import { CURRENTS, LURES, MAX_ANGLE, lineShape, recommend, sinkSeconds, weightLabel, weights, type Lure } from "@/lib/sinkCalc";
import { Num, Pick, num } from "../_parts/Controls";
import s from "./weight.module.css";

const PE = [0.6, 0.8, 1, 1.5, 2, 3];
const MAX_DEPTH = 200;

/** 船の下の糸の形。縦と横は同じ縮尺なので、傾きは実際の見え方と同じ */
function Water({ points, depth }: { points: (readonly [number, number])[]; depth: number }) {
  const k = 84 / depth;
  const top = points[points.length - 1][0];
  const d = points.map(([x, z], i) => `${i ? "L" : "M"}${(100 - (top - x) * k).toFixed(1)} ${(104 - z * k).toFixed(1)}`).join("");
  const lx = 100 - top * k;
  return (
    <svg viewBox="0 0 120 112" className={s.water} aria-hidden="true">
      <rect x="0" y="20" width="120" height="92" className={s.sea} />
      <rect x="0" y="106" width="120" height="6" className={s.bed} />
      <path d="M84 13 H118 L112 22 H90 Z" className={s.boat} />
      <path d={d} className={s.line} />
      <ellipse cx={lx} cy="102" rx="2.8" ry="4.5" className={s.lure} />
    </svg>
  );
}

export default function WeightCalc() {
  const [depth, setDepth] = useState("60");
  const [cur, setCur] = useState(CURRENTS[1].name);
  const [pe, setPe] = useState(1);
  const [lure, setLure] = useState<Lure>("lead");
  const [step, setStep] = useState(0); // おすすめから何段ずらして見るか

  const z = num(depth);
  const ok = z >= 3 && z <= MAX_DEPTH;
  const w = { depth: z, pe, current: CURRENTS.find((c) => c.name === cur)!.ms };
  const list = weights(lure);
  const best = ok ? recommend(lure, w) : null;
  const at = best === null ? -1 : list.indexOf(best);
  const near = [-1, 0, 1].filter((i) => at >= 0 && list[at + i] !== undefined);
  const shown = near.includes(step) ? step : 0;
  const g = at >= 0 ? list[at + shown] : list[list.length - 1];
  const shape = ok ? lineShape(lure, g, w) : null;
  const sec = ok ? sinkSeconds(lure, g, w) : 0;
  const five = (n: number) => Math.max(1, n < 20 ? Math.round(n) : Math.round(n / 5) * 5);

  // 条件を変えたら、おすすめの重さに戻す
  const set = <T,>(f: (v: T) => void) => (v: T) => {
    f(v);
    setStep(0);
  };

  return (
    <div className={s.calc}>
      <div className={s.form}>
        <section>
          <h3>水深</h3>
          <div className={s.depth}>
            <input type="range" min={5} max={MAX_DEPTH} step={5} value={Math.min(MAX_DEPTH, Math.max(5, z || 5))} onChange={(e) => set(setDepth)(e.target.value)} aria-label="水深のつまみ" />
            <Num label="水深" unit="m" value={depth} onChange={set(setDepth)} />
          </div>
        </section>
        <section>
          <h3>潮の効き方</h3>
          <Pick label="潮の効き方" options={CURRENTS.map((c) => c.name)} value={cur} onPick={set(setCur)} />
          <p className="small">船を流す釣りでは、船も潮に乗るので「ふつう」から始めます。風で船が速く流れる日は、1つ速い方を選びます。</p>
        </section>
        <section>
          <h3>PEの太さ</h3>
          <Pick label="PEの太さ" options={PE} value={pe} show={(v) => `${v}号`} onPick={set(setPe)} />
        </section>
        <section>
          <h3>使うもの</h3>
          <Pick label="使うもの" options={Object.keys(LURES) as Lure[]} value={lure} show={(k) => LURES[k].name} onPick={set(setLure)} />
        </section>
      </div>

      <div className={s.result}>
        {shape ? <Water points={shape.points} depth={z} /> : <span />}
        <div aria-live="polite" className={s.answer}>
          {!ok && <p className={s.mid}>水深を3〜{MAX_DEPTH}mで入れてください</p>}
          {ok && best === null && (
            <>
              <p className={`${s.mid} ${s.warn}`}>{weightLabel(lure, g)}でも足りません</p>
              <p className="small">PEを細くするか、潮がゆるむのを待ちます。</p>
            </>
          )}
          {ok && best !== null && shape && (
            <>
              <p className={s.label}>{shown === 0 ? "おすすめ" : shown < 0 ? "1つ軽くすると" : "1つ重くすると"}</p>
              <p className={s.big}>
                <b>{weightLabel(lure, g)}</b>
                {lure === "sinker" && <small>（約{Math.round(g)}g）</small>}
              </p>
              <p className={s.facts}>
                着底まで <b>{five(sec * 0.8)}〜{five(sec * 1.25)}</b>秒
                <br />
                糸の傾き <b className={shape.angle > MAX_ANGLE ? s.warn : undefined}>約{Math.round(shape.angle)}度</b>
              </p>
            </>
          )}
        </div>
        {near.length > 1 && (
          <div className={s.steps}>
            <Pick label="重さをくらべる" options={near.map((i) => list[at + i])} value={g} show={(v) => weightLabel(lure, v)} onPick={(v) => setStep(list.indexOf(v) - at)} />
          </div>
        )}
      </div>
      <p className={`small ${s.note}`}>計算は目安です。実際の糸が45度より寝るときは1つ重く、まっすぐ立ちすぎるときは1つ軽くします。船では船長の指示する重さを優先してください。</p>
    </div>
  );
}
