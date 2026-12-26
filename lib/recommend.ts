// ビルド時に、トップの「今日のおすすめ釣り場」の元データを作る。
// 点数と安全の目安は、地点のカードや /shio/ と同じ「釣りどき指数」（lib/shio.ts）を使い、画面の中で食い違わないようにする。
// 自動投稿が読む /sns/today.json は今までどおり lib/jiaiBuild.ts で作る（ここは関係しない）。
import { areaOfSpot } from "@/lib/areas";
import { summarize } from "@/lib/catches";
import { buildBoard } from "@/lib/shioData";
import { isKansai, publishedSpots, spotHref } from "@/lib/spots";
import type { DayResult } from "@/lib/shio";

export type RecDay = { tone: DayResult["grade"]["tone"]; caution: string | null; windows: DayResult["windows"]; wind: number | null; wave: number | null };
export type RecSpot = { slug: string; name: string; href: string; area: string; kansai: boolean; recent: string[]; reports: number; days: Record<string, RecDay> };

const max = (a: (number | null)[]) => {
  const v = a.filter((x): x is number => x != null);
  return v.length ? Math.max(...v) : null;
};

// 今日・明日・あさってと、7日以内の土日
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
        recent: summary.slice(0, 3).map((x) => x.species.replace(/（.*?）/g, "")),
        reports: summary.reduce((a, b) => a + b.reports, 0),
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
  dates = dates.filter((d, i) => i < 3 || [0, 6].includes(new Date(`${d}T00:00:00Z`).getUTCDay()));
  for (const s of spots) s.days = Object.fromEntries(Object.entries(s.days).filter(([d]) => dates.includes(d)));
  return { dates, spots };
}
