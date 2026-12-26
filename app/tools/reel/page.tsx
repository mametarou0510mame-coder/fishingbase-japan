import type { Metadata } from "next";
import Link from "next/link";
import { MAKERS } from "@/lib/reelCalc";
import ReelCalc from "./ReelCalc";

export const metadata: Metadata = {
  title: "リールの下巻き量 計算（PE・ナイロン対応）",
  description:
    "リールの番手と巻きたい糸を選ぶだけで、下巻きに必要な糸の長さとハンドルを回す回数の目安がわかる無料の計算ツール。箱に書いてある糸巻き量を入れれば、どのメーカーのリールでも使えます。",
  alternates: { canonical: "/tools/reel/" },
};

const FAQ = [
  {
    q: "下巻きの糸は何を使えばいい？",
    a: "余っているナイロンで十分です。太すぎる糸は段差ができて、上に巻いた糸が食い込みやすくなります。メインの糸に近い、細めのものが向いています。",
  },
  {
    q: "ぴったりになりません",
    a: "糸の実際の太さは銘柄で違い、巻く強さでもかさが変わるので、計算は目安です。スプールのふちから1〜2mm下で止めるのが基本です。あふれるより、少し足りないくらいがトラブルになりにくいです。",
  },
  {
    q: "計算なしで正確に巻く方法は？",
    a: "先にメインの糸を巻き、つないだ下糸をふちの1〜2mm下まで巻きます。そのあと空のボビンに移し、もう1つのボビンへ移しかえてから、リールに戻します。これで下糸が内側になり、ぴったりの量になります。手間はかかりますが確実です。",
  },
];

export default function ShitamakiPage() {
  return (
    <>
      <h1>リールの下巻き量 計算</h1>
      <p className="lead">リールと糸を選ぶと、下巻きの長さがすぐ出ます。</p>
      <ReelCalc />

      <h2>よくある質問</h2>
      <dl className="faq">
        {FAQ.map((f) => (
          <div key={f.q}>
            <dt>{f.q}</dt>
            <dd>{f.a}</dd>
          </div>
        ))}
      </dl>

      <h2>計算のしかた</h2>
      <p>
        糸の号数は、断面積にほぼ比例します。そこで「号数×長さ」を糸のかさとみなし、メーカーが公表している糸巻き量から、メインの糸が使う分を引いた残りを下巻きの長さに直しています。
        PEとナイロンは同じ号数でも巻いたときのかさが違うため、それぞれの糸巻き量を使い分けています。
      </p>
      <p className="small">
        番手の糸巻き量は、
        {MAKERS.map((m, i) => (
          <span key={m.name}>
            {i > 0 && "と"}
            <a href={m.url} target="_blank" rel="noopener">
              {m.name}「{m.source}」
            </a>
          </span>
        ))}
        の公表値です（2026年12月に確認）。同じ番手でも機種によって違います。ダイワのナイロンは4lbを1号として換算しています。
      </p>
      <p className="small">
        <Link href="/gear/">道具のページへ →</Link>
      </p>
    </>
  );
}
