"use client";

// ダッシュボードの1日分のタイドグラフ。下に同じ時間軸で3時間ごとの天気・風・波を並べる。
import { useEffect, useId, useMemo, useRef, useState } from "react";
import { Arrow, WeatherIcon } from "@/app/components/ShioBoard";
import type { PointDay } from "@/lib/point";
import { dirDeg } from "@/lib/shio";
import { extremesAround, fmtHm, predictedAt, type TideDay } from "@/lib/tideCalc";

const L = 34;
const R = 10;
const TOP = 34;
const PLOT = 132;
const AXIS = 20;
const ROW = { wx: 30, wind: 36, wave: 22 };

export const toTideMap = (days: PointDay[]) => new Map<string, TideDay>(days.map((d) => [d.date, { date: d.date, hourly: d.tide.slice(0, 24), high: d.high, low: d.low }]));

export default function PointChart({ days, day, nowH }: { days: PointDay[]; day: PointDay; nowH: number | null }) {
  const box = useRef<HTMLDivElement>(null);
  const grad = useId();
  const [W, setW] = useState(0);
  const [hover, setHover] = useState<number | null>(null);
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const ro = new ResizeObserver(([e]) => setW(Math.round(e.contentRect.width)));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  useEffect(() => setHover(null), [day]);
  const map = useMemo(() => toTideMap(days), [days]);
  const pts = useMemo(() => {
    const ex = extremesAround(map, day.date);
    const out: { h: number; cm: number }[] = [];
    for (let h = 0; h <= 24.001; h += 0.25) {
      const cm = predictedAt(map, day.date, h, ex);
      if (cm != null) out.push({ h, cm });
    }
    return out;
  }, [map, day]);

  const hasWx = day.slots.some((s) => s.weather);
  const hasWind = day.slots.some((s) => s.windMax != null);
  const hasWave = day.slots.some((s) => s.swh != null);
  const yWx = TOP + PLOT + AXIS;
  const yWind = yWx + (hasWx ? ROW.wx : 0);
  const yWave = yWind + (hasWind ? ROW.wind : 0);
  const H = yWave + (hasWave ? ROW.wave : 0) + 4;
  if (pts.length < 10) return <p className="small">この日の潮位表はまだありません。</p>;

  const lo = Math.min(...pts.map((p) => p.cm));
  const hi = Math.max(...pts.map((p) => p.cm));
  const pad = (hi - lo) * 0.16 + 4;
  const padTop = pad * 1.7; // 満潮の文字の分
  const x = (h: number) => L + (h / 24) * (W - L - R);
  const y = (cm: number) => TOP + (1 - (cm - (lo - pad)) / (hi - lo + pad + padTop)) * PLOT;
  const line = pts.map((p, i) => `${i ? "L" : "M"}${x(p.h).toFixed(1)},${y(p.cm).toFixed(1)}`).join("");
  const base = TOP + PLOT;
  const marks = [...day.high.map((e) => ({ ...e, hi: true })), ...day.low.map((e) => ({ ...e, hi: false }))].map((e) => {
    const [a, b] = e.time.split(":").map(Number);
    return { ...e, h: a + b / 60 };
  });
  const at = hover ?? nowH;
  const cm = at == null ? null : predictedAt(map, day.date, at);
  const slot = at == null ? null : day.slots[Math.min(7, Math.floor(at / 3))];
  const pick = (e: React.PointerEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    setHover(Math.min(24, Math.max(0, ((e.clientX - r.left - L) / (W - L - R)) * 24)));
  };
  const onKey = (e: React.KeyboardEvent) => {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    e.preventDefault();
    setHover(Math.min(24, Math.max(0, (at ?? 12) + (e.key === "ArrowLeft" ? -0.5 : 0.5))));
  };
  return (
    <div ref={box} className="pc" style={{ minHeight: H + 24 }}>
      <p className="pc-read">
        {at != null && cm != null ? (
          <>
            <b>{hover == null ? `いま ${fmtHm(at)}` : fmtHm(at)}</b>
            <span>潮位 {Math.round(cm)}cm</span>
            {slot?.windMax != null && <span>{slot.windDir ?? "風"} {slot.windMax}m</span>}
            {slot?.swh != null && <span>波 {slot.swh.toFixed(1)}m</span>}
          </>
        ) : (
          <span>グラフをなぞると、その時刻の潮位と風・波が出ます</span>
        )}
      </p>
      {W > 0 && (
        <svg
          width={W}
          height={H}
          tabIndex={0}
          role="img"
          aria-label={`潮位のグラフ。満潮 ${day.high.map((e) => `${e.time} ${e.cm}cm`).join("、") || "なし"}。干潮 ${day.low.map((e) => `${e.time} ${e.cm}cm`).join("、") || "なし"}。左右の矢印キーで時刻を動かせます`}
          onPointerMove={pick}
          onPointerDown={pick}
          onPointerLeave={() => setHover(null)}
          onKeyDown={onKey}
          onBlur={() => setHover(null)}
        >
          <defs>
            <linearGradient id={grad} x1="0" x2="0" y1="0" y2="1">
              <stop offset="0" stopColor="var(--sea-2)" stopOpacity=".32" />
              <stop offset="1" stopColor="var(--sea-2)" stopOpacity=".04" />
            </linearGradient>
          </defs>
          {day.sun && (
            <>
              <rect x={x(0)} y={TOP} width={x(day.sun.rise) - x(0)} height={PLOT} className="pc-night" />
              <rect x={x(day.sun.set)} y={TOP} width={x(24) - x(day.sun.set)} height={PLOT} className="pc-night" />
            </>
          )}
          {day.windows.map((w) => (
            <g key={w.from}>
              <rect x={x(w.from)} y={TOP} width={x(w.to) - x(w.from)} height={PLOT} className="pc-win" />
              <rect x={x(w.from)} y={TOP - 4} width={x(w.to) - x(w.from)} height={4} rx={2} className="pc-winbar" />
              <text x={Math.min(Math.max(x((w.from + w.to) / 2), L + 20), W - R - 20)} y={TOP - 10} textAnchor="middle" className="pc-winlabel">
                ねらい目
              </text>
            </g>
          ))}
          {[0, 6, 12, 18, 24].map((h) => (
            <g key={h}>
              <line x1={x(h)} x2={x(h)} y1={TOP} y2={base} className="pc-grid" />
              <text x={x(h)} y={base + 14} textAnchor={h === 24 ? "end" : "middle"} className="pc-axis">
                {h}時
              </text>
            </g>
          ))}
          <path d={`${line}L${x(24)},${base}L${x(0)},${base}Z`} fill={`url(#${grad})`} />
          <path d={line} className="pc-line" />
          {marks.map((m) => (
            <g key={`${m.hi}${m.time}`}>
              <circle cx={x(m.h)} cy={y(m.cm)} r={4} className="pc-dot" />
              <text x={Math.min(Math.max(x(m.h), L + 24), W - R - 24)} y={m.hi ? y(m.cm) - 9 : y(m.cm) + 17} textAnchor="middle" className="pc-mark">
                {m.hi ? "満" : "干"} {m.time}
              </text>
            </g>
          ))}
          {hasWx && (
            <text x={0} y={yWx + 19} className="pc-row">
              天気
            </text>
          )}
          {hasWind && (
            <text x={0} y={yWind + 21} className="pc-row">
              風m/s
            </text>
          )}
          {hasWave && (
            <text x={0} y={yWave + 15} className="pc-row">
              波m
            </text>
          )}
          {day.slots.map((s) => {
            const cx = x(s.hour + 1.5);
            const deg = dirDeg(s.windDir);
            return (
              <g key={s.hour}>
                {hasWx && <WeatherIcon w={s.weather} x={cx - 10} y={yWx + 4} s={20} />}
                {s.windMax != null && (
                  <>
                    {deg != null && <Arrow deg={deg} x={cx} y={yWind + 9} color={s.windMax >= 10 ? "var(--float)" : "var(--sea-2)"} s={0.95} />}
                    <text x={cx} y={yWind + 30} textAnchor="middle" className={s.windMax >= 10 ? "pc-val warn" : "pc-val"}>
                      {s.windMax}
                    </text>
                  </>
                )}
                {s.swh != null && (
                  <text x={cx} y={yWave + 15} textAnchor="middle" className={s.swh >= 1.5 ? "pc-val warn" : "pc-val"}>
                    {s.swh.toFixed(1)}
                  </text>
                )}
              </g>
            );
          })}
          {nowH != null && <line x1={x(nowH)} x2={x(nowH)} y1={TOP} y2={base} className="pc-now" />}
          {hover != null && <line x1={x(hover)} x2={x(hover)} y1={TOP} y2={base} className="pc-hover" />}
          {at != null && cm != null && <circle cx={x(at)} cy={y(cm)} r={5} className={hover == null ? "pc-nowdot" : "pc-hoverdot"} />}
        </svg>
      )}
    </div>
  );
}
