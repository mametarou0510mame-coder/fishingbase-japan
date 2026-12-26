import Link from "next/link";
import MyPoints from "@/app/components/dash/MyPoints";
import Recommend from "@/app/components/dash/Recommend";
import ToolCards from "@/app/components/ToolCards";
import HOT from "@/content/hot-notes.json";
import { AREAS } from "@/lib/areas";
import { summarize } from "@/lib/catches";
import { columns } from "@/lib/columns";
import { guides, type Guide } from "@/lib/guides";
import { buildRecommend } from "@/lib/recommend";
import { SITE } from "@/lib/site";
import "./dash.css";

const FAQ: { q: string; a: string }[] = [
  { q: "ツレドキはどんなサイトですか？", a: "大阪湾・神戸・明石・和歌山など関西を中心に、東京湾や北海道・九州など全国の釣り場ごとに、最近の釣果、潮の動き、時間ごとの天気と風、料金やルールを1ページにまとめた無料の釣り情報サイトです。全国約240地点のタイドグラフ（実測潮位つき）も見られます。" },
  { q: "「おすすめ釣り場」と「ねらい目」はどうやって決めていますか？", a: "気象庁の潮位表から潮がよく動く時間を、日の出・日の入りの時刻から朝夕のまずめを求め、釣り場の営業時間・天気・風・波の予報を決まった計算で点数にした「釣りやすさの目安」です。過去の釣果は点数に使っていません。" },
  { q: "お気に入りの地点は、どこに保存されますか？", a: "お使いの端末のブラウザの中だけに保存します。会員登録は要りません。別の端末には引き継がれず、ブラウザのデータを消すと一覧も消えます。" },
  { q: "釣果情報はどこから集めていますか？", a: "海釣り施設・渡船・釣具店が公開している釣果を毎日集計しています。各釣り場のページに出典のリンクを載せています。" },
  { q: "初心者におすすめの釣り場はどこですか？", a: "手すり・トイレ・レンタル竿がある海釣り施設が安心です。「条件で釣り場を探す」でレンタル竿ありの釣り場を絞り込めます。釣り方は「釣り方ガイド」で動画つきで紹介しています。" },
  { q: "利用に料金はかかりますか？", a: "無料でご利用いただけます。サイトは広告（アフィリエイト）の収益で運営しています。" },
  { q: "立入禁止の場所も載っていますか？", a: "載せていません。立入禁止区域や、管理者が釣りを認めていない場所は紹介しない方針です。現地の掲示やルールも必ずご確認ください。" },
];

export default function Home() {
  const rec = buildRecommend();
  const gs = guides();
  const picks = ["sabiki", "choinage", "anazuri", "shore-jigging", "eging", "ajing"].map((k) => gs.find((g) => g.slug === k)).filter((g): g is Guide => !!g);
  // 最近の釣果があるエリアだけ。関西（AREAS の先頭側）から順に
  const areas = AREAS.map((a) => ({ a, top: summarize(a.spots).list.slice(0, 3) }))
    .filter((x) => x.top.length > 0)
    .slice(0, 8);
  const jsonLd = [
    {
      "@context": "https://schema.org",
      "@type": "Organization",
      name: SITE.name,
      url: SITE.url,
      logo: `${SITE.url}/og.png`,
      sameAs: [SITE.instagram, SITE.youtube],
    },
    { "@context": "https://schema.org", "@type": "WebSite", name: SITE.name, url: SITE.url, inLanguage: "ja" },
    {
      "@context": "https://schema.org",
      "@type": "FAQPage",
      mainEntity: FAQ.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })),
    },
  ];
  return (
    <div className="wide dash">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <h1>今日はどこで、何時に釣る？</h1>

      <div className="dash-main">
        <MyPoints />
        <Recommend dates={rec.dates} spots={rec.spots} />
      </div>

      {HOT.until >= rec.dates[0] && (
        <section className="hot-notes">
          <h2>🔥 {HOT.title}</h2>
          <p>{HOT.sub}</p>
          <ul>
            {HOT.spots.map((x) => (
              <li key={x.name}>
                <b>{x.name}</b>（{x.area}）<span className="small">　{x.note}</span>
              </li>
            ))}
          </ul>
          <ul>
            {HOT.methods.map((m) => (
              <li key={m.title}>
                <b>{m.title}</b>：{m.body}
              </li>
            ))}
          </ul>
          <p className="small">
            運営の現場情報（{HOT.updated.replace(/^\d+-0?(\d+)-0?(\d+)$/, "$1月$2日")}更新）です。釣り禁止・立入禁止の場所には入らず、現地の表示に従ってください。<Link href={HOT.guide}>ショアジギングのやり方 →</Link>
          </p>
        </section>
      )}
      <section>
        <header className="sec">
          <h2>ツール</h2>
          <Link href="/tools/">すべて見る</Link>
        </header>
        <ToolCards limit={4} />
      </section>

      <section>
        <header className="sec">
          <h2>最近釣れている魚</h2>
          <Link href="/kansai/area/">全エリア</Link>
        </header>
        <ul className="area-grid">
          {areas.map(({ a, top }) => (
            <li key={a.slug}>
              <Link href={`/kansai/area/${a.slug}/`}>
                <b>{a.name}</b>
                <span>{top.map((t) => t.species.replace(/（.*）/, "")).join("、")}</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <div className="dash-read">
        <section>
          <header className="sec">
            <h2>釣り方ガイド</h2>
            <Link href="/guide/">全{gs.length}本</Link>
          </header>
          <ul className="rows">
            {picks.map((g) => (
              <li key={g.slug}>
                <Link href={`/guide/${g.slug}/`}>
                  <b>{g.title}</b>
                  <span>{g.targets.slice(0, 3).join("、")}など</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
        <section>
          <header className="sec">
            <h2>コラム</h2>
            <Link href="/column/">すべて見る</Link>
          </header>
          <ul className="rows">
            {columns()
              .slice(0, 6)
              .map((c) => (
                <li key={c.slug}>
                  <Link href={`/column/${c.slug}/`}>
                    <b>{c.title}</b>
                  </Link>
                </li>
              ))}
          </ul>
        </section>
      </div>

      <section>
        <header className="sec">
          <h2>よくある質問</h2>
        </header>
        <div className="faq-list">
          {FAQ.map((f) => (
            <details key={f.q}>
              <summary>{f.q}</summary>
              <p>{f.a}</p>
            </details>
          ))}
        </div>
      </section>
      <p className="small">
        立入禁止区域や、管理者が釣りを認めていない場所は紹介しません。くわしくは<Link href="/disclaimer/">免責事項・安全について</Link>をご覧ください。
      </p>
    </div>
  );
}
