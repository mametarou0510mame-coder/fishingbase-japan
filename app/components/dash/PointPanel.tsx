"use client";

import Link from "next/link";
import FavoriteButton from "@/app/components/FavoriteButton";
import { Hours } from "@/app/components/dash/BayMap";
import PointChart, { toTideMap } from "@/app/components/dash/PointChart";
import { bestWindow } from "@/app/components/dash/pick";
import { isHoliday } from "@/lib/holidays";
import type { Point } from "@/lib/point";
import { fmtDur, jstToday, rateAt, stageAt } from "@/lib/tideCalc";

const WEEK = "日月火水木金土";
export const dayName = (date: string, today: string) => {
  const n = Math.round((Date.parse(date) - Date.parse(today)) / 86400e3);
  const wd = new Date(`${date}T00:00:00Z`).getUTCDay();
  return { label: n === 0 ? "今日" : n === 1 ? "明日" : `${WEEK[wd]}曜`, short: n === 0 ? "今日" : WEEK[wd], md: `${Number(date.slice(5, 7))}/${Number(date.slice(8, 10))}`, wd, holiday: isHoliday(date) };
};

const top = (v: (number | null)[]) => {
  const a = v.filter((n): n is number => n != null);
  return a.length ? Math.max(...a) : null;
};

// 選んだ地点の、潮・ねらい目・風・波
export default function PointPanel({ point, nowH, date, onDate, children }: { point: Point; nowH: number; date: string; onDate: (d: string) => void; children?: React.ReactNode }) {
  const today = jstToday();
  const days = point.days.filter((d) => d.date >= today).slice(0, 7);
  const day = days.find((d) => d.date === date) ?? days[0];
  if (!day) return <p className="small">潮位表のデータを更新中です。少し時間をおいて開き直してください。</p>;
  const isToday = day.date === today;
  const map = toTideMap(point.days);
  const stage = isToday ? stageAt(map, today, nowH) : null;
  const rate = isToday ? rateAt(map, today, nowH) : null;
  const slot = isToday ? day.slots[Math.min(7, Math.floor(nowH / 3))] : null;
  const wind = slot ? slot.windMax : top(day.slots.map((s) => s.windMax));
  const wave = slot ? slot.swh : top(day.slots.map((s) => s.swh));
  const left = isToday ? day.windows.filter((w) => w.to > nowH) : day.windows;
  const main = left.length ? bestWindow(left) : null;
  const others = left.filter((w) => w !== main);
  const label = isToday ? null : `${dayName(day.date, today).label} ${dayName(day.date, today).md}`;
  // 今日の分が終わったら、次に狙える日の最初の時間を見せる
  const next = days.find((d) => d.date > day.date && d.grade.tone !== "stop" && d.windows.length);
  return (
    <>
      <header className="pp-head">
        <div>
          <h2>{point.name}</h2>
          <p>
            {point.sub}
            {children}
          </p>
        </div>
        <FavoriteButton slug={point.id} name={point.name} />
      </header>

      <div className="pp-aim">
        {day.grade.tone === "stop" || day.score == null ? (
          <strong className="word">{day.grade.label}</strong>
        ) : main ? (
          <strong>
            <Hours from={main.from} to={main.to} />
          </strong>
        ) : (
          <strong className="word">{isToday && day.windows.length ? "今日の分は終わりました" : "ねらい目なし"}</strong>
        )}
        <div>
          {label && <p>{label}</p>}
          {day.grade.tone !== "stop" && main && <p>{main.reasons.join("・")}</p>}
          {day.grade.tone !== "stop" && others.length > 0 && <p>ほかに {others.map((w) => `${w.from}–${w.to}時`).join("、")}</p>}
          {!main && day.grade.tone !== "stop" && next && (
            <p>
              次は{dayName(next.date, today).label} {next.windows[0].from}–{next.windows[0].to}時
            </p>
          )}
          {day.safety.level > 0 && <p className="pp-warn">{day.safety.reasons.slice(0, 2).join("、")}</p>}
        </div>
      </div>

      <PointChart days={point.days} day={day} nowH={isToday ? nowH : null} />

      <div className="pp-two">
        <section>
          <h3>この日の釣りやすさ</h3>
          <p className="pp-num">
            {day.score ?? "－"}
            {day.score != null && <small>点</small>}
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
          <dd>
            {stage ? stage.label.replace("（潮止まり）", "") : day.tideName}
            <small>{stage ? (stage.label.includes("潮止まり") ? `潮止まり・${day.tideName}` : `${day.tideName}${rate != null ? `・${Math.abs(Math.round(rate))}cm/時` : ""}`) : ""}</small>
          </dd>
        </div>
        <div>
          <dt>{stage ? `次の${stage.next.kind === "high" ? "満潮" : "干潮"}` : "満潮"}</dt>
          <dd>
            {stage ? stage.next.time : day.high.map((e) => e.time).join("・") || "なし"}
            <small>{stage ? `あと${fmtDur(stage.next.at - nowH)}` : ""}</small>
          </dd>
        </div>
        <div>
          <dt>{isToday ? "いまの風（予報）" : "風（最大）"}</dt>
          <dd className={wind != null && wind >= 10 ? "warn" : ""}>
            {wind != null ? `${wind}m/s` : "未発表"}
            <small>{slot?.windDir ?? (wind == null ? "" : wind >= 10 ? "強い" : wind >= 7 ? "やや強い" : "おだやか")}</small>
          </dd>
        </div>
        <div>
          <dt>{isToday ? "いまの波（予報）" : "波（最大）"}</dt>
          <dd className={wave != null && wave >= 1.5 ? "warn" : ""}>
            {wave != null ? `${wave.toFixed(1)}m` : "未発表"}
            <small>{slot?.weather ?? ""}</small>
          </dd>
        </div>
      </dl>

      {point.recent.length > 0 && <p className="pp-recent">最近の釣果：{point.recent.join("、")}</p>}
      {point.kind === "tide" && <p className="pp-recent">港の潮で出した目安です。釣りができる場所かどうかは、現地の表示で確かめてください。</p>}
      <p className="pp-links">
        <Link href={point.href}>{point.kind === "spot" ? "潮・風・波をくわしく" : "実測潮位・過去の潮"}</Link>
        {point.spotHref && <Link href={point.spotHref}>釣果・料金・ルール</Link>}
      </p>

      <h2 className="pp-wh">7日間のねらい目</h2>
      <ul className="pp-week">
        {days.map((d) => {
          const n = dayName(d.date, today);
          const w = d.windows.length ? bestWindow(d.windows) : null;
          const v = top(d.slots.map((s) => s.windMax));
          return (
            <li key={d.date}>
              <button type="button" aria-pressed={d === day} className={d === day ? "on" : ""} onClick={() => onDate(d.date)}>
                <b className={n.wd === 0 || n.holiday ? "sun" : ""}>{n.short === "今日" ? "今日" : `${n.short} ${n.md}`}</b>
                <span title={`${d.grade.label}・釣りやすさ ${d.score ?? "なし"}`}>{d.grade.tone === "stop" ? "" : d.grade.mark}</span>
                <strong>{d.grade.tone === "stop" ? <em>見合わせ</em> : w ? <Hours from={w.from} to={w.to} /> : <em>なし</em>}</strong>
                <small className={(v ?? 0) >= 10 ? "warn" : ""}>{v != null ? `風${v}m` : "風は未発表"}</small>
              </button>
            </li>
          );
        })}
      </ul>
    </>
  );
}
