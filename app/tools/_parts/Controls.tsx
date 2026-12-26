"use client";

// 計算ツールで共通の、選ぶボタンと数字の入力
import s from "./controls.module.css";

/** 全角の数字も読む。読めなければ 0 */
export const num = (v: string) => {
  const n = Number(v.normalize("NFKC"));
  return Number.isFinite(n) ? n : 0;
};

export function Pick<T extends string | number>({ label, options, value, onPick, show }: { label: string; options: T[]; value: T | null; onPick: (v: T) => void; show?: (v: T) => string }) {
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

export function Num({ label, unit, value, onChange }: { label: string; unit: string; value: string; onChange: (v: string) => void }) {
  return (
    <label className={s.num}>
      <input inputMode="decimal" value={value} onChange={(e) => onChange(e.target.value)} aria-label={label} />
      {unit}
    </label>
  );
}
