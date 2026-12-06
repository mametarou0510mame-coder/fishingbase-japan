import type { Metadata } from "next";
import Link from "next/link";
import { COLUMN_THEMES, columnPlan, columns, jpDate } from "@/lib/columns";

export const metadata: Metadata = {
  title: "釣りのコラム（釣り人の疑問に1本で1つ答える）",
  description:
    "サビキで隣だけ釣れるのはなぜ？ タイラバはなぜ合わせない？ 冬の堤防で魚はどこにいる？ 釣り人が調べる疑問に、出典と海の中の3DCG動画つきで答えるコラムです。",
  alternates: { canonical: "/column/" },
};

export default function ColumnIndex() {
  const list = columns();
  const done = new Set(list.map((c) => c.no));
  const planned = columnPlan().filter((p) => !done.has(p.no));
  const themes = [...COLUMN_THEMES, ...new Set(list.map((c) => c.theme).filter((t) => !(COLUMN_THEMES as readonly string[]).includes(t)))];
  return (
    <article>
      <h1>釣りのコラム</h1>
      <p className="lead">
        釣り人が調べる疑問に、1本で1つ答えます。最初に答えを書き、理由と出典、海の中を再現した動画を付けています。
      </p>
      {themes.map((t) => {
        const items = list.filter((c) => c.theme === t);
        if (items.length === 0) return null;
        return (
          <section key={t}>
            <h2>{t}</h2>
            <div className="cards">
              {items.map((c) => (
                <Link key={c.slug} href={`/column/${c.slug}/`} className="card card-link guide-card">
                  <span className="num">
                    {jpDate(c.date)}
                    {c.video ? "・動画あり" : ""}
                  </span>
                  <h3>{c.title}</h3>
                  <p>{c.description}</p>
                </Link>
              ))}
            </div>
          </section>
        );
      })}
      {planned.length > 0 && (
        <>
          <h2>これから書くコラム</h2>
          <ul className="plan-list">
            {planned.map((p) => (
              <li key={p.no}>{p.title}</li>
            ))}
          </ul>
          <p className="small">
            知りたい疑問は<Link href="/request/">要望の書き込み箱</Link>へどうぞ。
          </p>
        </>
      )}
    </article>
  );
}
