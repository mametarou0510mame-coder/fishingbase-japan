// ルアーの計算の点検。node --experimental-strip-types scripts/test/lure_physics.mts
// 1) ふつうの知識どおりに動くか 2) 公表・公開されている数字とどれくらい合うか
import { ENV0, PRESETS, drift, simulate, steadyDepth, swim, type Env } from "../../lib/lure/physics.ts";
import { bodyMesh, bodyProps, lipMesh, toSTL, type Minnow } from "../../lib/lure/shape.ts";

let bad = 0;
const ok = (n: string, c: boolean, v: unknown = "") => { if (!c) bad++; console.log(c ? "ok  " : "NG  ", n, v); };
const P = (id: string) => PRESETS.find((p) => p.id === id)!.m, std = P("std"), deep = P("deep");
const max = (m: Minnow, e: Partial<Env> = {}) => simulate(m, { ...ENV0, ...e }).max;

ok("リップが長いほど深い", max({ ...std, lipL: 16 }) > max(std) && max(std) > max({ ...std, lipL: 8 }));
ok("リップが立つほど浅い", max({ ...std, lipA: 30 }) > max({ ...std, lipA: 80 }));
ok("PE が太いほど浅い", max(deep, { pe: 0.6 }) > max(deep, { pe: 3 }));
ok("遠くへ投げるほど深い", max(std, { cast: 60 }) > max(std, { cast: 25 }));
ok("竿先が高いほど浅い", max(std, { tip: 1 }) > max(std, { tip: 6 }));
ok("追い潮で巻く速さと同じなら泳がない", simulate(std, { ...ENV0, current: 0.8, currentDir: 0 }).swim.hz === 0);
ok("水深より深く潜らない", max(deep, { depth: 1.5 }) <= 1.5);
ok("軽いと浮き、重いと沈む", drift({ ...std, mass: 13 }) > 0 && drift({ ...std, mass: 20 }) < 0);
ok("重心が低いほど傾きが小さい", swim({ ...std, low: 4 }, 0.8).roll < swim({ ...std, low: 1.5 }, 0.8).roll);
ok("速く巻くほど往復が速い", swim(std, 1.4).hz > swim(std, 0.6).hz);

// 端の値でも壊れないか
let n = 0, broke = "";
for (const L of [50, 180]) for (const H of [8, 32]) for (const mass of [4, 45]) for (const lipL of [5, 35]) for (const lipA of [10, 90]) for (const cg of [35, 58]) for (const speed of [0.2, 2.5]) for (const wind of [0, 15]) {
  const m = { ...std, L, H, B: H * 0.8, mass, lipL, lipW: lipL, lipA, cg }, r = simulate(m, { ...ENV0, speed, wind, windDir: L > 60 ? 0 : 90, pe: 0.4, cast: 30 });
  n++; const v = [r.max, r.lo, r.hi, r.drift, r.tension, r.swim.hz, r.swim.yaw, r.swim.roll, r.swim.pitch];
  if (!v.every(Number.isFinite) || r.max > 10.001 || r.swim.yaw > 90 || r.swim.roll > 180 || r.track.length < 3) broke ||= JSON.stringify([m, speed, wind, v]);
}
ok(`端の値 ${n} 通りで数字が壊れない`, !broke, broke);

// 立体：すき間がないか（どの辺も向きが逆の2つの面に使われる）・体積が合うか
for (const [name, g] of [["体", bodyMesh(std)], ["リップ", lipMesh(std)]] as const) {
  const e = new Map<string, number>(); let vol = 0;
  const v = (i: number) => g.pos.slice(g.idx[i] * 3, g.idx[i] * 3 + 3);
  for (let i = 0; i < g.idx.length; i += 3) {
    for (let k = 0; k < 3; k++) { const a = g.idx[i + k], b = g.idx[i + ((k + 1) % 3)]; const s = a < b ? `${a},${b}` : `${b},${a}`; e.set(s, (e.get(s) ?? 0) + (a < b ? 1 : -1)); }
    const [a, b, c] = [v(i), v(i + 1), v(i + 2)];
    vol += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6;
  }
  ok(`${name}の面が閉じて外を向く`, [...e.values()].every((x) => x === 0) && vol > 0, `${(vol / 1000).toFixed(2)}cc`);
  if (name === "体") ok("体の体積が計算と合う", Math.abs(vol / 1000 / (bodyProps(std).vol * 1e6) - 1) < 0.03);
}
ok("STL の大きさ", toSTL(std).byteLength > 1000);

// 見くらべ（合否ではなく差を記録する）。リップの寸法は非公表なので、レンジは「その型の市販品の幅」とくらべる
console.log("\n市販ミノーの公表レンジとの見くらべ（45m 投げ・0.8m/s・PE1号）");
for (const [id, pub] of [["std", "0.5〜1.0m（125mm 14.5〜20.5g の F 2品）"], ["shallow", "0〜0.5m（115〜125mm の F 2品）"], ["deep", "最大2m（110mm 22.6g）〜3m（73mm 11.7g）"], ["small", "最大 約1.2m（73mm 9.3g S）"]] as const) console.log(` ${id}: 計算の最大 ${max(P(id)).toFixed(2)}m / 公表 ${pub}`);
console.log("\nクランクベイトの実釣テスト（Bassmaster、70フィート・14lb が基準）との見くらべ：ディープ型");
const go = (mm: number) => (mm / 0.171) ** 2, base: Partial<Env> = { speed: 1.2, tip: 0.6, leaderLen: 0 }, B = max(deep, { ...base, cast: 21.3, pe: go(0.33) });
for (const [name, cast, mm, pub] of [["40フィート", 12.2, 0.33, -25], ["100フィート", 30.5, 0.33, 15], ["8lb", 21.3, 0.25, 20], ["20lb", 21.3, 0.405, -10]] as const) console.log(` ${name}: 計算 ${((max(deep, { ...base, cast, pe: go(mm) }) / B - 1) * 100).toFixed(0)}% / 実測 ${pub}%`);
console.log(` 巻く速さ 0.8→1.8m/s: 計算 ${((max(deep, { ...base, cast: 21.3, pe: go(0.33), speed: 1.8 }) / max(deep, { ...base, cast: 21.3, pe: go(0.33), speed: 0.8 }) - 1) * 100).toFixed(0)}% / 実測 差なし`);
console.log(` 引き回し 91m・約0.24mm・1.3m/s、130mm F: 計算 ${steadyDepth({ ...std, L: 130, H: 18, B: 15 }, { ...ENV0, speed: 1.3, leaderLen: 0, pe: go(0.24) }, 91).toFixed(1)}m / 資料 3.0〜3.7m`);
// 回流水槽（112mm ミノー、講究録1900 図5・7・8・9）。流速とリップ長 17.5mm は図8・9 の値から逆算、体の太さと重さはこちらの仮定
console.log("\n回流水槽の実験との見くらべ（往復/秒）");
const tank: Minnow = { L: 112, H: 18, B: 14, mass: 16, cg: 45, low: 2.5, lipL: 17.5, lipW: 12, lipA: 50 };
for (const [v, f, note] of [[0.32, 3.9, ""], [0.48, 3.85, ""], [0.64, 4.2, ""], [0.8, 5.1, ""], [0.955, 5.7, "振り±10〜17度・傾き±10〜26度"], [1.11, 6.1, "振り±15〜22度"]] as const) {
  const s = swim(tank, v); console.log(` ${v}m/s: 計算 ${s.hz.toFixed(1)} / 実測 ${f}  （計算の振り±${s.yaw.toFixed(0)}度・傾き±${s.roll.toFixed(0)}度 ${note && "/ 実測 " + note}）`);
  ok(" 往復の差が15%以内", Math.abs(s.hz / f - 1) < 0.15);
}
process.exit(bad ? 1 : 0);
