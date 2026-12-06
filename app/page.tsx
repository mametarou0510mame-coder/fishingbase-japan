import Link from "next/link";
import JiaiRanking from "@/app/components/JiaiRanking";
import ThisMonthLink from "@/app/components/ThisMonthLink";
import { buildJiai } from "@/lib/jiaiBuild";
import HOT from "@/content/hot-notes.json";
import { AREAS } from "@/lib/areas";
import { summarize } from "@/lib/catches";
import SocialFollow from "@/app/components/SocialFollow";
import { columns } from "@/lib/columns";
import { guides, type Guide } from "@/lib/guides";
import { SITE } from "@/lib/site";
import { publishedSpots } from "@/lib/spots";

const FAQ: { q: string; a: string }[] = [
  { q: "ツレドキはどんなサイトですか？", a: "大阪湾・神戸・明石・和歌山など関西を中心に、東京湾や北海道・九州など全国の釣り場ごとに、最近の釣果、潮の動き、時間ごとの天気と風、料金やルールを1ページにまとめた無料の釣り情報サイトです。全国約240地点のタイドグラフ（実測潮位つき）も見られます。" },
  { q: "「今日のねらい目」はどうやって決めていますか？", a: "気象庁の潮位表から潮がよく動く時間を、日の出・日の入りの時刻から朝夕のまずめを求め、釣り場の営業時間と風の予報を組み合わせて計算した目安です。" },
  { q: "釣果情報はどこから集めていますか？", a: "海釣り施設・渡船・釣具店が公開している釣果を毎日集計しています。各釣り場のページに出典のリンクを載せています。" },
  { q: "初心者におすすめの釣り場はどこですか？", a: "手すり・トイレ・レンタル竿がある海釣り施設が安心です。「条件で釣り場を探す」でレンタル竿ありの釣り場を絞り込めます。釣り方は「釣り方ガイド」で動画つきで紹介しています。" },
  { q: "利用に料金はかかりますか？", a: "無料でご利用いただけます。サイトは広告（アフィリエイト）の収益で運営しています。" },
  { q: "立入禁止の場所も載っていますか？", a: "載せていません。立入禁止区域や、管理者が釣りを認めていない場所は紹介しない方針です。現地の掲示やルールも必ずご確認ください。" },
];

export default function Home() {
  const spotCount = publishedSpots().length;
  const jiai = buildJiai();
  const gs = guides();
  const picks = ["sabiki", "choinage", "anazuri", "shore-jigging", "eging", "ajing"].map((k) => gs.find((g) => g.slug === k)).filter((g): g is Guide => !!g);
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
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      <section className="hero">
        <h1><span className="nb">今日はどこで、</span><span className="nb">何時に釣る？</span></h1>
        <p>
          全国の海釣り施設・釣り場{spotCount}か所（関西を中心に、北海道から九州まで）の、最近の釣果、潮がよく動く時間、時間ごとの天気・風、料金とルールを1ページずつにまとめています。
        </p>
        <p>
          <Link className="app-cta" href="/app/">📱 地図で釣り場を選ぶ（アプリ版）</Link>
        </p>
      </section>

      {HOT.until >= jiai.dates[0] && (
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
      <JiaiRanking dates={jiai.dates} spots={jiai.spots} />

      <h2>探す</h2>
      <ul className="quick-links">
        <li><Link href="/start/">はじめての釣り 1回目プラン</Link></li>
        <li><Link href="/kansai/area/">エリア別：最近釣れている魚</Link></li>
        <li><Link href="/kansai/">条件で釣り場を探す</Link></li>
        <li><Link href="/map/">地図から釣り場を探す</Link></li>
        <li><Link href="/tide/">全国のタイドグラフ（いまの潮・実測潮位）</Link></li>
        <li><Link href="/news/">釣り場の更新情報（休園・ルール変更）</Link></li>
        <li><ThisMonthLink /></li>
        <li><Link href="/species/">魚種から探す</Link></li>
        <li><Link href="/safety/fish/">危険な魚ガイド</Link></li>
      </ul>

      <h2>はじめての人へ：釣り方ガイド</h2>
      <div className="cards">
        {picks.map((g) => (
          <Link key={g.slug} href={`/guide/${g.slug}/`} className="card card-link">
            <h3>{g.title}</h3>
            <p>{g.sub}。{g.targets.slice(0, 3).join("、")}など</p>
          </Link>
        ))}
      </div>
      <p>
        <Link href="/guide/">釣り方ガイドをすべて見る（全{gs.length}本・動画つき）</Link>
      </p>

      <h2>釣り人の疑問に答えるコラム</h2>
      <ul>
        {columns()
          .slice(0, 5)
          .map((c) => (
            <li key={c.slug}>
              <Link href={`/column/${c.slug}/`}>{c.title}</Link>
            </li>
          ))}
      </ul>
      <p>
        <Link href="/column/">コラムをすべて見る</Link>
      </p>

      <div className="card aq-promo">
        <h3>
          <Link href="/gyotaku/">魚拓・釣果記録</Link>：釣った魚の写真から、デジタル魚拓を無料で
        </h3>
        <p>釣果を記録して、墨の魚拓・写真の魚拓を作れます。Instagram・X に合う形で保存・共有できます（ログイン不要）。</p>
      </div>

      <h2>エリア</h2>
      <div className="cards">
        {AREAS.map((a) => {
          const top = summarize(a.spots).list.slice(0, 3);
          return (
            <Link key={a.slug} href={`/kansai/area/${a.slug}/`} className="card card-link">
              <h3>{a.name}</h3>
              <p>{a.region}</p>
              {top.length > 0 && <p>最近：{top.map((t) => t.species.replace(/（.*）/, "")).join("、")}</p>}
            </Link>
          );
        })}
      </div>

      <h2>このサイトでわかること</h2>
      <div className="cards">
        <div className="card">
          <h3>最近釣れている魚</h3>
          <p>海釣り施設・渡船が公開している釣果を毎日集計し、エリア・釣り場ごとに表示します。</p>
        </div>
        <div className="card">
          <h3>タイドグラフと潮の動き</h3>
          <p>気象庁の潮位表をもとに、満潮・干潮、潮がよく動く時間、日の出・日の入を表示します。</p>
        </div>
        <div className="card">
          <h3>天気・風・波</h3>
          <p>気象庁の予報を1日3回取り込み、3時間ごとの天気・風・気温と波を表示します。</p>
        </div>
        <div className="card">
          <h3>料金・ルール</h3>
          <p>料金・営業時間・禁止事項を、確認日と出典つきで掲載しています。</p>
        </div>
      </div>

      <h2>ツレドキだけの機能</h2>
      <div className="cards">
        <Link href="/gyotaku/" className="card card-link">
          <h3>デジタル魚拓・釣果記録</h3>
          <p>釣った魚の写真から、和紙に写したような魚拓を作れます。墨・写真の2種類、全長の目盛りと日付・釣り場入り。画像で保存・共有できます。</p>
        </Link>
        <Link href="/" className="card card-link">
          <h3>今日・週末のねらい目ランキング</h3>
          <p>潮の動き・朝夕のまずめ・営業時間・風の予報から、全国の釣り場の釣れそうな時間を計算して比べられます。</p>
        </Link>
        <Link href="/map/" className="card card-link">
          <h3>地図・はじめての1回プラン</h3>
          <p>地図から釣り場を探したり、はじめての人向けに場所・道具・時間・持ち物を1ページで確認できます。</p>
        </Link>
      </div>

      <div className="notice">
        当サイトは立入禁止区域や、管理者が釣りを認めていない場所は紹介しません。
        詳しくは<Link href="/disclaimer/">免責事項・安全について</Link>をご覧ください。
      </div>

      <h2>よくある質問</h2>
      <dl className="faq">
        {FAQ.map((f) => (
          <div key={f.q}>
            <dt>{f.q}</dt>
            <dd>{f.a}</dd>
          </div>
        ))}
      </dl>
    </>
  );
}
