// ジグ・オモリの重さの計算（真下に落とす釣り）。
// 糸は潮に押されて斜めになる。海底でジグが止まっているとして、下から上へ糸の傾きを積み上げる：
//   傾き θ（真下が0°）の糸が 1m あたり受ける横の力 = k・cos²θ、糸の張り T はほぼ一定
//   → 水面での傾き = atan(sinh(k×水深/T + 海底での値))
// 沈む時間は、重さと水の抵抗、出ていく糸のこすれがつり合う速さを、深さ方向に足し合わせる。

export type Lure = "lead" | "tg" | "tairaba" | "sinker";

const SEA = 1025; // 海水の密度 kg/m³
const G = 9.8;
const NU = 1.05e-6; // 海水の動粘度 m²/s（20℃前後）
const PE1_M = 0.000171; // PE1号の太さの目安 m

/** speed40：糸の抵抗がないとき、40g が沈む速さ m/s（公開されている目安から決めた推定値） */
export const LURES: Record<Lure, { name: string; density: number; speed40: number }> = {
  lead: { name: "鉛ジグ", density: 11300, speed40: 1.2 },
  tg: { name: "TGジグ", density: 17000, speed40: 1.45 },
  tairaba: { name: "タイラバ", density: 11300, speed40: 1.3 },
  sinker: { name: "オモリ", density: 11300, speed40: 1.6 },
};

/** 潮の効き方＝糸と水の速さの差 m/s。目安の表（水深40mで60g、100mで120〜150gなど）に合うように選んだ */
export const CURRENTS = [
  { name: "ゆるい", ms: 0.18 },
  { name: "ふつう", ms: 0.25 },
  { name: "速い", ms: 0.33 },
  { name: "とても速い", ms: 0.45 },
];

/** 糸がこれより寝たら軽すぎとみなす（45度） */
export const MAX_ANGLE = 45;

const GRAMS = [5, 7, 10, 15, 20, 30, 40, 60, 80, 100, 120, 150, 180, 200, 250, 300, 350, 400, 500, 600];
const GOU = [2, 3, 5, 8, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 120, 150];
export const G_PER_GOU = 3.75;

export const weights = (lure: Lure) => (lure === "sinker" ? GOU.map((n) => n * G_PER_GOU) : GRAMS);
export const weightLabel = (lure: Lure, g: number) => (lure === "sinker" ? `${Math.round(g / G_PER_GOU)}号` : `${g}g`);

export type Water = { depth: number; pe: number; current: number };

const lineD = (pe: number) => PE1_M * Math.sqrt(pe);
const inWater = (lure: Lure, g: number) => (g / 1000) * G * (1 - SEA / LURES[lure].density);
/** 抵抗係数×面積。40g の沈む速さから逆算し、重さの 2/3 乗で広げる */
const cdA = (lure: Lure, g: number) => ((2 * inWater(lure, 40)) / (SEA * LURES[lure].speed40 ** 2)) * (g / 40) ** (2 / 3);

/** 糸の形。angle：水面での傾き（度）、line：出ている糸の長さ、points：海底から水面までの [横, 高さ] */
export function lineShape(lure: Lure, g: number, w: Water) {
  const d = lineD(w.pe);
  const re = (w.current * d) / NU;
  const k = 0.5 * SEA * (1 + 10 * re ** (-2 / 3)) * d * w.current ** 2; // 細い円柱の抵抗
  const weight = inWater(lure, g);
  const side = 0.5 * SEA * 2 * cdA(lure, g) * w.current ** 2; // 横から見ると正面より広い
  const T = Math.hypot(weight, side);
  const u0 = Math.asinh(side / weight);
  const u = (z: number) => u0 + (k * z) / T;
  const x = (z: number) => (T / k) * (Math.cosh(u(z)) - Math.cosh(u0));
  return {
    angle: (Math.atan(Math.sinh(u(w.depth))) * 180) / Math.PI,
    line: (T / k) * (Math.sinh(u(w.depth)) - Math.sinh(u0)),
    points: Array.from({ length: 13 }, (_, i) => (w.depth * i) / 12).map((z) => [x(z), z] as const),
  };
}

/** 着底までの秒数（糸がまったく止まらずに出たとき） */
export function sinkSeconds(lure: Lure, g: number, w: Water): number {
  const weight = inWater(lure, g);
  const rub = 0.01 * Math.PI * lineD(w.pe); // 糸の表面のこすれ
  const n = 40;
  let t = 0;
  for (let i = 0; i < n; i++) {
    const z = ((i + 0.5) * w.depth) / n;
    t += w.depth / n / Math.sqrt((2 * weight) / (SEA * (cdA(lure, g) + rub * z)));
  }
  return t;
}

/** 糸の傾きが 45 度までにおさまる、いちばん軽い重さ。売っている重さでは無理なら null */
export const recommend = (lure: Lure, w: Water): number | null =>
  weights(lure).find((g) => lineShape(lure, g, w).angle <= MAX_ANGLE) ?? null;
