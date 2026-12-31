"use client";

// トップの主役：大阪湾の地図の上に、エリアごとの「その日のねらい目」を書く。
// 文字の場所はエリアごとに固定（日や地点で動かさない）。点は、時間を出している釣り場の場所。
import type { AreaPick } from "@/app/components/dash/pick";
import MAP from "@/lib/bayMap.json";

// 地図の中での文字の左上（390×360 の座標）
const AT: Record<string, [number, number]> = {
  "神戸・明石": [168, 46],
  大阪湾奥: [270, 16],
  播磨: [48, 74],
  淡路島: [80, 226],
  泉州: [248, 242],
  和歌山: [268, 304],
};
export const MAP_AREAS = Object.keys(AT);

export const Hours = ({ from, to }: { from: number; to: number }) => (
  <>
    {from}
    <i>–</i>
    {to}
    <small>時</small>
  </>
);

const Label = ({ p, on, onPick }: { p: AreaPick; on: boolean; onPick: (area: string) => void }) => {
  const at = AT[p.area];
  return (
    <button type="button" className={on ? "on" : ""} aria-pressed={on} onClick={() => onPick(p.area)} style={at && { left: `${(at[0] / MAP.w) * 100}%`, top: `${(at[1] / MAP.h) * 100}%` }}>
      <span>{p.area}</span>
      {p.best ? (
        <b>
          <Hours {...p.best.win} />
        </b>
      ) : (
        <b className="no">{p.none}</b>
      )}
    </button>
  );
};

export default function BayMap({ picks, selected, onPick }: { picks: AreaPick[]; selected: string | null; onPick: (area: string) => void }) {
  const inMap = picks.filter((p) => AT[p.area]);
  const rest = picks.filter((p) => !AT[p.area]);
  return (
    <div className="bay" role="group" aria-label="エリアを選ぶ">
      {inMap.length > 0 && (
        <div className="bay-map">
          <svg viewBox={`0 0 ${MAP.w} ${MAP.h}`} aria-hidden>
            <rect width={MAP.w} height={MAP.h} className="bay-sea" />
            <path d={MAP.path} className="bay-land" />
            {inMap.map(({ area, best }) => {
              if (!best || best.spot.lat == null || best.spot.lon == null) return null;
              const x = (best.spot.lon - MAP.lon0) * MAP.kx;
              const y = (MAP.lat1 - best.spot.lat) * MAP.ky;
              if (x < 4 || x > MAP.w - 4 || y < 4 || y > MAP.h - 4) return null; // 地図の外の釣り場（由良など）は点を打たない
              return <circle key={area} cx={x} cy={y} r={area === selected ? 6 : 4} className={area === selected ? "bay-dot on" : "bay-dot"} />;
            })}
          </svg>
          {inMap.map((p) => (
            <Label key={p.area} p={p} on={p.area === selected} onPick={onPick} />
          ))}
        </div>
      )}
      <div className="bay-rows">
        {rest.map((p) => (
          <Label key={p.area} p={p} on={p.area === selected} onPick={onPick} />
        ))}
      </div>
    </div>
  );
}
