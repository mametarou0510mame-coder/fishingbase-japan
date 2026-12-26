import { areaOfSpot } from "@/lib/areas";
import { summarize } from "@/lib/catches";
import type { Point, PointDay } from "@/lib/point";
import { buildBoard } from "@/lib/shioData";
import { publishedSpots, spotHref } from "@/lib/spots";

// トップのダッシュボードが、お気に入りの釣り場ごとに読む軽いデータ（/app-data/spot/ から潮・天気・指数だけを抜いたもの）
export const dynamic = "force-static";
export const dynamicParams = false;

export function generateStaticParams() {
  return publishedSpots().map((s) => ({ slug: `${s.slug}.json` }));
}

export async function GET(_req: Request, { params }: { params: Promise<{ slug: string }> }) {
  const slug = (await params).slug.replace(/\.json$/, "");
  const spot = publishedSpots().find((s) => s.slug === slug)!;
  const board = buildBoard(spot);
  const days: PointDay[] = board.days.map(({ date, tide, high, low, sun, tideName, slots, score, grade, windows, safety, species }) => ({
    date, tide, high, low, sun, tideName, slots, score, grade, windows, safety,
    past: (species ?? []).filter((x) => x.index >= 5).slice(0, 3).map((x) => ({ name: x.species.replace(/（.*?）/g, ""), index: x.index })),
  }));
  const point: Point = {
    id: spot.slug,
    kind: "spot",
    name: spot.name,
    sub: `${areaOfSpot(spot.slug)?.name ?? spot.area}・${spot.type}`,
    station: board.station.name,
    days,
    recent: summarize([spot.slug]).list.slice(0, 5).map((x) => x.species.replace(/（.*?）/g, "")),
    href: `/shio/${spot.slug}/`,
    spotHref: spotHref(spot),
  };
  return Response.json(point);
}
