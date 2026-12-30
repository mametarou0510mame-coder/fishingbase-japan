// 「ツール」の台帳。トップの枠・/tools/ の一覧に出る。
// ready: false のあいだは「準備中」と出し、リンクにしない。ページを公開したら true にする。
export type Tool = { href: string; name: string; text: string; icon: "lure" | "reel" | "weight" | "tide" | "print" | "map" | "plan"; ready: boolean };

export const TOOLS: Tool[] = [
  { href: "/tools/lure/", name: "ルアーの泳ぎシミュレーター", text: "試作版。ミノーの形・重さ・糸・風・潮から、泳ぐ層と泳ぎ方を推定して3Dで見せます", icon: "lure", ready: true },
  { href: "/tools/reel/", name: "下巻き量の計算", text: "リールと糸を選ぶだけで、下巻きの長さとハンドルの回数がわかる", icon: "reel", ready: true },
  { href: "/tools/weight/", name: "ジグ・オモリの重さ", text: "水深と潮を選ぶだけで、底が取れる重さと着底までの秒数がわかる", icon: "weight", ready: true },
  { href: "/tide/", name: "全国のタイドグラフ", text: "約240地点の潮と、気象庁の実測潮位", icon: "tide", ready: true },
  { href: "/gyotaku/", name: "デジタル魚拓・釣果記録", text: "釣った魚の写真から魚拓を作って保存", icon: "print", ready: true },
  { href: "/app/", name: "地図で選ぶ", text: "地図から釣り場の潮・風・釣り方を見る", icon: "map", ready: true },
  { href: "/start/", name: "はじめての1回プラン", text: "場所・道具・時間・持ち物を1ページで", icon: "plan", ready: true },
];
