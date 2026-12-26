// リールの下巻き量の計算。
// 考え方：糸の号数は断面積にほぼ比例するので「号数 × m」が同じなら、かさも同じとみなす。
// メーカーが公表する糸巻き量から「満タン＝何号・m」を出し、メインの糸が使う割合を引いた残りを下巻きに回す。
// PE とナイロンでは同じ号数でも巻いたときのかさが違うので、糸の種類ごとの糸巻き量を使い分ける。

export type LineKind = "pe" | "nylon" | "fluoro";
export type Cap = { go: number; m: number };
export type Capacity = { pe?: Cap; nylon?: Cap };

/** 満タンの「号・m」の、PE に対するナイロンの比。片方しか分からないときだけ使う（下の公表値の中央あたり） */
export const NYLON_PER_PE = 1.25;
/** フロロは硬いぶんナイロンより入る量が少ない（シマノ セドナの公表値の平均が約0.9） */
export const FLUORO_PER_NYLON = 0.9;

const vol = (c?: Cap) => (c && c.go > 0 && c.m > 0 ? c.go * c.m : 0);

/** その糸だけで満タンにしたときの「号・m」。分からなければ 0 */
export function fullVolume(cap: Capacity, kind: LineKind): number {
  const pe = vol(cap.pe);
  const ny = vol(cap.nylon);
  if (kind === "pe") return pe || ny / NYLON_PER_PE;
  const nylon = ny || pe * NYLON_PER_PE;
  return kind === "fluoro" ? nylon * FLUORO_PER_NYLON : nylon;
}

export type Result =
  | { status: "input" }
  /** メインの糸だけであふれる */
  | { status: "over"; maxMain: number }
  /** ほぼ満タンで下巻きがいらない */
  | { status: "none"; ratio: number }
  | { status: "ok"; ratio: number; backing: number };

export function calcBacking(
  cap: Capacity,
  main: { kind: LineKind; go: number; m: number },
  backing: { kind: LineKind; go: number },
): Result {
  const mainFull = fullVolume(cap, main.kind);
  const backFull = fullVolume(cap, backing.kind);
  if (!mainFull || !backFull || !(main.go > 0) || !(main.m > 0) || !(backing.go > 0)) return { status: "input" };
  const ratio = (main.go * main.m) / mainFull;
  // 公表値は切りのよい数字なので、数%のはみ出しは満タンとして扱う
  if (ratio > 1.03) return { status: "over", maxMain: Math.floor(mainFull / main.go / 5) * 5 };
  if (ratio > 0.95) return { status: "none", ratio: Math.min(ratio, 1) };
  return { status: "ok", ratio, backing: ((1 - ratio) * backFull) / backing.go };
}

/** 切りのよい表示。多く巻きすぎるとトラブルになるので切り捨てる */
export const roundM = (m: number) => (m < 20 ? Math.max(1, Math.floor(m)) : Math.floor(m / 5) * 5);

/** 下巻きのハンドル回数の幅。空に近いスプールは径が小さく、1回転で巻ける長さがカタログ値の7割ほどになるとみた目安 */
export function handleTurns(m: number, cmPerTurn: number): [number, number] | null {
  if (!(m > 0) || !(cmPerTurn > 0)) return null;
  const min = (m * 100) / cmPerTurn;
  const five = (n: number) => Math.max(5, Math.round(n / 5) * 5);
  return [five(min), five(min / 0.7)];
}

export type Preset = { name: string; cap: Required<Capacity> };
const p = (name: string, peGo: number, peM: number, nyGo: number, nyM: number): Preset => ({
  name,
  cap: { pe: { go: peGo, m: peM }, nylon: { go: nyGo, m: nyM } },
});

// メーカー公表値（2026-12-26 確認）。同じ番手でも機種で違うので、画面では必ず「箱の数字」で直せるようにする。
export const MAKERS: { name: string; source: string; url: string; presets: Preset[] }[] = [
  {
    name: "シマノ",
    source: "セドナ",
    url: "https://fish.shimano.com/ja-JP/product/reel/hanyouspinning/a075f00003s9eq8qai.html",
    presets: [
      p("1000", 1, 190, 2, 100),
      p("2500", 1, 320, 2, 170),
      p("C3000", 1, 400, 3, 150),
      p("4000", 1.5, 320, 4, 150),
      p("C5000", 2, 300, 5, 150),
    ],
  },
  {
    name: "ダイワ",
    source: "27イグジスト",
    url: "https://www.daiwa.com/jp/product/qljshsl",
    // ナイロンは lb 表記なので 4lb＝1号 で換算
    presets: [
      p("LT2000S", 0.4, 200, 0.75, 150),
      p("LT2500S", 0.6, 200, 1, 150),
      p("LT3000", 1, 200, 2, 150),
      p("LT4000", 1.5, 200, 3, 150),
      p("LT4000D", 2, 300, 5, 150),
      p("LT5000D-C", 2.5, 300, 6.25, 150),
    ],
  },
];
