// おすすめ釣り場の並べ方と、エリアごとの「その日のねらい目」。地図とおすすめの一覧で同じ計算を使う
import type { RecDay, RecSpot } from "@/lib/recommend";

type Win = RecDay["windows"][number];
export type Ranked = { s: RecSpot; d: RecDay; windows: Win[]; best: number };
export type AreaPick = { area: string; best: { spot: RecSpot; win: Win } | null; none: string; first: RecSpot };

const top = (ws: Win[]) => ws.reduce((a, b) => (b.score > a.score ? b : a));
export const bestWindow = top;

// その日の、これから入れる「ねらい目」がある釣り場を点数順に。見合わせ推奨（強風・高波・雷）の場所は出さない
export function rank(spots: RecSpot[], date: string, fromH: number): Ranked[] {
  return spots
    .flatMap((s) => {
      const d = s.days[date];
      if (!d || d.tone === "stop") return [];
      const windows = d.windows.filter((w) => w.to > fromH);
      return windows.length ? [{ s, d, windows, best: top(windows).score }] : [];
    })
    .sort((a, b) => b.best - a.best || (a.d.wind ?? 99) - (b.d.wind ?? 99));
}

// エリアの並びは、いつも areas の順。keep の釣り場を選んでいるときは、そのエリアはその釣り場の時間を出す
export function pickAreas(spots: RecSpot[], areas: string[], date: string, fromH: number, keep: string | null): AreaPick[] {
  return areas.flatMap((area) => {
    const own = spots.filter((s) => s.area === area);
    if (!own.length) return [];
    const kept = own.filter((s) => s.slug === keep);
    const r = rank(kept.length ? kept : own, date, fromH)[0];
    const days = (kept.length ? kept : own).map((s) => s.days[date]).filter(Boolean);
    const stop = days.length > 0 && days.every((d) => d.tone === "stop");
    const past = days.some((d) => d.tone !== "stop" && d.windows.length > 0);
    return [{ area, best: r ? { spot: r.s, win: top(r.windows) } : null, none: stop ? "見合わせ" : past ? "終了" : "なし", first: kept[0] ?? own[0] }];
  });
}
