// ビルド時に、トップの「今日のおすすめ釣り場」の元データを作る。
// 点数は、地点のカードと同じ計算（lib/shio.ts。潮・まずめ・天気・風・波だけで、過去の釣果は使わない）にそろえる。
// 自動投稿が読む /sns/today.json は今までどおり lib/jiaiBuild.ts で作る（ここは関係しない）。
import { areaOfSpot } from "@/lib/areas";
import { summarize } from "@/lib/catches";
import { buildBoard } from "@/lib/shioData";
import { isKansai, publishedSpots, spotHref } from "@/lib/spots";
import type { DayResult } from "@/lib/shio";
import coords from "@/lib/spotCoords.json";

const COORDS = coords as Record<string, { lat: number; lon: number }>;

export type RecDay = { tone: DayResult["grade"]["tone"]; caution: string | null; windows: DayResult["windows"]; wind: number | null; wave: number | null };
export type RecSpot = { slug: string; name: string; href: string; area: string; kansai: boolean; lat: number | null; lon: number | null; recent: string[]; days: Record<string, RecDay> };

const max = (a: (number | null)[]) => {
  const v = a.filter((x): x is number => x != null);
  return v.length ? Math.max(...v) : null;
};

// 今日から7日分
export function buildRecommend(): { dates: string[]; spots: RecSpot[] } {
  let dates: string[] = [];
  const spots = publishedSpots()
    // 釣り堀は潮で選ぶ場所ではなく、一般の釣り場はおすすめとして名前を挙げない（今までのランキングと同じ）
    .filter((s) => s.type !== "一般の釣り場" && s.type !== "海上釣り堀")
    .map((s): RecSpot => {
      const board = buildBoard(s);
      const next = board.days.filter((d) => d.date >= board.today);
      if (next.length > dates.length) dates = next.map((d) => d.date);
      const summary = summarize([s.slug]).list;
      return {
        slug: s.slug,
        name: s.name,
        href: spotHref(s),
        area: areaOfSpot(s.slug)?.name ?? "",
        kansai: isKansai(s.pref),
        lat: COORDS[s.slug]?.lat ?? null,
        lon: COORDS[s.slug]?.lon ?? null,
        recent: summary.slice(0, 3).map((x) => x.species.replace(/（.*?）/g, "")),
        days: Object.fromEntries(
          next.map((d) => {
            // 風と波は、ねらい目の時間帯の値を見せる
            const slots = d.slots.filter((x) => d.windows.some((w) => x.hour < w.to && x.hour + 3 > w.from));
            return [
              d.date,
              {
                tone: d.grade.tone,
                caution: d.safety.level > 0 ? d.safety.reasons[0] ?? null : null,
                windows: d.windows,
                wind: max(slots.map((x) => x.windMax)),
                wave: max(slots.map((x) => x.swh)),
              },
            ];
          }),
        ),
      };
    });
  dates = dates.slice(0, 7);
  for (const s of spots) s.days = Object.fromEntries(Object.entries(s.days).filter(([d]) => dates.includes(d)));
  return { dates, spots };
}
