"use client";

// 1日分のタイドグラフ。ねらい目の時間は、その時間の水を濃い青で塗って示す。下に同じ時間軸で3時間ごとの天気・風・波を並べる。
import { useEffect, useMemo, useRef, useState } from "react";
import type { PointDay } from "@/lib/point";
import { dirDeg } from "@/lib/shio";
import { extremesAround, fmtHm, predictedAt, type TideDay } from "@/lib/tideCalc";

const H = 168;
const FLOOR = 22; // いちばん低い潮でも残す水の厚み
const HEAD = 56; // 上の余白（満潮と「いま」の文字の分）

// 天気は1文字で出す（絵だけに頼らない）
const WORDS: [RegExp, string][] = [[/雷/, "雷"], [/雪/, "雪"], [/雨/, "雨"], [/晴/, "晴"], [/くもり|曇/, "曇"]];
const wx = (w: string | null) => (w ? WORDS.find(([re]) => re.test(w))?.[1] ?? "－" : "－");

export const toTideMap = (days: PointDay[]) => new Map<string, TideDay>(days.map((d) => [d.date, { date: d.date, hourly: d.tide.slice(0, 24), high: d.high, low: d.low }]));

export default function PointChart({ days, day, nowH }: { days: PointDay[]; day: PointDay; nowH: number | null }) {
  const box = useRef<HTMLDivElement>(null);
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

  if (pts.length < 10) return <p className="small">この日の潮位表はまだありません。</p>;

  const lo = Math.min(...pts.map((p) => p.cm));
  const hi = Math.max(...pts.map((p) => p.cm));
  const x = (h: number) => (h / 24) * W;
  const y = (cm: number) => H - FLOOR - ((cm - lo) / (hi - lo || 1)) * (H - HEAD - FLOOR);
  const cmAt = (h: number) => predictedAt(map, day.date, Math.min(24, Math.max(0, h))) ?? lo;
  const water = (a: number, b: number) => {
    const n = Math.max(8, Math.round((b - a) * 6));
    const top = Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n).map((h) => `L${x(h).toFixed(1)},${y(cmAt(h)).toFixed(1)}`);
    return `M${x(a).toFixed(1)},${H}${top.join("")}L${x(b).toFixed(1)},${H}Z`;
  };
  // 文字の幅（およそ64px）の中で、水面がいちばん高い所の上に置く
  const above = (cx: number, half = 32) => Math.min(...[-1, -0.5, 0, 0.5, 1].map((k) => y(cmAt(((cx + k * half) / W) * 24))));
  const marks = [...day.high.map((e) => ({ ...e, hi: true })), ...day.low.map((e) => ({ ...e, hi: false }))].map((e) => {
    const [a, b] = e.time.split(":").map(Number);
    let cx = Math.min(Math.max(x(a + b / 60), 38), W - 38);
    // 「いま」の線と重なるときは、線の左右の空いている方へずらす
    if (nowH != null && Math.abs(cx - x(nowH)) < 38) cx = x(nowH) > 84 && cx <= x(nowH) ? x(nowH) - 38 : Math.min(x(nowH) + 40, W - 38);
    return { ...e, cx, ty: above(cx) - 9 };
  });
  const at = hover ?? nowH;
  const cm = at == null ? null : predictedAt(map, day.date, at);
  const slot = at == null ? null : day.slots[Math.min(7, Math.floor(at / 3))];
  const pick = (e: React.PointerEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    setHover(Math.min(24, Math.max(0, ((e.clientX - r.left) / W) * 24)));
  };
  const onKey = (e: React.KeyboardEvent) => {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    e.preventDefault();
    setHover(Math.min(24, Math.max(0, (at ?? 12) + (e.key === "ArrowLeft" ? -0.5 : 0.5))));
  };
  return (
    <div ref={box} className="pc" style={{ minHeight: H + 200 }}>
      <p className="pc-read">
        {at != null && cm != null ? (
          <>
            <b>{hover == null ? `いま ${fmtHm(at)}` : fmtHm(at)}</b>
            <span>潮位 {Math.round(cm)}cm</span>
            {slot?.windMax != null && <span>{slot.windDir ?? "風"} {slot.windMax}m</span>}
            {slot?.swh != null && <span>波 {slot.swh.toFixed(1)}m</span>}
          </>
        ) : (
          <span>グラフをなぞると、その時刻の潮位が出ます</span>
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
          <path d={water(0, 24)} className="pc-water" />
          {day.windows.map((w) => (
            <path key={w.from} d={water(w.from, w.to)} className="pc-win" />
          ))}
          {day.windows.map((w) => {
            const cx = x((w.from + w.to) / 2);
            const inside = x(w.to) - x(w.from) >= 48;
            const near = !inside && marks.some((m) => Math.abs(m.cx - cx) < 62);
            return (
              <text key={w.from} x={Math.min(Math.max(cx, 24), W - 24)} y={inside ? H - 8 : above(cx, 16) - (near ? 26 : 9)} textAnchor="middle" className={inside ? "pc-winlabel in" : "pc-winlabel"}>
                {w.from}–{w.to}
              </text>
            );
          })}
          {marks.map((m) => (
            <text key={`${m.hi}${m.time}`} x={m.cx} y={m.ty} textAnchor="middle" className="pc-mark">
              {m.hi ? "満" : "干"} {m.time}
            </text>
          ))}
          {nowH != null && (
            <>
              <line x1={x(nowH)} x2={x(nowH)} y1={18} y2={H} className="pc-now" />
              <text x={nowH > 21 ? x(nowH) - 6 : x(nowH) + 6} y={28} textAnchor={nowH > 21 ? "end" : "start"} className="pc-nowlabel">
                いま
              </text>
            </>
          )}
          {hover != null && <line x1={x(hover)} x2={x(hover)} y1={18} y2={H} className="pc-hover" />}
        </svg>
      )}
      {day.sun && (
        <p className="pc-sun">
          <span>日の出 {fmtHm(day.sun.rise)}</span>
          <span>日の入 {fmtHm(day.sun.set)}</span>
        </p>
      )}
      {/* 段の並びは、どの地点・どの日でも同じにする（予報がないところは「－」） */}
      <div className="pc-table" role="table" aria-label="3時間ごとの天気・風・波">
        <div role="row" className="pc-hours">
          {day.slots.map((s) => (
            <span key={s.hour} role="columnheader">{s.hour}時</span>
          ))}
        </div>
        <h4>天気</h4>
        <div role="row">
          {day.slots.map((s) => (
            <span key={s.hour} role="cell" title={s.weather ?? undefined}>{wx(s.weather)}</span>
          ))}
        </div>
        <h4>風 m/s</h4>
        <div role="row">
          {day.slots.map((s) => {
            const deg = dirDeg(s.windDir);
            return (
              <span key={s.hour} role="cell" title={s.windDir ?? undefined} className={(s.windMax ?? 0) >= 10 ? "warn" : ""}>
                {s.windMax != null && deg != null && (
                  <svg width={14} height={14} viewBox="0 0 16 16" style={{ transform: `rotate(${deg}deg)` }} aria-hidden>
                    <path d="M8 1v13M3.500 9.500 8 14.500l4.500-5" />
                  </svg>
                )}
                {s.windMax ?? "－"}
              </span>
            );
          })}
        </div>
        <h4>波 m</h4>
        <div role="row">
          {day.slots.map((s) => (
            <span key={s.hour} role="cell" className={(s.swh ?? 0) >= 1.5 ? "warn" : ""}>{s.swh?.toFixed(1) ?? "－"}</span>
          ))}
        </div>
      </div>
    </div>
  );
}
