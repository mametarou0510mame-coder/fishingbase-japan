// ミノーの3D表示。形は lib/lure/shape.ts、動きは lib/lure/physics.ts の運動方程式をそのまま進めて付ける。
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { bodyMesh, lipMesh, lipRoot, section, type Minnow } from "../../../lib/lure/shape.ts";
import { swimmer } from "../../../lib/lure/physics.ts";

export type Scene = { set: (m: Minnow, V: number, slope: number) => void; slow: (k: number) => void; frame: (dt: number) => void; view: (n: View) => void; dispose: () => void };
export type View = "free" | "side" | "front" | "top";

function skin() {
  const c = document.createElement("canvas"); c.width = 1024; c.height = 256;
  const g = c.getContext("2d")!, v = g.createLinearGradient(0, 0, 0, 256);
  for (const [p, col] of [[0, "#071f33"], [0.2, "#0f4d73"], [0.36, "#4f9bb8"], [0.46, "#dfe9ea"], [0.7, "#eef2ef"], [1, "#ffffff"]] as const) v.addColorStop(p, col);
  g.fillStyle = v; g.fillRect(0, 0, 1024, 256);
  g.lineWidth = 1;
  for (let y = 60; y < 200; y += 9) for (let x = 210; x < 930; x += 14) {
    g.strokeStyle = `rgba(30,80,105,${0.26 * (1 - Math.abs(y - 125) / 85)})`;
    g.beginPath(); g.arc(x + ((y / 9) % 2 ? 7 : 0), y, 7, -1.2, 1.2); g.stroke();
  }
  g.strokeStyle = "rgba(20,50,65,.55)"; g.lineWidth = 3;
  g.beginPath(); g.moveTo(168, 45); g.quadraticCurveTo(222, 120, 172, 205); g.stroke();
  g.fillStyle = "rgba(227,65,43,.75)"; g.beginPath(); g.ellipse(180, 190, 14, 26, 0.3, 0, 7); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = true; t.anisotropy = 4; return t;
}

const geo = (m: { pos: number[]; idx: number[]; uv: number[] }, tex: boolean) => {
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(m.pos, 3));
  if (tex) g.setAttribute("uv", new THREE.Float32BufferAttribute(m.uv.map((v, i) => (i % 2 ? (v + 1) / 2 : v)), 2));
  g.setIndex(m.idx); g.computeVertexNormals(); return g;
};

export function createScene(canvas: HTMLCanvasElement): Scene {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true });
  r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
  const sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, 1, 3000);
  const bg = document.createElement("canvas"); bg.width = 4; bg.height = 256;
  const bc = bg.getContext("2d")!, bl = bc.createLinearGradient(0, 0, 0, 256);
  bl.addColorStop(0, "#2f9db0"); bl.addColorStop(0.45, "#0c5268"); bl.addColorStop(1, "#05202c"); bc.fillStyle = bl; bc.fillRect(0, 0, 4, 256);
  const bt = new THREE.CanvasTexture(bg); bt.colorSpace = THREE.SRGBColorSpace; sc.background = bt;
  const pm = new THREE.PMREMGenerator(r); sc.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; sc.environmentIntensity = 0.55;
  const sun = new THREE.DirectionalLight("#eaf8ff", 2.2); sun.position.set(60, 200, 90); sc.add(sun);

  const steel = new THREE.MeshStandardMaterial({ color: "#b9c2c6", metalness: 1, roughness: 0.28 });
  const paint = new THREE.MeshPhysicalMaterial({ map: skin(), metalness: 0.35, roughness: 0.24, clearcoat: 1, clearcoatRoughness: 0.05, iridescence: 0.9, iridescenceIOR: 1.6, iridescenceThicknessRange: [180, 520] });
  const clear = new THREE.MeshPhysicalMaterial({ color: "#e8fbff", transparent: true, opacity: 0.42, roughness: 0.05, clearcoat: 1, side: THREE.DoubleSide, depthWrite: false });
  const iris = new THREE.MeshPhysicalMaterial({ color: "#e0b23c", metalness: 0.7, roughness: 0.25, clearcoat: 1 }), pupil = new THREE.MeshPhysicalMaterial({ color: "#050607", roughness: 0.1, clearcoat: 1 });
  const rig = new THREE.Group(), lure = new THREE.Group(); rig.add(lure); sc.add(rig);
  const hooks: THREE.Group[] = [];
  const line = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: "#e6f7ff", transparent: true, opacity: 0.75 })); sc.add(line);

  // 水面からさす光
  const ray = document.createElement("canvas"); ray.width = 64; ray.height = 128;
  const rc = ray.getContext("2d")!, img = rc.createImageData(64, 128);
  for (let y = 0; y < 128; y++) for (let x = 0; x < 64; x++) { const e = Math.sin((Math.PI * x) / 63) ** 2 * (1 - y / 127) ** 1.4; img.data.set([200, 244, 250, 255 * e], (y * 64 + x) * 4); }
  rc.putImageData(img, 0, 0);
  const rays = new THREE.Group(), rt = new THREE.CanvasTexture(ray);
  for (const [x, w2, o, t] of [[-190, 90, 0.2, 0.32], [-60, 50, 0.15, 0.24], [40, 120, 0.17, 0.3], [170, 60, 0.12, 0.36]]) {
    const q = new THREE.Mesh(new THREE.PlaneGeometry(w2, 420), new THREE.MeshBasicMaterial({ map: rt, transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false }));
    q.position.set(x, 40, -170); q.rotation.z = t; rays.add(q);
  }
  sc.add(rays);
  // 尾が通ったあと（1往復で進む長さと振れ幅が見える）
  const TN = 150, tp = new Float32Array(TN * 6), tc = new Float32Array(TN * 8), tg = new THREE.BufferGeometry(), ti: number[] = [];
  for (let i = 0; i < TN - 1; i++) ti.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
  tg.setAttribute("position", new THREE.BufferAttribute(tp, 3)); tg.setAttribute("color", new THREE.BufferAttribute(tc, 4)); tg.setIndex(ti);
  const trail = new THREE.Mesh(tg, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, toneMapped: false, side: THREE.DoubleSide, depthWrite: false })); trail.frustumCulled = false; sc.add(trail);
  const hist: number[][] = [];

  const N = 260, dust = new Float32Array(N * 3), spd = new Float32Array(N);
  for (let i = 0; i < N; i++) { dust[i * 3] = (Math.random() - 0.5) * 520; dust[i * 3 + 1] = (Math.random() - 0.5) * 240; dust[i * 3 + 2] = (Math.random() - 0.5) * 300; spd[i] = 0.9 + Math.random() * 0.2; }
  const dg = new THREE.BufferGeometry(); dg.setAttribute("position", new THREE.BufferAttribute(dust, 3));
  sc.add(new THREE.Points(dg, new THREE.PointsMaterial({ color: "#d6f1f7", size: 1.3, transparent: true, opacity: 0.55, depthWrite: false })));

  const ctl = new OrbitControls(cam, canvas); ctl.enablePan = false; ctl.enableZoom = false; ctl.minPolarAngle = 0.35; ctl.maxPolarAngle = 2.6;
  canvas.style.touchAction = "pan-y"; // 縦のスクロールはページに渡す
  cam.position.set(170, 62, 300); cam.lookAt(0, 0, 0);

  const tube = (pts: number[][], rad: number, mat: THREE.Material) => new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(p[0], p[1], p[2]))), 26, rad, 6), mat);
  function treble(k: number) {
    const g = new THREE.Group();
    g.add(new THREE.Mesh(new THREE.TorusGeometry(2.1 * k, 0.45 * k, 6, 18), steel));
    for (let i = 0; i < 3; i++) {
      const h = tube([[0, -2 * k, 0], [0, -11 * k, 0], [0.8 * k, -15 * k, 0], [3.8 * k, -17 * k, 0], [6.8 * k, -14.5 * k, 0], [7 * k, -10 * k, 0]], 0.42 * k, steel);
      const tip = new THREE.Mesh(new THREE.ConeGeometry(0.45 * k, 2.4 * k, 6), steel); tip.position.set(7 * k, -9 * k, 0); h.add(tip);
      h.rotation.y = (i * 2 * Math.PI) / 3; g.add(h);
    }
    return g;
  }

  let sw = swimmerFor({ L: 125, H: 17, B: 13.5, mass: 15, cg: 45, low: 2.5, lipL: 11, lipW: 13, lipA: 50 }, 0.8), V = 0.8, k = 0.25, cur: Minnow | null = null, slope = 0.2, swing = 0;
  function swimmerFor(m: Minnow, v: number) { return swimmer(m, v); }
  const drop = (o: THREE.Object3D) => o.traverse((x) => { const g = (x as THREE.Mesh).geometry; if (g) g.dispose(); });

  function set(m: Minnow, v: number, s: number) {
    const old = sw.st, same = cur && JSON.stringify(cur) === JSON.stringify(m);
    sw = swimmer(m, v); Object.assign(sw.st, old); if (Math.abs(sw.st.yaw) < 1e-3) sw.st.yaw = 0.03;
    if (Math.abs(sw.st.r) > 60 || !Number.isFinite(sw.st.yaw + sw.st.roll)) Object.assign(sw.st, { yaw: 0.05, roll: 0, r: 0, p: 0 });
    V = v; slope = s;
    if (same) return;
    cur = { ...m }; hist.length = 0; drop(lure); lure.clear(); hooks.length = 0;
    // 回る中心を重心に置く
    const off = m.L * (0.5 - m.cg / 100), inner = new THREE.Group(); inner.position.set(-off, 0, 0); lure.add(inner);
    inner.add(new THREE.Mesh(geo(bodyMesh(m), true), paint), new THREE.Mesh(geo(lipMesh(m), false), clear));
    const e = section(m, 0.09), er = m.H * 0.17, ey = e.top * 0.3;
    for (const sd of [1, -1]) {
      const y0 = (e.top + e.bot) / 2, q = (ey - y0) / ((e.top - e.bot) / 2), z = e.half * Math.sqrt(1 - q * q);
      const g = new THREE.Group(); g.position.set(m.L * 0.41, ey, sd * (z - er * 0.12)); g.rotation.y = sd * 0.28;
      const a = new THREE.Mesh(new THREE.SphereGeometry(er, 28, 18), iris), b = new THREE.Mesh(new THREE.SphereGeometry(er * 0.58, 24, 16), pupil);
      a.scale.z = 0.35; b.scale.z = 0.4; b.position.z = sd * er * 0.19; g.add(a, b); inner.add(g);
    }
    const eye = new THREE.Mesh(new THREE.TorusGeometry(1.7, 0.45, 8, 20), steel); eye.position.set(m.L / 2 + 1.4, -0.06 * m.H, 0); inner.add(eye);
    const hk = Math.max(0.62, m.L / 135), r0 = lipRoot(m);
    for (const u of [Math.min(0.42, (m.L * 0.5 - r0.x) / m.L + 0.32), 1]) {
      const g = treble(hk); g.position.set((0.5 - u) * m.L - (u === 1 ? 2.2 : 0), u === 1 ? -0.02 * m.H : section(m, u).bot - 2, 0); inner.add(g); hooks.push(g);
    }
    const fit = Math.max(m.L + 40, 110) / 165; const d = cam.position.clone().normalize();
    base = 262 * fit; cam.position.copy(d.multiplyScalar(base * zoom)); 
  }
  let base = 345, zoom = 1, w = 0, h = 0;
  const v3 = new THREE.Vector3();

  function frame(dt: number) {
    const cw = canvas.clientWidth, ch = canvas.clientHeight;
    if (!cw || !ch) return;
    if (cw !== w || ch !== h) {
      w = cw; h = ch; r.setPixelRatio(Math.min(2, devicePixelRatio)); r.setSize(w, h, false); cam.aspect = w / h;
      zoom = Math.max(1, 1.62 / cam.aspect); cam.position.normalize().multiplyScalar(base * zoom); cam.updateProjectionMatrix();
    }
    const t = Math.min(0.05, dt) * k;
    if (V > 0.05) sw.step(t);
    const s = sw.st;
    lure.rotation.set(0, 0, 0); lure.rotation.order = "YZX";
    lure.rotation.y = s.yaw; lure.rotation.z = -sw.pitch; lure.rotation.x = s.roll;
    swing += (Math.min(1.25, V * V * 1.6) - swing) * 0.1;
    hooks.forEach((g, i) => { g.rotation.z = -swing + sw.pitch; g.rotation.x = -s.roll * 0.6 - s.r * 0.012 * (i ? 1.5 : 0.6); });
    for (let i = 0; i < N; i++) { dust[i * 3] -= V * 1000 * t * spd[i]; if (dust[i * 3] < -260) dust[i * 3] += 520; }
    dg.attributes.position.needsUpdate = true;
    rays.position.x = Math.sin(performance.now() / 5000) * 14;
    if (cur && t > 0) {
      lure.updateMatrixWorld(true); v3.set(-cur.L * (1 - cur.cg / 100), 0, 0).applyMatrix4(lure.matrixWorld);
      const dx = V * 1000 * t; for (const p of hist) p[0] -= dx;
      if (!hist.length || hist[0][0] < v3.x - 1.5) hist.unshift([v3.x, v3.y, v3.z]);
      while (hist.length > TN || (hist.length && hist[hist.length - 1][0] < -420)) hist.pop();
      for (let i = 0; i < TN; i++) {
        const p = hist[Math.min(i, hist.length - 1)] ?? [0, 0, 0], f = i < hist.length ? 0.5 * Math.max(0, 1 - (v3.x - p[0]) / 330) ** 1.2 : 0;
        tp.set([p[0], p[1] + 1.5, p[2], p[0], p[1] - 1.5, p[2]], i * 6); tc.set([1, 0.16, 0.07, f, 1, 0.16, 0.07, f], i * 8);
      }
      tg.attributes.position.needsUpdate = tg.attributes.color.needsUpdate = true;
    }
    if (cur) {
      lure.updateMatrixWorld(true); v3.set(cur.L * (cur.cg / 100) + 3, -0.06 * cur.H, 0).applyMatrix4(lure.matrixWorld);
      const far = new THREE.Vector3(v3.x + 420 * Math.cos(slope), v3.y + 420 * Math.sin(slope), 0);
      line.geometry.dispose(); line.geometry = new THREE.TubeGeometry(new THREE.LineCurve3(v3.clone(), far), 1, 0.35, 5);
    }
    ctl.update(); r.render(sc, cam);
  }
  return {
    set, frame,
    view(n) {
      const d = { free: [170, 62, 300], side: [0, 4, 300], front: [300, 26, 2], top: [2, 300, 8] }[n];
      ctl.minPolarAngle = n === "top" ? 0.02 : 0.35; cam.position.set(d[0], d[1], d[2]).normalize().multiplyScalar(base * zoom); hist.length = 0;
    },
    slow: (x) => { k = x; },
    dispose() { ctl.dispose(); drop(sc); pm.dispose(); r.dispose(); },
  };
}
