"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import FavoriteButton from "@/app/components/FavoriteButton";
import { dayName } from "@/app/components/dash/PointPanel";
import type { RecSpot } from "@/lib/recommend";
import { gradeOfScore } from "@/lib/shio";
import { jstHour, jstToday } from "@/lib/tideCalc";

const SHOW = 5;

// その日の、これから入れる「ねらい目」がある釣り場を点数順に。見合わせ推奨（強風・高波・雷）の場所は出さない
function rank(spots: RecSpot[], date: string, fromH: number) {
  return spots
    .flatMap((s) => {
      const d = s.days[date];
      if (!d || d.tone === "stop") return [];
      const windows = d.windows.filter((w) => w.to > fromH);
      if (!windows.length) return [];
      const best = Math.max(...windows.map((w) => w.score));
      return [{ s, d, windows, best, grade: gradeOfScore(best) }]; // 印は、これから入れる時間帯の点数で付ける
    })
    .sort((a, b) => b.best - a.best || (a.d.wind ?? 99) - (b.d.wind ?? 99));
}

export default function Recommend({ dates, spots }: { dates: string[]; spots: RecSpot[] }) {
  const [now, setNow] = useState<{ today: string; h: number } | null>(null);
  const [picked, setPicked] = useState<string | null>(null);
  const [area, setArea] = useState<"kansai" | "all">("kansai");
  const [more, setMore] = useState(false);
  useEffect(() => {
    const read = () => setNow({ today: jstToday(), h: jstHour() });
    read();
    const t = setInterval(read, 5 * 60e3);
    return () => clearInterval(t);
  }, []);
  const today = now?.today ?? dates[0];
  const list = useMemo(() => (area === "all" ? spots : spots.filter((s) => s.kansai)), [spots, area]);
  const tabs = dates.filter((d) => d >= today);
  const fromH = (d: string) => (d === today ? now?.h ?? 0 : 0);
  // 今日これからのねらい目が少ない時間（夕方以降など）は、明日を先に開く
  const auto = tabs[0] && rank(list, tabs[0], fromH(tabs[0])).length < 3 && tabs[1] ? tabs[1] : tabs[0];
  const date = picked && tabs.includes(picked) ? picked : auto;
  const ranked = date ? rank(list, date, fromH(date)) : [];
  const shown = more ? ranked.slice(0, 20) : ranked.slice(0, SHOW);
  const n = date ? dayName(date, today) : null;

  return (
    <section className="panel rc" aria-label="おすすめの釣り場">
      <header>
        <h2>{n ? `${n.label}のおすすめ釣り場` : "おすすめ釣り場"}</h2>
        <div className="seg" role="group" aria-label="地域">
          {(["kansai", "all"] as const).map((a) => (
            <button key={a} type="button" aria-pressed={area === a} className={area === a ? "on" : ""} onClick={() => setArea(a)}>
              {a === "kansai" ? "関西" : "全国"}
            </button>
          ))}
        </div>
      </header>
      <div className="rc-days" role="group" aria-label="日付">
        {tabs.map((d) => {
          const t = dayName(d, today);
          return (
            <button key={d} type="button" aria-pressed={d === date} className={d === date ? "on" : ""} onClick={() => setPicked(d)}>
              {t.label} <small>{t.md}</small>
            </button>
          );
        })}
      </div>
      {shown.length ? (
        <ol>
          {shown.map(({ s, d, windows, grade }) => (
            <li key={s.slug}>
              <span className={`tone ${grade.tone}`} title={grade.label}>{grade.mark}</span>
              <div>
                <Link href={s.href}>{s.name}</Link>
                <p className="rc-time">{windows.map((w) => <span key={w.from}>{w.from}–{w.to}<small>時</small></span>)}</p>
                <p>
                  {[s.area, d.wind != null && `風${d.wind}m`, d.wave != null && `波${d.wave.toFixed(1)}m`].filter(Boolean).join("・")}
                </p>
                {s.recent.length > 0 && <p>最近：{s.recent.join("、")}</p>}
                {d.caution && <p className="rc-warn">⚠ {d.caution}</p>}
              </div>
              <FavoriteButton slug={s.slug} name={s.name} />
            </li>
          ))}
        </ol>
      ) : (
        <p className="small">{tabs.length ? "この日は、おすすめできる釣り場がありません（風・波が強い、または目立つねらい目がない）。" : "おすすめのデータを更新中です。"}</p>
      )}
      {ranked.length > SHOW && (
        <button type="button" className="rc-more" onClick={() => setMore(!more)}>
          {more ? "閉じる" : "もっと見る"}
        </button>
      )}
      <p className="rc-note">潮の動き・まずめ・天気・風・波から出した「釣りやすさの目安」です。釣果や安全を保証するものではありません。</p>
    </section>
  );
}
