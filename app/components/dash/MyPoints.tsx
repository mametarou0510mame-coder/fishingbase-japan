"use client";

// トップの主役：お気に入りの地点の小さいカードと、選んだ地点のタイドグラフ
import { useEffect, useRef, useState } from "react";
import AddPoint from "@/app/components/dash/AddPoint";
import { toTideMap } from "@/app/components/dash/PointChart";
import PointPanel from "@/app/components/dash/PointPanel";
import { useFavorites } from "@/app/components/useFavorites";
import { loadPoint, type Point } from "@/lib/point";
import { jstHour, jstToday, predictedAt, stageAt } from "@/lib/tideCalc";

// まだお気に入りがない人に見せる地点（大阪・神戸・和歌山）
const SAMPLE = ["nanko-uotsuri-en", "hiraiso-umizuri-koen", "marina-city-tsuri-koen"];
const LAST = "tsuredoki:last-point";

type Loaded = Record<string, Point | "error">;

function Spark({ point, nowH }: { point: Point; nowH: number }) {
  const today = jstToday();
  const map = toTideMap(point.days);
  const pts = Array.from({ length: 49 }, (_, i) => predictedAt(map, today, i / 2)).map((v, i) => ({ h: i / 2, v })).filter((p): p is { h: number; v: number } => p.v != null);
  const now = predictedAt(map, today, nowH);
  if (pts.length < 10 || now == null) return null;
  const lo = Math.min(...pts.map((p) => p.v));
  const hi = Math.max(...pts.map((p) => p.v));
  const x = (h: number) => 4 + (h / 24) * 104;
  const y = (v: number) => 5 + (1 - (v - lo) / (hi - lo || 1)) * 22;
  return (
    <svg width={112} height={32} aria-hidden>
      <path d={pts.map((p, i) => `${i ? "L" : "M"}${x(p.h).toFixed(1)},${y(p.v).toFixed(1)}`).join("")} className="pc-line thin" />
      <circle cx={x(nowH)} cy={y(now)} r={4} className="pc-nowdot" />
    </svg>
  );
}

export default function MyPoints() {
  const favs = useFavorites();
  const [nowH, setNowH] = useState<number | null>(null);
  const [data, setData] = useState<Loaded>({});
  const [sel, setSel] = useState<string | null>(null);
  const [adding, setAdding] = useState(false);
  const asked = useRef(new Set<string>());

  useEffect(() => {
    setNowH(jstHour());
    try {
      setSel(localStorage.getItem(LAST));
    } catch {
      /* 前に選んだ地点を覚えられない環境 */
    }
    const t = setInterval(() => setNowH(jstHour()), 60e3);
    return () => clearInterval(t);
  }, []);

  const ids = favs === null ? [] : favs.length ? favs : SAMPLE;
  const key = ids.join(",");
  const load = (id: string) => {
    asked.current.add(id);
    loadPoint(id)
      .then((p) => setData((d) => ({ ...d, [id]: p })))
      .catch(() => {
        asked.current.delete(id);
        setData((d) => ({ ...d, [id]: "error" }));
      });
  };
  useEffect(() => {
    for (const id of ids) if (!asked.current.has(id)) load(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  const choose = (id: string) => {
    setSel(id);
    try {
      localStorage.setItem(LAST, id);
    } catch {
      /* 覚えられなくても表示はできる */
    }
  };
  const cur = sel && ids.includes(sel) ? sel : ids[0];
  const point = cur ? data[cur] : undefined;

  return (
    <section className="mp" aria-label="マイ地点の潮">
      <div className="mp-top">
        <h2>{favs && !favs.length ? "潮を見る" : "マイ地点"}</h2>
        {favs && !favs.length && <p>よく行く場所を★で登録すると、ここに並びます</p>}
      </div>
      <div className="mp-strip">
        {ids.map((id) => {
          const p = data[id];
          if (!p || p === "error" || nowH === null)
            return (
              <button key={id} type="button" className={id === cur ? "mp-card on" : "mp-card"} aria-pressed={id === cur} onClick={() => choose(id)}>
                <b>{p === "error" ? "読み込めません" : "読み込み中"}</b>
              </button>
            );
          return (
            <button key={id} type="button" className={id === cur ? "mp-card on" : "mp-card"} aria-pressed={id === cur} onClick={() => choose(id)}>
              <b>{p.name}</b>
              <Spark point={p} nowH={nowH} />
              <small>{stageAt(toTideMap(p.days), jstToday(), nowH)?.label.replace("（潮止まり）", "") ?? ""}</small>
            </button>
          );
        })}
        <button type="button" className="mp-card add" onClick={() => setAdding(true)}>
          <i aria-hidden>＋</i>
          <b>地点を追加</b>
        </button>
      </div>
      <div className="panel pp">
        {point === "error" ? (
          <p className="pp-wait">
            この地点のデータを読み込めませんでした。{" "}
            <button type="button" className="linklike" onClick={() => cur && load(cur)}>
              もう一度読み込む
            </button>
          </p>
        ) : point && nowH !== null ? (
          <PointPanel key={point.id} point={point} nowH={nowH} />
        ) : (
          <p className="pp-wait">潮のデータを読み込み中…</p>
        )}
      </div>
      <AddPoint open={adding} favs={favs ?? []} onClose={() => setAdding(false)} onAdd={choose} />
    </section>
  );
}
