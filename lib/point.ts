// トップのダッシュボードに出す1地点分のデータ。釣り場はビルド時に作った JSON、全国の潮位地点はブラウザで組み立てる。
import { tideCodeOf } from "@/lib/favorites";
import { moonInfo } from "@/lib/moon";
import { dirName, evaluateDay, type DayInput, type DayResult, type Slot } from "@/lib/shio";
import { sunTimes } from "@/lib/sun";
import { addDays, jstToday, type TideDay } from "@/lib/tideCalc";
import { loadPrediction } from "@/lib/tideObs";

export type PointDay = Pick<DayResult, "date" | "tide" | "high" | "low" | "sun" | "tideName" | "slots" | "score" | "grade" | "windows" | "safety"> & {
  past: { name: string; index: number }[]; // 過去の実績（その時期・潮の大きさ）。釣りやすさの点数とは混ぜない
};
export type Point = {
  id: string;
  kind: "spot" | "tide";
  name: string;
  sub: string;
  station: string; // 潮位表の地点名
  days: PointDay[]; // 前日から
  recent: string[]; // 最近の釣果
  href: string; // くわしい潮・海況
  spotHref: string | null; // 料金・ルール
};
type TidePt = { code: string; name: string; pref: string; lat: number; lon: number };
type MarineTide = { run: string; stepHours: number; ws: (number | null)[]; wd: (number | null)[]; swh: (number | null)[]; rain: (number | null)[] };

const cache = new Map<string, Promise<unknown>>();
function getJson<T>(url: string): Promise<T> {
  if (!cache.has(url))
    cache.set(
      url,
      fetch(url)
        .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${url} ${r.status}`))))
        .catch((e) => {
          cache.delete(url); // 次に開いたときに読み直せるようにする
          throw e;
        }),
    );
  return cache.get(url) as Promise<T>;
}

export type SpotLite = { slug: string; name: string; type: string; area: string; lat: number; lon: number };
export const loadSpotList = () => getJson<{ spots: SpotLite[] }>("/app-data/spots.json").then((d) => d.spots);
export const loadTideList = () => getJson<{ points: TidePt[] }>("/app-data/tides.json").then((d) => d.points);

function tideSlots(date: string, m: MarineTide | null): Slot[] {
  return Array.from({ length: 8 }, (_, k) => {
    const hour = k * 3;
    const i = m ? Math.round((Date.parse(`${date}T00:00:00+09:00`) + hour * 3600e3 - Date.parse(m.run)) / (m.stepHours * 3600e3)) : -1;
    const at = (a?: (number | null)[]) => (i >= 0 ? a?.[i] ?? null : null);
    const ws = at(m?.ws);
    const wd = at(m?.wd);
    return {
      hour,
      weather: (at(m?.rain) ?? 0) >= 0.5 ? "雨" : null,
      temp: null,
      pop: null,
      windDir: wd == null ? null : dirName(wd),
      windMin: null,
      windMax: ws == null ? null : Math.round(ws),
      windEst: false,
      swh: at(m?.swh),
      mwp: null,
      mwd: null,
      waveEst: false,
      thunder: false,
      thunderText: false,
    };
  });
}

async function loadTidePoint(id: string, code: string): Promise<Point> {
  const pt = (await loadTideList()).find((p) => p.code === code);
  if (!pt) throw new Error(`地点がありません: ${code}`);
  const today = jstToday();
  const dates = Array.from({ length: 9 }, (_, i) => addDays(today, i - 1));
  const years = [...new Set([...dates, addDays(today, 8)].map((d) => Number(d.slice(0, 4))))];
  const [marine, ...preds] = await Promise.all([
    getJson<MarineTide>(`/data/marine-tide/${code}.json`).catch(() => null),
    ...years.map((y) => loadPrediction(code, y)),
  ]);
  const map = new Map<string, TideDay>();
  for (const p of preds) for (const d of p ?? []) map.set(d.date, d);
  const days = dates.flatMap((date): PointDay[] => {
    const t = map.get(date);
    if (!t) return [];
    const moon = moonInfo(date);
    const input: DayInput = {
      date,
      tide: [...t.hourly.slice(0, 24), map.get(addDays(date, 1))?.hourly[0] ?? t.hourly[23]],
      high: t.high,
      low: t.low,
      sun: sunTimes(date, pt.lat, pt.lon),
      moonAge: moon.age,
      tideName: moon.tideName,
      open: null,
      close: null,
      species: null,
      jma: null,
      slots: tideSlots(date, marine),
      waveFar: false,
    };
    return [{ ...evaluateDay(input, "一般の釣り場"), past: [] }];
  });
  if (!days.length) throw new Error(`潮位表を読めません: ${code}`);
  return { id, kind: "tide", name: pt.name, sub: `${pt.pref}・潮位地点`, station: pt.name, days, recent: [], href: `/tide/${code.toLowerCase()}/`, spotHref: null };
}

export function loadPoint(id: string): Promise<Point> {
  const code = tideCodeOf(id);
  return code ? loadTidePoint(id, code) : getJson<Point>(`/app-data/board/${id}.json`);
}
