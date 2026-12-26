"use client";

// 下巻き量の計算：リール → 巻きたい糸 → 下巻きの糸 の3つを選ぶと、その場で答えが変わる
import { useState } from "react";
import { MAKERS, calcBacking, handleTurns, roundM, type Capacity, type LineKind } from "@/lib/reelCalc";
import s from "./reel.module.css";

const KIND: Record<LineKind, string> = { pe: "PE", nylon: "ナイロン", fluoro: "フロロ" };
const MAIN_GO: Record<LineKind, number[]> = {
  pe: [0.4, 0.6, 0.8, 1, 1.2, 1.5, 2, 3],
  nylon: [1, 1.5, 2, 2.5, 3, 4, 5, 6],
  fluoro: [1, 1.5, 2, 2.5, 3, 4, 5, 6],
};
const BACK_GO: Record<"pe" | "nylon", number[]> = { nylon: [1, 1.5, 2, 3, 4, 5], pe: [0.6, 0.8, 1, 1.5, 2, 3] };
const LENGTHS = [100, 150, 200, 300];
const DEFAULT_GO: Record<LineKind, number> = { pe: 1, nylon: 3, fluoro: 3 };

const num = (v: string) => {
  const n = Number(v.normalize("NFKC"));
  return Number.isFinite(n) ? n : 0;
};

function Pick<T extends string | number>({ label, options, value, onPick, show }: { label: string; options: T[]; value: T | null; onPick: (v: T) => void; show?: (v: T) => string }) {
  return (
    <div className={s.pick} role="group" aria-label={label}>
      {options.map((o) => (
        <button key={o} type="button" aria-pressed={o === value} onClick={() => onPick(o)}>
          {show ? show(o) : o}
        </button>
      ))}
    </div>
  );
}

function Num({ label, unit, value, onChange }: { label: string; unit: string; value: string; onChange: (v: string) => void }) {
  return (
    <label className={s.num}>
      <input inputMode="decimal" value={value} onChange={(e) => onChange(e.target.value)} aria-label={label} />
      {unit}
    </label>
  );
}

/** スプールの断面。糸のかさ（面積）の割合を、巻いた厚みにして見せる */
function Spool({ ratio, over }: { ratio: number; over: boolean }) {
  const inner = 34;
  const outer = 84;
  const r = Math.sqrt(inner ** 2 + (1 - Math.min(ratio, 1)) * (outer ** 2 - inner ** 2));
  return (
    <svg viewBox="0 0 200 200" className={s.spool} aria-hidden="true">
      <circle cx="100" cy="100" r="95" className={s.rim} />
      <circle cx="100" cy="100" r={outer} className={over ? s.over : s.main} />
      {!over && ratio > 0 && <circle cx="100" cy="100" r={r} className={s.back} />}
      <circle cx="100" cy="100" r={inner} className={s.core} />
      <circle cx="100" cy="100" r="9" className={s.hole} />
    </svg>
  );
}

const OWN = "自分で入力";

export default function ReelCalc() {
  const [maker, setMaker] = useState(MAKERS[0].name);
  const [size, setSize] = useState("C3000");
  const [own, setOwn] = useState({ peGo: "", peM: "", nyGo: "", nyM: "" });
  const [kind, setKind] = useState<LineKind>("pe");
  const [go, setGo] = useState(1);
  const [len, setLen] = useState("200");
  const [bKind, setBKind] = useState<"pe" | "nylon">("nylon");
  const [bGo, setBGo] = useState(3);
  const [cm, setCm] = useState("80");

  const m = MAKERS.find((x) => x.name === maker);
  const preset = m?.presets.find((x) => x.name === size) ?? m?.presets[0];
  const cap: Capacity = preset
    ? preset.cap
    : { pe: { go: num(own.peGo), m: num(own.peM) }, nylon: { go: num(own.nyGo), m: num(own.nyM) } };

  const res = calcBacking(cap, { kind, go, m: num(len) }, { kind: bKind, go: bGo });
  const backing = res.status === "ok" ? roundM(res.backing) : 0;
  const turns = handleTurns(backing, num(cm));

  const pickMaker = (name: string) => {
    // 自分で入力に切りかえたら、いま選んでいる番手の数字から直せるようにする
    if (name === OWN && preset) {
      const { pe, nylon } = preset.cap;
      setOwn({ peGo: String(pe.go), peM: String(pe.m), nyGo: String(nylon.go), nyM: String(nylon.m) });
    }
    const next = MAKERS.find((x) => x.name === name);
    if (next && name !== maker) setSize(next.presets[2].name);
    setMaker(name);
  };

  return (
    <div className={s.calc}>
      <div className={s.form}>
        <section>
          <h3>1. リール</h3>
          <Pick label="メーカー" options={[...MAKERS.map((x) => x.name), OWN]} value={maker} onPick={pickMaker} />
          {m && preset ? (
            <>
              <Pick label="番手" options={m.presets.map((x) => x.name)} value={preset.name} onPick={setSize} />
              <p className="small">
                糸巻き量：PE {preset.cap.pe.go}号 {preset.cap.pe.m}m／ナイロン {preset.cap.nylon.go}号 {preset.cap.nylon.m}m。箱の数字と違うときは{" "}
                <button type="button" className="linklike" onClick={() => pickMaker(OWN)}>
                  数字を直す
                </button>
              </p>
            </>
          ) : (
            <>
              <div className={s.own}>
                <span>PE</span>
                <Num label="PEの号数" unit="号" value={own.peGo} onChange={(v) => setOwn({ ...own, peGo: v })} />
                <Num label="PEの長さ" unit="m" value={own.peM} onChange={(v) => setOwn({ ...own, peM: v })} />
              </div>
              <div className={s.own}>
                <span>ナイロン</span>
                <Num label="ナイロンの号数" unit="号" value={own.nyGo} onChange={(v) => setOwn({ ...own, nyGo: v })} />
                <Num label="ナイロンの長さ" unit="m" value={own.nyM} onChange={(v) => setOwn({ ...own, nyM: v })} />
              </div>
              <p className="small">箱や説明書の糸巻き量を入れます。片方だけでも計算でき、両方あるとより正確です。ない方は空にしてください。</p>
            </>
          )}
        </section>

        <section>
          <h3>2. 巻きたい糸</h3>
          <Pick
            label="巻きたい糸の種類"
            options={["pe", "nylon", "fluoro"] as LineKind[]}
            value={kind}
            show={(k) => KIND[k]}
            onPick={(k) => {
              setKind(k);
              if (!MAIN_GO[k].includes(go)) setGo(DEFAULT_GO[k]);
            }}
          />
          <Pick label="巻きたい糸の号数" options={MAIN_GO[kind]} value={go} show={(v) => `${v}号`} onPick={setGo} />
          <div className={s.row}>
            <Pick label="巻きたい糸の長さ" options={LENGTHS} value={num(len)} show={(v) => `${v}m`} onPick={(v) => setLen(String(v))} />
            <Num label="巻きたい糸の長さ" unit="m" value={len} onChange={setLen} />
          </div>
        </section>

        <section>
          <h3>3. 下巻きに使う糸</h3>
          <Pick
            label="下巻きの糸の種類"
            options={["nylon", "pe"] as ("pe" | "nylon")[]}
            value={bKind}
            show={(k) => KIND[k]}
            onPick={(k) => {
              setBKind(k);
              if (!BACK_GO[k].includes(bGo)) setBGo(k === "pe" ? 1 : 3);
            }}
          />
          <Pick label="下巻きの糸の号数" options={BACK_GO[bKind]} value={bGo} show={(v) => `${v}号`} onPick={setBGo} />
        </section>
      </div>

      <div className={s.result}>
        <Spool ratio={res.status === "ok" || res.status === "none" ? res.ratio : 1} over={res.status === "over"} />
        <div className={s.answer} aria-live="polite">
          {res.status === "ok" && (
            <>
              <p className={s.label}>
                <i className={s.dot} aria-hidden="true" />
                下巻き（{KIND[bKind]}
                {bGo}号）
              </p>
              <p className={s.big}>
                約<b>{backing}</b>m
              </p>
            </>
          )}
          {res.status === "none" && (
            <>
              <p className={s.mid}>下巻きはいりません</p>
              <p className="small">この糸だけで、ほぼいっぱいになります。</p>
            </>
          )}
          {res.status === "over" && (
            <>
              <p className={`${s.mid} ${s.warn}`}>入りきりません</p>
              <p className="small">
                {KIND[kind]}
                {go}号は、約{res.maxMain}mまでです。
              </p>
            </>
          )}
          {res.status === "input" && <p className={s.mid}>数字を入れてください</p>}
        </div>
        {turns && (
          <div className={s.turns}>
            <span>
              ハンドル 約<b>{turns[0]}〜{turns[1]}</b>回
            </span>
            <span className={s.per}>
              1回転 <Num label="ハンドル1回転で巻ける長さ" unit="cm" value={cm} onChange={setCm} />
            </span>
          </div>
        )}
      </div>
      <p className={`small ${s.note}`}>計算は目安です。スプールのふちから1〜2mm下で止めてください。ハンドルの回数は、奥ほど1回転で巻ける長さが短いので幅があります。</p>
    </div>
  );
}
