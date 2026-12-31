"use client";

// トップ：7日の日付 → 大阪湾の地図 → 選んだ釣り場 → おすすめ釣り場。日付は1つだけで、全部が一緒に変わる
import { useEffect, useMemo, useRef, useState } from "react";
import AddPoint from "@/app/components/dash/AddPoint";
import BayMap, { MAP_AREAS } from "@/app/components/dash/BayMap";
import PointPanel, { dayName } from "@/app/components/dash/PointPanel";
import Recommend from "@/app/components/dash/Recommend";
import { pickAreas, rank } from "@/app/components/dash/pick";
import { useFavorites } from "@/app/components/useFavorites";
import { loadPoint, type Point } from "@/lib/point";
import type { RecSpot } from "@/lib/recommend";
import { jstHour, jstToday } from "@/lib/tideCalc";

const LAST = "tsuredoki:last-point";
const FIRST_AREA = "大阪湾奥"; // ★がない人が最初に見るエリア
type Sel = { id: string } | { area: string };

export default function Home({ dates, spots }: { dates: string[]; spots: RecSpot[] }) {
  const favs = useFavorites();
  const [now, setNow] = useState<{ today: string; h: number } | null>(null);
  const [picked, setPicked] = useState<string | null>(null);
  const [sel, setSel] = useState<Sel | null>(null);
  const [region, setRegion] = useState<"kansai" | "all">("kansai");
  const [adding, setAdding] = useState(false);
  const [data, setData] = useState<Record<string, Point | "error">>({});
  const asked = useRef(new Set<string>());
  const last = useRef<string | null>(null);

  useEffect(() => {
    try {
      last.current = localStorage.getItem(LAST);
    } catch {
      /* 前に選んだ地点を覚えられない環境 */
    }
    const read = () => setNow({ today: jstToday(), h: jstHour() });
    read();
    const t = setInterval(read, 60e3);
    return () => clearInterval(t);
  }, []);

  const today = now?.today ?? dates[0];
  const days = dates.filter((d) => d >= today);
  const fromH = (d: string | undefined) => (d === today ? now?.h ?? 0 : 0);
  const mine = useMemo(() => spots.filter((s) => (region === "kansai" ? s.kansai : !s.kansai)), [spots, region]);
  // 今日これからのねらい目があるエリアが3つより少ない時間（夕方以降など）は、明日を先に開く
  const auto = useMemo(() => {
    const k = spots.filter((s) => s.kansai);
    return days[0] && days[1] && new Set(rank(k, days[0], fromH(days[0])).map((x) => x.s.area)).size < 3 ? days[1] : days[0];
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [spots, now]);
  const date = picked && days.includes(picked) ? picked : auto;

  const areas = useMemo(() => {
    const names = [...new Set(mine.map((s) => s.area).filter(Boolean))];
    return region === "kansai" ? [...MAP_AREAS.filter((a) => names.includes(a)), ...names.filter((a) => !MAP_AREAS.includes(a))] : names;
  }, [mine, region]);

  // 選んでいるもの：自分で選んだ釣り場・エリア → ★（前に見ていたもの）→ 大阪湾奥
  const cur: Sel | null = sel ?? (favs === null ? null : favs.length ? { id: last.current && favs.includes(last.current) ? last.current : favs[0] } : { area: FIRST_AREA });
  const keep = cur && "id" in cur ? cur.id : null;
  const picks = date ? pickAreas(mine, areas, date, fromH(date), keep) : [];
  const byArea = cur && "area" in cur ? picks.find((p) => p.area === cur.area) : undefined;
  const id = keep ?? byArea?.best?.spot.slug ?? byArea?.first.slug ?? null;
  const point = id ? data[id] : undefined;
  const area = cur && "area" in cur ? cur.area : (spots.find((s) => s.slug === id)?.area ?? (point && point !== "error" ? areas.find((a) => point.sub.startsWith(`${a}・`)) : undefined) ?? null);

  const load = (p: string) => {
    asked.current.add(p);
    loadPoint(p)
      .then((v) => setData((d) => ({ ...d, [p]: v })))
      .catch(() => {
        asked.current.delete(p);
        setData((d) => ({ ...d, [p]: "error" }));
      });
  };
  const need = [...new Set([...(favs ?? []), ...(id ? [id] : [])])].join(",");
  useEffect(() => {
    for (const p of need.split(",")) if (p && !asked.current.has(p)) load(p);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [need]);

  const choose = (p: string) => {
    setSel({ id: p });
    try {
      localStorage.setItem(LAST, p);
    } catch {
      /* 覚えられなくても表示はできる */
    }
  };
  const favName = (f: string) => {
    const v = data[f];
    return spots.find((s) => s.slug === f)?.name ?? (v === "error" ? "読み込めません" : v?.name ?? "読み込み中");
  };

  return (
    <>
      <div className="hb-region" role="group" aria-label="地域">
        {(["kansai", "all"] as const).map((r) => (
          <button
            key={r}
            type="button"
            aria-pressed={region === r}
            className={region === r ? "on" : ""}
            onClick={() => {
              setRegion(r);
              if (r !== region) {
                const first = r === "kansai" ? FIRST_AREA : spots.find((s) => !s.kansai && s.area)?.area;
                setSel(first ? { area: first } : null);
              }
            }}
          >
            {r === "kansai" ? "関西" : "全国"}
          </button>
        ))}
      </div>
      <div className="hb-days" role="group" aria-label="日付">
        {days.map((d) => {
          const n = dayName(d, today);
          return (
            <button key={d} type="button" aria-pressed={d === date} aria-label={`${n.label} ${n.md}`} className={d === date ? "on" : n.wd === 0 || n.holiday ? "sun" : ""} onClick={() => setPicked(d)}>
              {n.short}
              <b>{Number(d.slice(8))}</b>
            </button>
          );
        })}
      </div>
      <div className="hb-main">
        <BayMap picks={picks} selected={area ?? null} onPick={(a) => setSel({ area: a })} />
        <div className="hb-point">
          {favs && favs.length > 0 && (
            <div className="mp-strip" role="group" aria-label="★の地点">
              {favs.map((f) => (
                <button key={f} type="button" className={f === id ? "mp-card on" : "mp-card"} aria-pressed={f === id} onClick={() => choose(f)}>
                  {favName(f)}
                </button>
              ))}
            </div>
          )}
          <div className="pp">
            {point === "error" ? (
              <p className="pp-wait">
                この地点のデータを読み込めませんでした。{" "}
                <button type="button" className="linklike" onClick={() => id && load(id)}>
                  もう一度読み込む
                </button>
              </p>
            ) : point && now && date ? (
              <PointPanel key={point.id} point={point} nowH={now.h} date={date} onDate={setPicked}>
                <button type="button" className="mp-add" onClick={() => setAdding(true)}>
                  ほかの場所を探す
                </button>
              </PointPanel>
            ) : (
              <p className="pp-wait">{days.length ? "潮のデータを読み込み中…" : "潮位表のデータを更新中です。少し時間をおいて開き直してください。"}</p>
            )}
          </div>
        </div>
      </div>
      {date && <Recommend date={date} today={today} fromH={fromH(date)} spots={mine} area={area} region={region} />}
      <AddPoint open={adding} favs={favs ?? []} onClose={() => setAdding(false)} onAdd={choose} />
    </>
  );
}
