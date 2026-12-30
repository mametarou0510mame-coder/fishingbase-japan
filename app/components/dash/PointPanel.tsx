"use client";

import Link from "next/link";
import { useState } from "react";
import FavoriteButton from "@/app/components/FavoriteButton";
import PointChart, { toTideMap } from "@/app/components/dash/PointChart";
import type { Point } from "@/lib/point";
import { gradeOfScore } from "@/lib/shio";
import { fmtDur, jstToday, rateAt, stageAt } from "@/lib/tideCalc";

const WEEK = "日月火水木金土";
export const dayName = (date: string, today: string) => {
  const n = Math.round((Date.parse(date) - Date.parse(today)) / 86400e3);
  const wd = new Date(`${date}T00:00:00Z`).getUTCDay();
  return { label: n === 0 ? "今日" : n === 1 ? "明日" : `${WEEK[wd]}曜`, md: `${Number(date.slice(5, 7))}/${Number(date.slice(8, 10))}`, wd };
};

const Hours = ({ list }: { list: { from: number; to: number }[] }) =>
  list.map((w) => (
    <span key={w.from}>
      {w.from}
      <i>–</i>
      {w.to}
      <small>時</small>
    </span>
  ));

// 選んだ地点の、潮・ねらい目・風・波
export default function PointPanel({ point, nowH }: { point: Point; nowH: number }) {
  const today = jstToday();
  const days = point.days.filter((d) => d.date >= today).slice(0, 7);
  const [picked, setPicked] = useState(today);
  const day = days.find((d) => d.date === picked) ?? days[0];
  if (!day) return <p className="small">潮位表のデータを更新中です。少し時間をおいて開き直してください。</p>;
  const isToday = day.date === today;
  const map = toTideMap(point.days);
  const stage = isToday ? stageAt(map, today, nowH) : null;
  const rate = isToday ? rateAt(map, today, nowH) : null;
  const slot = isToday ? day.slots[Math.min(7, Math.floor(nowH / 3))] : null;
  const top = (v: (number | null)[]) => {
    const a = v.filter((n): n is number => n != null);
    return a.length ? Math.max(...a) : null;
  };
  const wind = slot ? slot.windMax : top(day.slots.map((s) => s.windMax));
  const wave = slot ? slot.swh : top(day.slots.map((s) => s.swh));
  const left = isToday ? day.windows.filter((w) => w.to > nowH) : day.windows;
  // 今日は、残っているねらい目の点数で印を付ける
  const aim = day.grade.tone !== "stop" && isToday && left.length ? gradeOfScore(Math.max(...left.map((w) => w.score))) : day.grade;
  // 今日の分が終わったら、次に狙える日の最初の時間を見せる
  const next = days.find((d) => d.date > day.date && d.grade.tone !== "stop" && d.windows.length);
  return (
    <>
      <header className="pp-head">
        <div>
          <h2>{point.name}</h2>
          <p>{point.sub}</p>
        </div>
        <FavoriteButton slug={point.id} name={point.name} />
      </header>

      <div className="pp-aim">
        {day.grade.tone === "stop" || day.score == null ? (
          <>
            <p>{dayName(day.date, today).label}の{point.kind === "spot" ? "釣り場" : "海"}</p>
            <strong className="word">{day.grade.label}</strong>
          </>
        ) : left.length ? (
          <>
            <p>
              ねらい目 <span className={`tone ${aim.tone}`}>{aim.mark}</span> <small>{[...new Set(left.flatMap((w) => w.reasons))].join("・")}</small>
            </p>
            <strong>
              <Hours list={left} />
            </strong>
          </>
        ) : (
          <>
            <p>{isToday && day.windows.length ? "今日のねらい目は過ぎました" : "目立つねらい目はありません"}</p>
            {next ? (
              <strong>
                <small className="when">次は{dayName(next.date, today).label}</small>
                <Hours list={next.windows.slice(0, 1)} />
              </strong>
            ) : null}
          </>
        )}
      </div>
      {day.safety.level > 0 && <p className="pp-warn">⚠ {day.safety.reasons.slice(0, 2).join("、")}</p>}

      <div className="pp-days" role="group" aria-label="日付">
        {days.map((d) => {
          const n = dayName(d.date, today);
          return (
            <button key={d.date} type="button" aria-pressed={d === day} className={d === day ? "on" : ""} onClick={() => setPicked(d.date)}>
              <b className={n.wd === 0 ? "sun" : n.wd === 6 ? "sat" : ""}>{n.label}</b>
              <small>{n.md}</small>
              <span className={`tone ${d.grade.tone}`} title={`${d.grade.label}・釣りやすさ ${d.score ?? "なし"}`}>
                {d.grade.mark}
              </span>
            </button>
          );
        })}
      </div>

      <PointChart days={point.days} day={day} nowH={isToday ? nowH : null} />

      <div className="pp-two">
        <section>
          <h3>この日の釣りやすさ</h3>
          <p className="pp-num">
            {day.score ?? "－"}
            {day.score != null && <small>/100</small>}
          </p>
          <p className="sub">潮・まずめ・天気・風・波から</p>
        </section>
        <section>
          <h3>過去の実績</h3>
          {day.past.length ? (
            <ul>
              {day.past.map((x) => (
                <li key={x.name}>
                  {x.name}
                  <b>{x.index}</b>
                </li>
              ))}
            </ul>
          ) : (
            <p className="pp-none">記録はありません</p>
          )}
          <p className="sub">同じ時期・潮の大きさの釣果から</p>
        </section>
      </div>

      <dl className="pp-stats">
        <div>
          <dt>{isToday ? "いまの潮" : "潮"}</dt>
          <dd>{stage ? stage.label.replace("（潮止まり）", "") : day.tideName}</dd>
          <dd className="sub">{stage ? (stage.label.includes("潮止まり") ? `潮止まり・${day.tideName}` : `${day.tideName}${rate != null ? `・${Math.abs(Math.round(rate))}cm/時` : ""}`) : `満潮 ${day.high.map((e) => e.time).join("・") || "なし"}`}</dd>
        </div>
        <div>
          <dt>{stage ? `次の${stage.next.kind === "high" ? "満潮" : "干潮"}` : "干潮"}</dt>
          <dd>{stage ? stage.next.time : day.low[0]?.time ?? "－"}</dd>
          <dd className="sub">{stage ? `あと${fmtDur(stage.next.at - nowH)}` : day.low.length > 1 ? `と ${day.low[1].time}` : "この日の1回"}</dd>
        </div>
        <div>
          <dt>{isToday ? "いまの風（予報）" : "風（最大）"}</dt>
          <dd className={wind != null && wind >= 10 ? "warn" : ""}>{wind != null ? <>{wind}<small>m/s</small></> : "－"}</dd>
          <dd className="sub">{slot?.windDir ?? (wind == null ? "予報はまだ" : wind >= 10 ? "強い" : wind >= 7 ? "やや強い" : "おだやか")}</dd>
        </div>
        <div>
          <dt>{isToday ? "いまの波（予報）" : "波（最大）"}</dt>
          <dd className={wave != null && wave >= 1.5 ? "warn" : ""}>{wave != null ? <>{wave.toFixed(1)}<small>m</small></> : "－"}</dd>
          <dd className="sub">{slot?.weather ?? (wave == null ? "予報はまだ" : "沖の予報")}</dd>
        </div>
      </dl>

      {point.recent.length > 0 && <p className="pp-recent">最近の釣果：{point.recent.join("、")}</p>}
      {point.kind === "tide" && <p className="pp-recent">港の潮で出した目安です。釣りができる場所かどうかは、現地の表示で確かめてください。</p>}
      <p className="pp-links">
        <Link href={point.href}>{point.kind === "spot" ? "潮・風・波をくわしく" : "実測潮位・過去の潮"}</Link>
        {point.spotHref && <Link href={point.spotHref}>釣果・料金・ルール</Link>}
      </p>
    </>
  );
}
