import type { MetadataRoute } from "next";
import { AREAS } from "@/lib/areas";
import { columns } from "@/lib/columns";
import { guides } from "@/lib/guides";
import { SITE } from "@/lib/site";
import { SPECIES } from "@/lib/species";
import { publishedSpots, spotHref } from "@/lib/spots";
import { TIDE_STATIONS, stationSlug } from "@/lib/tideStations";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const u = (p: string) => `${SITE.url}${p}`;
  const now = new Date();
  return [
    { url: u("/"), lastModified: now, changeFrequency: "daily", priority: 1 },
    { url: u("/kansai/"), lastModified: now, changeFrequency: "weekly", priority: 0.9 },
    { url: u("/kansai/area/"), lastModified: now, changeFrequency: "daily", priority: 0.9 },
    ...AREAS.map((a) => ({ url: u(`/kansai/area/${a.slug}/`), lastModified: now, changeFrequency: "daily" as const, priority: 0.8 })),
    ...publishedSpots().map((s) => ({
      url: u(spotHref(s)),
      lastModified: now,
      changeFrequency: "daily" as const,
      priority: 0.8,
    })),
    { url: u("/shio/"), lastModified: now, changeFrequency: "daily", priority: 0.9 },
    ...publishedSpots().map((s) => ({ url: u(`/shio/${s.slug}/`), lastModified: now, changeFrequency: "daily" as const, priority: 0.7 })),
    { url: u("/tide/"), lastModified: now, changeFrequency: "daily", priority: 0.8 },
    ...TIDE_STATIONS.map((s) => ({ url: u(`/tide/${stationSlug(s.code)}/`), lastModified: now, changeFrequency: "daily" as const, priority: 0.6 })),
    { url: u("/tools/"), lastModified: now, changeFrequency: "monthly", priority: 0.6 },
    { url: u("/tools/lure/"), lastModified: now, changeFrequency: "monthly", priority: 0.6 },
    { url: u("/goods/"), lastModified: now, changeFrequency: "monthly", priority: 0.5 },
    { url: u("/species/"), lastModified: now, changeFrequency: "monthly", priority: 0.6 },
    ...SPECIES.map((s) => ({ url: u(`/species/${s.slug}/`), lastModified: now, changeFrequency: "monthly" as const, priority: 0.6 })),
    { url: u("/guide/"), lastModified: now, changeFrequency: "weekly", priority: 0.7 },
    ...guides().map((g) => ({ url: u(`/guide/${g.slug}/`), lastModified: now, changeFrequency: "monthly" as const, priority: 0.7 })),
    { url: u("/column/"), lastModified: now, changeFrequency: "daily", priority: 0.8 },
    ...columns().map((c) => ({ url: u(`/column/${c.slug}/`), lastModified: new Date(c.updated ?? c.date), changeFrequency: "monthly" as const, priority: 0.7 })),
    { url: u("/kansai/month/"), lastModified: now, changeFrequency: "monthly", priority: 0.5 },
    ...Array.from({ length: 12 }, (_, i) => ({
      url: u(`/kansai/month/${i + 1}/`),
      lastModified: now,
      changeFrequency: "monthly" as const,
      priority: 0.5,
    })),
    ...["/links/", "/start/", "/map/", "/news/", "/gyotaku/", "/request/", "/gear/", "/gear/shore-jigging/", "/gear/sale/", "/tools/reel/", "/tools/weight/", "/safety/fish/", "/about/", "/pr-policy/", "/privacy/", "/terms/", "/disclaimer/", "/contact/"].map((p) => ({
      url: u(p),
      lastModified: now,
      changeFrequency: "yearly" as const,
      priority: 0.2,
    })),
  ];
}
