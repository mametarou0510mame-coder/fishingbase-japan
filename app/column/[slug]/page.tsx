import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import SocialFollow from "@/app/components/SocialFollow";
import { columns, findColumn, jpDate } from "@/lib/columns";
import { findGuide, recentSpotsForGuide } from "@/lib/guides";
import { spotHref } from "@/lib/prefs";
import { SITE } from "@/lib/site";

export const dynamicParams = false;
export function generateStaticParams() {
  return columns().map((c) => ({ slug: c.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const c = findColumn((await params).slug);
  if (!c) return {};
  const images = c.video ? [{ url: `https://i.ytimg.com/vi/${c.video.youtube}/hqdefault.jpg`, width: 480, height: 360, alt: c.title }] : undefined;
  return {
    title: c.title,
    description: c.description,
    alternates: { canonical: `/column/${c.slug}/` },
    openGraph: { type: "article", title: c.title, description: c.description, url: `/column/${c.slug}/`, publishedTime: c.date, modifiedTime: c.updated ?? c.date, ...(images ? { images } : {}) },
  };
}

export default async function ColumnPage({ params }: { params: Promise<{ slug: string }> }) {
  const c = findColumn((await params).slug);
  if (!c) notFound();
  const guide = c.guide ? findGuide(c.guide) : undefined;
  const recent = guide ? recentSpotsForGuide(guide) : [];
  const others = columns()
    .filter((x) => x.slug !== c.slug)
    .sort((a, b) => Number(b.theme === c.theme) - Number(a.theme === c.theme))
    .slice(0, 5);
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Article",
    headline: c.title,
    description: c.description,
    datePublished: c.date,
    dateModified: c.updated ?? c.date,
    mainEntityOfPage: `${SITE.url}/column/${c.slug}/`,
    author: { "@type": "Organization", name: SITE.name, url: `${SITE.url}/about/` },
    publisher: { "@type": "Organization", name: SITE.name, url: SITE.url },
    ...(c.video ? { image: `https://i.ytimg.com/vi/${c.video.youtube}/hqdefault.jpg` } : {}),
  };
  return (
    <article className="column">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <p className="small">
        <Link href="/column/">コラム</Link> › {c.theme}
      </p>
      <h1>{c.title}</h1>
      <p className="small">
        {jpDate(c.date)}
        {c.updated && c.updated !== c.date ? `（${jpDate(c.updated)}更新）` : ""}・{SITE.name}編集部
      </p>

      <div className="card column-answer">
        <h2>先に答え</h2>
        <p>{c.answer}</p>
      </div>

      {c.video && (
        <>
          <iframe
            className="column-video"
            src={`https://www.youtube-nocookie.com/embed/${c.video.youtube}?rel=0`}
            title={c.video.title}
            loading="lazy"
            allow="accelerometer; encrypted-media; gyroscope; picture-in-picture"
            allowFullScreen
          />
          <p className="small" style={{ textAlign: "center" }}>
            海の中を3DCGで再現した動画：
            <a href={`https://www.youtube.com/watch?v=${c.video.youtube}`} target="_blank" rel="noopener noreferrer">
              {c.video.title}
            </a>
          </p>
        </>
      )}

      {c.sections.map((s) => (
        <section key={s.h}>
          <h2>{s.h}</h2>
          {s.p.map((t) => (
            <p key={t}>{t}</p>
          ))}
          {s.list && (
            <ul>
              {s.list.map((t) => (
                <li key={t}>{t}</li>
              ))}
            </ul>
          )}
        </section>
      ))}

      <h2>次の釣行で試すこと</h2>
      <p>
        <strong>{c.takeaway}</strong>
      </p>

      {guide && recent.length > 0 && (
        <>
          <h2>最近、{guide.targets.slice(0, 2).join("・")}などが釣れている釣り場</h2>
          <ul>
            {recent.slice(0, 6).map((r) => (
              <li key={r.spot.slug}>
                <Link href={spotHref(r.spot)}>{r.spot.name}</Link>
                <span className="small">
                  （直近2週間の釣果報告 {r.reports}件・最新 {r.latest.slice(5).replace("-", "/")}）
                </span>
              </li>
            ))}
          </ul>
          <p className="small">施設・渡船・釣具店が公開している釣果をもとにしています。現地のルールを必ず確認してください。</p>
        </>
      )}

      <h2>あわせて見る</h2>
      <ul>
        {c.video && (
          <li>
            <a href={`https://www.youtube.com/watch?v=${c.video.youtube}`} target="_blank" rel="noopener noreferrer">
              動画で見る：{c.video.title}（YouTube）
            </a>
          </li>
        )}
        {guide && (
          <li>
            <Link href={`/guide/${guide.slug}/`}>
              釣り方ガイド：{guide.title}（道具のリストつき）
            </Link>
          </li>
        )}
        {c.links.map((l) => (
          <li key={l.href}>
            <Link href={l.href}>{l.label}</Link>
          </li>
        ))}
      </ul>
      <SocialFollow />

      <h2>参考にした資料</h2>
      <ul className="column-sources">
        {c.sources.map((s) => (
          <li key={s.url}>
            <a href={s.url} target="_blank" rel="noopener noreferrer">
              {s.label}
            </a>
          </li>
        ))}
      </ul>
      <p className="small">
        釣り方の解説は、メーカーや釣りの解説にもとづく経験則で、その日の海によって変わります。釣り禁止・立入禁止の場所には入らず、ライフジャケットを着けてください。
      </p>

      {others.length > 0 && (
        <>
          <h2>ほかのコラム</h2>
          <ul>
            {others.map((o) => (
              <li key={o.slug}>
                <Link href={`/column/${o.slug}/`}>{o.title}</Link>
              </li>
            ))}
          </ul>
          <p>
            <Link href="/column/">コラムの一覧</Link>
          </p>
        </>
      )}
    </article>
  );
}
