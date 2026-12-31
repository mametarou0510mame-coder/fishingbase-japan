"use client";

import Link from "next/link";
import { useState } from "react";
import FavoriteButton from "@/app/components/FavoriteButton";
import { Hours } from "@/app/components/dash/BayMap";
import { dayName } from "@/app/components/dash/PointPanel";
import { rank } from "@/app/components/dash/pick";
import type { RecSpot } from "@/lib/recommend";

const SHOW = 5;

export default function Recommend({ date, today, fromH, spots, area, region }: { date: string; today: string; fromH: number; spots: RecSpot[]; area: string | null; region: "kansai" | "all" }) {
  const [more, setMore] = useState(false);
  const [only, setOnly] = useState(false);
  const canOnly = !!area && spots.some((s) => s.area === area);
  const ranked = rank(only && canOnly ? spots.filter((s) => s.area === area) : spots, date, fromH);
  const shown = ranked.slice(0, more ? 20 : SHOW);
  const n = dayName(date, today);
  return (
    <section className="rc" aria-label="おすすめの釣り場">
      <header>
        <h2>{n.wd >= 0 && (n.label === "今日" || n.label === "明日") ? n.label : `${n.label} ${n.md}`}のおすすめ釣り場</h2>
        {canOnly && (
          <button type="button" className="linklike" aria-pressed={only} onClick={() => setOnly(!only)}>
            {only ? (region === "kansai" ? "関西の全部を見る" : "全部を見る") : `${area}だけ見る`}
          </button>
        )}
      </header>
      {shown.length ? (
        <ol>
          {shown.map(({ s, d, windows }) => (
            <li key={s.slug}>
              <div>
                <Link href={s.href}>{s.name}</Link>
                <p className="rc-time">
                  {windows.map((w) => (
                    <span key={w.from}>
                      <Hours from={w.from} to={w.to} />
                    </span>
                  ))}
                </p>
                <p>{[s.area, d.wind != null && `風${d.wind}m`, d.wave != null && `波${d.wave.toFixed(1)}m`].filter(Boolean).join("・")}</p>
                {s.recent.length > 0 && <p>最近：{s.recent.join("、")}</p>}
                {d.caution && <p className="rc-warn">注意：{d.caution}</p>}
              </div>
              <FavoriteButton slug={s.slug} name={s.name} />
            </li>
          ))}
        </ol>
      ) : (
        <p className="rc-none">この日は、おすすめできる釣り場がありません（風・波が強い、または目立つねらい目がない）。</p>
      )}
      {ranked.length > SHOW && (
        <button type="button" className="rc-more" onClick={() => setMore(!more)}>
          {more ? "閉じる" : "もっと見る"}
        </button>
      )}
      <p className="rc-note">
        潮の動き・まずめ・天気・風・波から出した「釣りやすさの目安」の高い順です。釣果や安全を保証するものではありません。地図の海岸線は国土数値情報（行政区域、国土交通省）を加工して作成。
      </p>
    </section>
  );
}
