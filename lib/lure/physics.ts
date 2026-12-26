// ミノーの泳ぎとレンジの推定。画面に依存しない計算だけを置く。
//
// レンジ：リップと体が受ける水の力・浮力・重さのつり合いから、糸を引く力と向きを求め、
//   糸（リーダー→PE）が水と風から受ける力をルアー側から竿先まで積分して、出ている糸の長さに合う深さを探す。
// 泳ぎ：尾を振る動き（ヨー）と体の傾き（ロール）の運動方程式を時間で解く。
//   リップが「揺れを育てる力」、体が「揺れを抑える力」を出し、つり合った所で振れ幅が決まる。
//
// 揺れの係数は、112mm のミノーを使った回流水槽の実験（数理解析研究所講究録 1900 巻 105-109、1940 巻 90-94）の図に合わせた。
import { bodyProps, type Minnow } from "./shape.ts";

export type Env = {
  speed: number; // 巻く速さ m/s
  cast: number; // 投げた距離 m
  tip: number; // 竿先の高さ（水面から m）
  pe: number; // PE 号
  leader: number; // リーダー 号
  leaderLen: number; // リーダーの長さ m
  leaderMat: "fluoro" | "nylon";
  current: number; // 潮の速さ m/s
  currentDir: number; // 0=沖から手前へ流れる（追い潮）, 90=横, 180=手前から沖へ（逆潮）
  wind: number; // 風速 m/s
  windDir: number; // 0=向かい風（沖から手前）, 90=横, 180=追い風
  depth: number; // 水深 m
};

export const CAL = {
  // 深さ：市販ミノーの公表レンジと泳ぐ角度に合わせた
  lip: 0.95, // リップの力の倍率
  steep: 0.8, // 立ったリップほど下へ引く力が減る分
  lift: 0.35, // 頭下がりの体が受ける下向きの力
  body: 0.5, // 体の抵抗係数（回流水槽の抗力に合わせた）
  hook: 0.00018, // フックの抵抗（面積×係数、120mm・2本のとき）【推定】
  // 揺れ：回流水槽の往復数・振れ幅と、水中映像での2つのミノーの往復数の比に合わせた
  stiff: 0.5, // 糸の張りと体の流れが揺れを引きもどす強さ
  lipK: 6, // リップの板が揺れを引きもどす強さ
  still: 1, // 重心の低さが揺れを引きもどす強さ
  gallop: 7.5, // リップが揺れを育てる強さ
  damp: 0.4, // 体が揺れを抑える強さ
  limit: 0.5, // リップの力が頭打ちになる横の速さ（引く速さとの比）
  roll: 1.6, // 尾の振りが体を傾ける強さ
};

const RHO = 1025, NU = 1.1e-6, G = 9.81, RHO_A = 1.2;

/** 号 → 直径 m。PE は 1号 0.171mm、ナイロン・フロロは 1号 0.165mm。どちらも太さは号数の平方根に比例 */
export const peDia = (go: number) => (0.171 * Math.sqrt(go)) / 1000;
export const leaderDia = (go: number) => (0.165 * Math.sqrt(go)) / 1000;

/** 小さな板（縦横比 1 くらい）が迎え角 a で受ける力の係数。90度で 1.17 */
const plateCn = (a: number) => { const s = Math.sin(Math.max(0, a)); return s / (0.55 + 0.305 * s); };

/** 速さ V で引いたときの姿勢と力（前＝進む向き） */
export function trim(m: Minnow, V: number, bare = false) {
  const hooks = bare ? 0 : CAL.hook * (m.L / 120) ** 2;
  const b = bodyProps(m), L = m.L / 1000, H = m.H / 1000, B = m.B / 1000, W = (m.mass / 1000) * G;
  const S = ((m.lipL * m.lipW) / 1e6) * 0.88, vlip = S * 0.0014;
  const buoy = RHO * (b.vol + vlip) * G, q = 0.5 * RHO * V * V, front = (Math.PI / 4) * H * B;
  const A = (m.lipA * Math.PI) / 180, lc = m.lipL / 1000 / 2;
  // 位置は糸を結ぶ点から（x 前、z 上）
  const lx = 0.0 + Math.cos(A) * lc, lz = -0.2 * H - Math.sin(A) * lc;
  const xg = -(m.cg / 100) * L, xb = -b.cb, xn = -0.5 * L, zg = -0.08 * H - m.low / 1000, zb = -0.08 * H;
  const solve = (p: number) => { // p = 前傾（rad）
    const a = A + p, N = q * S * plateCn(a) * CAL.lip;
    const lD = N * Math.sin(a), lL = N * Math.cos(a) * (1 - CAL.steep * Math.sin(a) ** 2);
    const nb = q * (CAL.lift * (Math.PI / 2) * H * H * Math.sin(p) * Math.cos(p) + 1.1 * B * L * 0.8 * Math.sin(p) * Math.abs(Math.sin(p)));
    const D = lD + q * front * CAL.body + q * hooks + nb * Math.sin(p); // 体＋フックの抵抗【推定】
    const Dn = lL + nb * Math.cos(p);
    const c = Math.cos(p), s = Math.sin(p);
    const R = (x: number, z: number) => [x * c + z * s, -x * s + z * c]; // 前傾の分だけ回す
    const [lX, lZ] = R(lx, lz), [gX] = R(xg, zg), [bX] = R(xb, zb), [nX] = R(xn, 0);
    const M = lX * -lL - lZ * -lD + gX * -W + bX * buoy + nX * -nb * c - 0; // 頭上げが +
    return { M, D, Dn, S, buoy, W };
  };
  let lo = -0.5, hi = 1.3;
  for (let i = 0; i < 40; i++) { const mid = (lo + hi) / 2; solve(mid).M < 0 ? (lo = mid) : (hi = mid); }
  const p = (lo + hi) / 2, r = solve(p);
  return { pitch: p, drag: r.D, down: r.Dn, net: r.buoy - r.W, lipS: S, vol: b.vol + vlip, side: b.side };
}

/** ルアーに対する水の速さ。追い潮だと遅く、逆潮だと速い */
export function waterSpeed(e: Env) {
  const a = (e.currentDir * Math.PI) / 180;
  const x = e.speed - e.current * Math.cos(a), y = e.current * Math.sin(a);
  return x <= 0 ? 0 : Math.hypot(x, y);
}

type Line = { len: number; tip: number; pts: [number, number][] };

/** ルアーから竿先まで糸をたどる。depth=ルアーの深さ、T=(前,横,上) にルアーを引く力。戻り値 len は要る糸の長さ */
function traceLine(e: Env, V: number, T0: [number, number, number], depth: number, max: number, keep = false): Line {
  let [tx, ty, tz] = T0, x = 0, y = 0, z = -depth, s = 0;
  const pts: [number, number][] = keep ? [[0, z]] : [];
  const dl = leaderDia(e.leader), dp = peDia(e.pe), wl = e.leaderMat === "fluoro" ? 1780 : 1140;
  const wa = (e.windDir * Math.PI) / 180, wx = e.wind * Math.cos(wa), wy = e.wind * Math.sin(wa);
  while (z < e.tip && s < max * 1.5) {
    const T = Math.hypot(tx, ty, tz) || 1e-9, ux = tx / T, uy = ty / T, uz = tz / T;
    const inL = s < e.leaderLen, d = inL ? dl : dp, rl = inL ? wl : 970, air = z >= 0;
    let ds = Math.min(0.5, air ? 0.5 : Math.max(0.05, 0.012 * max));
    if (uz > 0) { const g = z < 0 ? -z : e.tip - z; ds = Math.min(ds, Math.max(0.002, g / uz)); }
    // 糸に当たる水（または風）
    const fx = air ? wx - 0 : -V, fy = air ? wy : 0, rho = air ? RHO_A : RHO, nu = air ? 1.5e-5 : NU;
    const ft = fx * ux + fy * uy, nx = fx - ft * ux, ny = fy - ft * uy, nz = -ft * uz, vn = Math.hypot(nx, ny, nz);
    const Cn = 1 + 10 * Math.pow(Math.max(0.5, (vn * d) / nu), -2 / 3), kn = 0.5 * rho * Math.min(Cn, 12) * d * vn, kt = 0.5 * rho * 0.011 * Math.PI * d * Math.abs(ft) * ft;
    const w = (Math.PI / 4) * d * d * G * ((air ? 0 : RHO) - rl);
    tx -= (kn * nx + kt * ux) * ds; ty -= (kn * ny + kt * uy) * ds; tz -= (kn * nz + kt * uz + w) * ds;
    x += ux * ds; y += uy * ds; z += uz * ds; s += ds;
    if (z > -1e-4 && z < 0) z = 0;
    if (keep) pts.push([x, z]);
    if (tz < 0 && !air && z < -0.001) return { len: Infinity, tip: T, pts };
  }
  return { len: z >= e.tip - 1e-6 ? s : Infinity, tip: Math.hypot(tx, ty, tz), pts };
}

export type TrackPt = { t: number; x: number; z: number; tension: number; bottom: boolean; line?: [number, number][] };

/** 着水から足もとまで。x=竿先からの水平の距離, z=深さ（下が +） */
export function retrieve(m: Minnow, e: Env, keepLine = false): TrackPt[] {
  const V = waterSpeed(e), f = trim(m, Math.max(0.05, V)), out: TrackPt[] = [];
  let len = Math.hypot(e.cast, e.tip) + 0.02 * e.cast, z = 0.02, t = 0;
  const pull = (g: number): [number, number, number] => [f.drag * Math.cos(g) + f.down * Math.sin(g), 0, f.down * Math.cos(g) - f.drag * Math.sin(g) - f.net];
  const dt = Math.min(0.4, Math.max(0.1, e.cast / Math.max(0.1, e.speed) / 160));
  while (len > e.tip + z + 1.2 && t < 400) {
    let lo = -1.1, hi = 0.9; // 進む向き（下が +）
    for (let i = 0; i < 16; i++) { const g = (lo + hi) / 2, T = pull(g); T[2] > 0 && traceLine(e, V, T, z, len).len < len ? (lo = g) : (hi = g); }
    const g = V > 0 ? (lo + hi) / 2 : 0, T = pull(g), l = traceLine(e, V, T, z, len, keepLine);
    const bottom = z >= e.depth - 0.005;
    out.push({ t, x: Math.sqrt(Math.max(0, len * len - (e.tip + z) ** 2)), z, tension: Number.isFinite(l.tip) ? l.tip : 0, bottom, line: keepLine ? l.pts : undefined });
    z = Math.min(e.depth, Math.max(0.02, z + V * Math.sin(g) * dt));
    len -= Math.max(0.05, e.speed) * dt; t += dt;
  }
  return out;
}

/** ヨーとロールの運動。1歩ずつ進める（画面の 3D もこれで動かす） */
export function swimmer(m: Minnow, V: number) {
  const f = trim(m, Math.max(0.05, V)), L = m.L / 1000, H = m.H / 1000, B = m.B / 1000, M = m.mass / 1000;
  const T = Math.hypot(f.drag, f.down - f.net), A = (m.lipA * Math.PI) / 180, xg = (m.cg / 100) * L;
  const spread = (0.8 * L * L) / 12, Mlat = 0.85 * RHO * (Math.PI / 4) * H * H * L; // 体が横に押しのける水の重さ
  const I = M * spread + Mlat * (spread + (0.5 * L - xg) ** 2 * 0.5);
  const xl = xg + (Math.cos(A) * m.lipL) / 2000, zl = 0.25 * H + (Math.sin(A) * m.lipL) / 2000, xt = 0.92 * L - xg;
  const lift = 0.7 * RHO * (Math.PI / 4) * H * H;
  // ロール：重心の低さが起こす力、体とリップの板が抑える力
  const Ir = (M * (H * H + B * B)) / 16 + 0.12 * RHO * Math.PI * (H / 2) ** 4 * L + RHO * (Math.PI / 8) * (m.lipW / 1000) ** 2 * (m.lipL / 1000) * zl * zl;
  const kr = M * G * (m.low / 1000), cr = 0.5 * RHO * V * (f.lipS * 1.3 * zl * zl + (f.side * H * H) / 14) + 2 * 0.12 * Math.sqrt(kr * Ir);
  // ヨー：糸の張り＋尾の向き直し − 細長い体が横を向こうとする力
  const k0 = Math.max(0.15 * T * xg, T * xg + lift * V * V * xt - 0.2 * Mlat * V * V);
  const k = CAL.stiff * k0 + CAL.still * I * (kr / Ir) + CAL.lipK * 0.5 * RHO * V * V * f.lipS * xl;
  const a = A + f.pitch, grow = 0.5 * RHO * V * f.lipS * CAL.gallop * (0.35 + 0.65 * Math.sin(a)) * xl * xl;
  const c1 = lift * V * xt * xt * CAL.damp, c2 = 0.5 * RHO * 1.2 * H * (xg ** 4 + (L - xg) ** 4) / 4 * 0.6;
  const drive = 0.5 * RHO * V * V * f.lipS * plateCn(a) * zl * 1.6 * CAL.roll;
  const cq = 0.5 * RHO * 1.2 * (f.lipS * zl ** 3 * 2 + f.side * H ** 3 * 0.06);
  const st = { yaw: 0.05, roll: 0, r: 0, p: 0 };
  const step = (dt: number) => {
    const n = Math.max(1, Math.ceil(dt / 0.0005)), h = dt / n;
    for (let i = 0; i < n; i++) {
      const ar = (-k * Math.sin(st.yaw) + (grow * (1 - Math.min(1.5, ((xl * st.r) / (CAL.limit * V)) ** 2)) - c1) * st.r - c2 * st.r * Math.abs(st.r)) / I;
      const ap = (-kr * Math.sin(st.roll) - cr * st.p - cq * st.p * Math.abs(st.p) + drive * Math.sin(st.yaw) * Math.cos(st.roll)) / Ir;
      st.r += ar * h; st.p += ap * h; st.yaw += st.r * h; st.roll += st.p * h;
    }
    return st;
  };
  return { st, step, pitch: f.pitch };
}

/** 糸を len だけ出して引き続けたときの、つり合いの深さ（トローリングの資料と見くらべる用） */
export function steadyDepth(m: Minnow, e: Env, len: number) {
  const V = waterSpeed(e), f = trim(m, V), T: [number, number, number] = [f.drag, 0, f.down - f.net];
  let lo = 0.01, hi = len;
  for (let i = 0; i < 30; i++) { const d = (lo + hi) / 2; T[2] > 0 && traceLine(e, V, T, d, len).len < len ? (lo = d) : (hi = d); }
  return lo;
}

export type Swim = { hz: number; yaw: number; roll: number; pitch: number; ratio: number; tumble: boolean };

/** 泳ぎが落ちついたあとの、1秒あたりの往復と振れ幅（片側・度） */
export function swim(m: Minnow, V: number): Swim {
  const s = swimmer(m, V);
  if (V < 0.05) return { hz: 0, yaw: 0, roll: 0, pitch: (s.pitch * 180) / Math.PI, ratio: 1, tumble: false };
  for (let i = 0; i < 3000; i++) s.step(0.001);
  let up = 0, first = 0, last = 0, y = 0, r = 0, prev = s.st.yaw;
  for (let i = 1; i <= 4000; i++) {
    s.step(0.001); const v = s.st.yaw;
    if (prev < 0 && v >= 0) { if (!up) first = i; last = i; up++; }
    prev = v; y = Math.max(y, Math.abs(v)); r = Math.max(r, Math.abs(s.st.roll));
  }
  const deg = 180 / Math.PI, live = y * deg > 0.8;
  return { hz: live && up > 1 ? (up - 1) / ((last - first) / 1000) : 0, yaw: live ? y * deg : 0, roll: live ? Math.min(180, r * deg) : 0, pitch: s.pitch * deg, ratio: r / Math.max(1e-6, y), tumble: live && r * deg > 90 };
}

/** 糸をゆるめて止めたときの上下の速さ m/s（浮くが +）。重心と浮心のずれで体が傾く分も入れる */
export function drift(m: Minnow) {
  const f = trim(m, 0.05), b = bodyProps(m), L = m.L / 1000;
  const tilt = Math.atan2(Math.abs(b.cb - (m.cg / 100) * L), m.low / 1000), c = Math.cos(tilt), s = Math.sin(tilt);
  const cda = 1.1 * L * (m.B / 1000) * 0.8 * c ** 3 + 0.4 * (Math.PI / 4) * (m.H * m.B * 1e-6) * s ** 3 + CAL.hook;
  return Math.sign(f.net) * Math.sqrt((2 * Math.abs(f.net)) / (RHO * cda));
}

export type Result = { track: TrackPt[]; max: number; lo: number; hi: number; swim: Swim; drift: number; V: number; tension: number; bottom: boolean };

export function simulate(m: Minnow, e: Env): Result {
  const track = retrieve(m, e), V = waterSpeed(e), zs = track.map((p) => p.z).sort((a, b) => a - b);
  const at = (q: number) => zs[Math.min(zs.length - 1, Math.floor(q * zs.length))] ?? 0;
  const ts = track.map((p) => p.tension).sort((a, b) => a - b);
  return { track, max: zs[zs.length - 1] ?? 0, lo: at(0.25), hi: at(0.9), swim: swim(m, V), drift: drift(m), V, tension: ts[ts.length >> 1] ?? 0, bottom: track.some((p) => p.bottom) };
}

export const PRESETS: { id: string; name: string; note: string; m: Minnow }[] = [
  { id: "std", name: "標準", note: "125mm", m: { L: 125, H: 17, B: 13.5, mass: 14.5, cg: 42, low: 2.5, lipL: 11, lipW: 13, lipA: 50 } },
  { id: "shallow", name: "シャロー", note: "120mm", m: { L: 120, H: 17, B: 14, mass: 15, cg: 43, low: 2.5, lipL: 9, lipW: 12, lipA: 64 } },
  { id: "deep", name: "ディープ", note: "110mm", m: { L: 110, H: 20, B: 16, mass: 22.5, cg: 42, low: 3, lipL: 25, lipW: 18, lipA: 22 } },
  { id: "small", name: "小型", note: "73mm", m: { L: 73, H: 14.5, B: 11.5, mass: 9.3, cg: 44, low: 2, lipL: 10, lipW: 10, lipA: 45 } },
];
export const ENV0: Env = { speed: 0.8, cast: 45, tip: 2, pe: 1, leader: 5, leaderLen: 1, leaderMat: "fluoro", current: 0, currentDir: 90, wind: 0, windDir: 0, depth: 10 };
