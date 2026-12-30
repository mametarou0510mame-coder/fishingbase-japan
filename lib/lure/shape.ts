// ミノーの形。輪郭は長尺動画 cg-lure3 の模型から（頭 u=0 → 尾 u=1）。体積・側面積はこの形から数値で求める。
export type Minnow = {
  L: number; // 全長 mm（リップを除く）
  H: number; // 体高 mm
  B: number; // 体幅 mm
  mass: number; // 重さ g（フック込み）
  cg: number; // 重心の位置（頭から、全長の%）
  low: number; // 重心の低さ（浮心より下、mm）
  lipL: number; // リップの長さ mm（体の外に出ている分）
  lipW: number; // リップの幅 mm
  lipA: number; // リップの角度（0=体の延長へまっすぐ、90=真下）
};

const U = [0, 0.02, 0.05, 0.1, 0.18, 0.26, 0.36, 0.5, 0.65, 0.76, 0.86, 0.95, 0.985, 1];
const TOP = [-0.04, 0.1, 0.18, 0.3, 0.44, 0.53, 0.58, 0.58, 0.54, 0.46, 0.35, 0.21, 0.12, 0.02];
const BOT = [-0.12, -0.24, -0.35, -0.4, -0.41, -0.42, -0.42, -0.42, -0.41, -0.38, -0.31, -0.24, -0.2, -0.08];
const WID = [0.12, 0.4, 0.62, 0.84, 0.98, 1, 1, 0.98, 0.9, 0.78, 0.6, 0.38, 0.26, 0.08];

function curve(t: number[], u: number) {
  let i = 0;
  while (i < U.length - 2 && u > U[i + 1]) i++;
  const f = Math.min(1, Math.max(0, (u - U[i]) / (U[i + 1] - U[i])));
  const h = U[i + 1] - U[i];
  const m = (k: number) =>
    k === 0 ? (t[1] - t[0]) / (U[1] - U[0]) : k === U.length - 1 ? (t[k] - t[k - 1]) / (U[k] - U[k - 1]) : (t[k + 1] - t[k - 1]) / (U[k + 1] - U[k - 1]);
  const a = f * f * (3 - 2 * f);
  return t[i] * (1 - a) + t[i + 1] * a + h * (m(i) * f * (1 - f) * (1 - f) - m(i + 1) * f * f * (1 - f));
}

/** u（頭0〜尾1）での断面：上端・下端・半幅（mm、糸を結ぶ高さが 0 に近い） */
export function section(m: Minnow, u: number) {
  return { top: curve(TOP, u) * m.H, bot: curve(BOT, u) * m.H, half: (Math.max(0.02, curve(WID, u)) * m.B) / 2 };
}

/** 体積(m3)・浮心(頭から m)・側面積(m2) */
export function bodyProps(m: Minnow) {
  const N = 80;
  let vol = 0, mx = 0, side = 0;
  for (let i = 0; i < N; i++) {
    const u = (i + 0.5) / N, s = section(m, u), h = s.top - s.bot;
    const a = (Math.PI / 4) * h * 2 * s.half;
    vol += a; mx += a * u; side += h;
  }
  const dx = m.L / N;
  return { vol: vol * dx * 1e-9, cb: ((mx / vol) * m.L) / 1000, side: side * dx * 1e-6 };
}

type Mesh = { pos: number[]; idx: number[]; uv: number[] };

/** 体の面（mm、頭が +x、上が +y）。すき間のない閉じた形。原点は全長のまん中 */
export function bodyMesh(m: Minnow, nu = 72, nv = 32): Mesh {
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let i = 0; i <= nu; i++) {
    const u = 0.5 - 0.5 * Math.cos((Math.PI * i) / nu), s = section(m, u);
    const c = (s.top + s.bot) / 2, r = (s.top - s.bot) / 2;
    for (let j = 0; j < nv; j++) {
      const a = (2 * Math.PI * j) / nv;
      pos.push((0.5 - u) * m.L, c + r * Math.cos(a), s.half * Math.sin(a));
      uv.push(u, Math.cos(a));
    }
  }
  const v = (i: number, j: number) => i * nv + (j % nv);
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) idx.push(v(i, j), v(i + 1, j), v(i, j + 1), v(i, j + 1), v(i + 1, j), v(i + 1, j + 1));
  for (const [i, flip] of [[0, false], [nu, true]] as const) {
    const s = section(m, i / nu), k = pos.length / 3;
    pos.push((0.5 - i / nu) * m.L, (s.top + s.bot) / 2, 0); uv.push(i / nu, 0);
    for (let j = 0; j < nv; j++) flip ? idx.push(k, v(i, j + 1), v(i, j)) : idx.push(k, v(i, j), v(i, j + 1));
  }
  return { pos, idx, uv };
}

/** リップの付け根（mm、原点は全長のまん中） */
export const lipRoot = (m: Minnow) => ({ x: m.L * 0.47, y: section(m, 0.03).bot * 0.75 });

/** リップ（厚み 1.4mm の板）。閉じた形 */
export function lipMesh(m: Minnow, th = 1.4): Mesh {
  const a = (m.lipA * Math.PI) / 180, r = lipRoot(m), n = 24, k = 10;
  const d = [Math.cos(a), -Math.sin(a)], nn = [Math.sin(a), Math.cos(a)];
  const pos: number[] = [], uv: number[] = [], idx: number[] = [];
  const back = Math.min(5, m.L * 0.05); // 体に差しこむ分
  for (const s of [1, -1]) for (let i = 0; i <= n; i++) {
    const f = i / n, q = -back + f * (m.lipL + back), e = Math.max(0, (f - 0.6) / 0.4);
    const w = (m.lipW / 2) * (0.62 + 0.38 * Math.min(1, f / 0.5)) * Math.sqrt(Math.max(0.03, 1 - e * e));
    for (let j = 0; j <= k; j++) {
      const z = (2 * j) / k - 1;
      pos.push(r.x + d[0] * q + (nn[0] * s * th) / 2, r.y + d[1] * q + (nn[1] * s * th) / 2, z * w); uv.push(f, z);
    }
  }
  const v = (s: number, i: number, j: number) => s * (n + 1) * (k + 1) + i * (k + 1) + j;
  const quad = (p: number, q: number, x: number, y: number) => idx.push(p, q, x, p, x, y);
  for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) {
    quad(v(0, i, j), v(0, i, j + 1), v(0, i + 1, j + 1), v(0, i + 1, j));
    quad(v(1, i, j), v(1, i + 1, j), v(1, i + 1, j + 1), v(1, i, j + 1));
  }
  for (let i = 0; i < n; i++) { quad(v(0, i, 0), v(0, i + 1, 0), v(1, i + 1, 0), v(1, i, 0)); quad(v(0, i, k), v(1, i, k), v(1, i + 1, k), v(0, i + 1, k)); }
  for (let j = 0; j < k; j++) { quad(v(0, 0, j), v(1, 0, j), v(1, 0, j + 1), v(0, 0, j + 1)); quad(v(0, n, j), v(0, n, j + 1), v(1, n, j + 1), v(1, n, j)); }
  return { pos, idx, uv };
}

/** STL（バイナリ、mm）。体とリップの2つの立体が重なった形。画面にはまだ出していない（3Dデータ出力の準備） */
export function toSTL(m: Minnow): ArrayBuffer {
  const parts = [bodyMesh(m), lipMesh(m)], n = parts.reduce((s, p) => s + p.idx.length / 3, 0);
  const dv = new DataView(new ArrayBuffer(84 + n * 50));
  dv.setUint32(80, n, true);
  let o = 84;
  for (const p of parts) for (let i = 0; i < p.idx.length; i += 3) {
    o += 12; // 法線は 0（読む側が計算する）
    for (let k = 0; k < 3; k++) for (let c = 0; c < 3; c++) { dv.setFloat32(o, p.pos[p.idx[i + k] * 3 + c], true); o += 4; }
    o += 2;
  }
  return dv.buffer;
}
