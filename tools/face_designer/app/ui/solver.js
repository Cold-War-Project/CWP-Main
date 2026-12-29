// Shapes a face from a photo: finds 468 points on the photo, finds the same points on the drawn head, and moves the
// sliders until they agree. Everything runs on this computer.
import { deform } from './model.js';

const N = 468;
const LIPS = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 185, 40, 39, 37, 0, 267, 269, 270, 409, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 191, 80, 81, 82, 13, 312, 311, 310, 415];
const EYES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246, 263, 249, 390, 373, 374, 380, 381, 382, 362, 398, 384, 385, 386, 387, 388, 466];
const NOSE = [1, 2, 98, 327, 168, 6, 197, 195, 5, 4, 19, 94, 48, 278, 64, 294, 129, 358, 49, 279, 131, 360];
const BROW = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46, 300, 293, 334, 296, 336, 285, 295, 282, 283, 276];
const OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109];
const W = new Float64Array(N).fill(.6), RIGID = new Float64Array(N).fill(1);
for (const [l, v] of [[EYES, 2], [NOSE, 2], [BROW, 1.6], [LIPS, 1.4], [OVAL, 1.6], [[152, 148, 377, 176, 400], 2.5]]) for (const i of l) W[i] = v;
for (const i of LIPS) RIGID[i] = .2;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const PLAIN = { skin_color: [60, 60], hair_color: [60, 200], eye_color: [40, 150], gene_eyebrows_shape: ['avg_spacing_avg_thickness', 200], gene_eyebrows_fullness: ['layer_2_avg_thickness', 150] };

/** best rotation, size and shift of the photo points onto the model points; returns the moved points and the head's turn */
function align(p, L0, w) {
  const X = new Float64Array(N * 3); let sw = 0; const a = [0, 0, 0], b = [0, 0, 0];
  for (let i = 0; i < N; i++) { X[i * 3] = -p[i][0]; X[i * 3 + 1] = -p[i][1]; X[i * 3 + 2] = p[i][2]; sw += w[i]; for (let k = 0; k < 3; k++) { a[k] += w[i] * X[i * 3 + k]; b[k] += w[i] * L0[i * 3 + k]; } }
  for (let k = 0; k < 3; k++) { a[k] /= sw; b[k] /= sw; }
  const S = [0, 0, 0, 0, 0, 0, 0, 0, 0]; let xx = 0;
  for (let i = 0; i < N; i++) for (let r = 0; r < 3; r++) { const u = X[i * 3 + r] - a[r]; xx += w[i] * u * u; for (let c = 0; c < 3; c++) S[r * 3 + c] += w[i] * u * (L0[i * 3 + c] - b[c]); }
  const [xx_, xy, xz, yx, yy, yz, zx, zy, zz] = S;
  let M = [[xx_ + yy + zz, yz - zy, zx - xz, xy - yx], [yz - zy, xx_ - yy - zz, xy + yx, zx + xz], [zx - xz, xy + yx, -xx_ + yy - zz, yz + zy], [xy - yx, zx + xz, yz + zy, -xx_ - yy + zz]];
  const V = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]];
  for (let s = 0; s < 30; s++) for (let i = 0; i < 3; i++) for (let j = i + 1; j < 4; j++) {
    if (Math.abs(M[i][j]) < 1e-12) continue;
    const th = (M[j][j] - M[i][i]) / (2 * M[i][j]), t = (th < 0 ? -1 : 1) / (Math.abs(th) + Math.sqrt(th * th + 1)), c = 1 / Math.sqrt(t * t + 1), sn = t * c;
    for (let k = 0; k < 4; k++) { const x = M[k][i], y = M[k][j]; M[k][i] = c * x - sn * y; M[k][j] = sn * x + c * y; }
    for (let k = 0; k < 4; k++) { const x = M[i][k], y = M[j][k]; M[i][k] = c * x - sn * y; M[j][k] = sn * x + c * y; }
    for (let k = 0; k < 4; k++) { const x = V[k][i], y = V[k][j]; V[k][i] = c * x - sn * y; V[k][j] = sn * x + c * y; }
  }
  let m = 0; for (let i = 1; i < 4; i++) if (M[i][i] > M[m][m]) m = i;
  const [q, x, y, z] = [0, 1, 2, 3].map(i => V[i][m]), sc = M[m][m] / xx;
  const Q = [1 - 2 * (y * y + z * z), 2 * (x * y - z * q), 2 * (x * z + y * q), 2 * (x * y + z * q), 1 - 2 * (x * x + z * z), 2 * (y * z - x * q), 2 * (x * z - y * q), 2 * (y * z + x * q), 1 - 2 * (x * x + y * y)];
  const o = new Float64Array(N * 3);
  for (let i = 0; i < N; i++) for (let r = 0; r < 3; r++) o[i * 3 + r] = b[r] + sc * (Q[r * 3] * (X[i * 3] - a[0]) + Q[r * 3 + 1] * (X[i * 3 + 1] - a[1]) + Q[r * 3 + 2] * (X[i * 3 + 2] - a[2]));
  const yaw = Math.atan2(Q[2], Q[8]) * 180 / Math.PI, pitch = Math.asin(clamp(-Q[5], -1, 1)) * 180 / Math.PI;
  return { y: o, yaw: clamp(-(yaw - 2.5) * .95, -35, 35), pitch: clamp((5.2 - pitch) * 1.08, -15, 15), turn: Math.abs(yaw - 2.5) };
}
/** solves A x = b for a symmetric positive matrix */
function chol(A, b) {
  const n = b.length, L = A.map(r => Float64Array.from(r)), x = Float64Array.from(b);
  for (let i = 0; i < n; i++) for (let j = 0; j <= i; j++) { let s = L[i][j]; for (let k = 0; k < j; k++) s -= L[i][k] * L[j][k]; L[i][j] = i === j ? Math.sqrt(Math.max(s, 1e-12)) : s / L[j][j]; }
  for (let i = 0; i < n; i++) { for (let k = 0; k < i; k++) x[i] -= L[i][k] * x[k]; x[i] /= L[i][i]; }
  for (let i = n - 1; i >= 0; i--) { for (let k = i + 1; k < n; k++) x[i] -= L[k][i] * x[k]; x[i] /= L[i][i]; }
  return x;
}
export { align, chol };

export class Solver {
  constructor(model, view, known) {
    this.model = model; this.view = view; this.bound = {};
    const M = model.genes.morph;
    this.genes = Object.keys(M).filter(g => /^gene_(cheek|chin|eye_|forehead|head|jaw|mouth|nose)/.test(g) && !g.includes('mouth_open'));
    // what faces usually look like, from the game's own historical characters
    const X = known.map(d => this.genes.map(g => (d[g] ? d[g][1] : 127) / 127.5 - 1)).filter(x => x.filter(v => Math.abs(v) > .02).length > 30), n = this.genes.length;
    this.mean = Float64Array.from({ length: n }, (_, i) => X.reduce((s, x) => s + x[i], 0) / X.length);
    const C = Array.from({ length: n }, (_, i) => Float64Array.from({ length: n }, (_, j) => { let s = 0; for (const x of X) s += (x[i] - this.mean[i]) * (x[j] - this.mean[j]); return s / (X.length - 1) * 1.4 + (i === j ? .02 : 0); }));
    const cols = this.mean.map((_, j) => 0); this.prior = Array.from(cols, (_, j) => chol(C, Float64Array.from({ length: n }, (_, i) => +(i === j)))); this.cov = C;
  }
  async start() {
    if (this.lm) return; const { FaceLandmarker } = await import('/vendor/vision_bundle.mjs'), at = f => new URL('../vendor/' + f, import.meta.url).href;
    this.lm = await FaceLandmarker.createFromOptions({ wasmLoaderPath: at('vision_wasm_internal.js'), wasmBinaryPath: at('vision_wasm_internal.wasm') },
      { baseOptions: { modelAssetPath: at('face_landmarker.task'), delegate: 'CPU' }, runningMode: 'IMAGE', numFaces: 5, outputFaceBlendshapes: true, minFaceDetectionConfidence: .3 });
    this.stats = await (await fetch(new URL('expression.json', import.meta.url))).json().catch(() => null);
  }
  /** the largest face in a picture: points in pixels, how much it smiles, how many faces there are */
  find(im) {
    const w = im.width, h = im.height;
    for (const pad of [0, .35, .8]) {
      let src = im, ox = 0, oy = 0;
      if (pad) { ox = Math.round(w * pad); oy = Math.round(h * pad); const c = new OffscreenCanvas(w + 2 * ox, h + 2 * oy), x = c.getContext('2d'); x.fillStyle = '#808080'; x.fillRect(0, 0, c.width, c.height); if (im instanceof ImageData) x.putImageData(im, ox, oy); else x.drawImage(im, ox, oy); src = x.getImageData(0, 0, c.width, c.height); }
      const r = this.lm.detect(src); if (!r.faceLandmarks.length) continue;
      let best = null; r.faceLandmarks.forEach((f, i) => { const p = f.map(a => [a.x * src.width - ox, a.y * src.height - oy, a.z * src.width]), xs = p.map(a => a[0]), ys = p.map(a => a[1]), box = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)], area = (box[2] - box[0]) * (box[3] - box[1]); if (!best || area > best.area) best = { p, box, area, i }; });
      const bs = Object.fromEntries((r.faceBlendshapes[best.i]?.categories || []).map(c => [c.categoryName, c.score]));
      return { p: best.p, box: best.box, smile: ((bs.mouthSmileLeft || 0) + (bs.mouthSmileRight || 0)) / 2, jaw: bs.jawOpen || 0, roll: Math.atan2(best.p[263][1] - best.p[33][1], best.p[263][0] - best.p[33][0]) * 180 / Math.PI, faces: r.faceLandmarks.length };
    }
    return null;
  }
  dna(x) { const d = {}; this.genes.forEach((g, i) => { d[g] = [this.model.genes.firstTemplate(g), clamp((x[i] + 1) * 127.5, 0, 255)]; }); return d; }
  async shape(dna, h) { const { att } = this.model.attributes(dna, h.sex, 30); return deform({ m: h.m, shapes: h.shapes, skin: h.skin }, att, this.model.pose(h, att)); }
  async drawn(x, sex, size, cam) { const f = await this.view.prepare({ ...PLAIN, ...(x ? this.dna(x) : {}) }, sex, 30, { bare: true }); return this.view.image(f, size, cam); }
  /** where the 468 points sit on the game's head, and how each slider moves them */
  async bind(sex) {
    if (this.bound[sex]) return this.bound[sex];
    const h = await this.model.head(sex), S = 1024, r = this.find(await this.drawn(null, sex, S)); if (!r) throw new Error('Couldn\u2019t find the face on the game\u2019s head.');
    const V = await this.shape({}, h), tri = h.m.tri, P = new Float64Array(h.m.n * 3);
    for (let i = 0; i < h.m.n; i++) { const z = V[i * 3 + 2] + 1 + 150; P[i * 3] = S / 2 - V[i * 3] * 150 / z * S / 33; P[i * 3 + 1] = S / 2 - (V[i * 3 + 1] - 44) * 150 / z * S / 33; P[i * 3 + 2] = z; }
    const T = new Int32Array(N), B = new Float64Array(N * 3);
    for (let i = 0; i < N; i++) {
      const [x, y] = r.p[i]; let bz = Infinity, near = Infinity, nt = 0; T[i] = -1;
      for (let t = 0; t < tri.length; t += 3) {
        const a = tri[t] * 3, b = tri[t + 1] * 3, c = tri[t + 2] * 3, ar = (P[b] - P[a]) * (P[c + 1] - P[a + 1]) - (P[c] - P[a]) * (P[b + 1] - P[a + 1]), z = (P[a + 2] + P[b + 2] + P[c + 2]) / 3;
        const cx = (P[a] + P[b] + P[c]) / 3, cy = (P[a + 1] + P[b + 1] + P[c + 1]) / 3, d = Math.hypot(cx - x, cy - y) + z * 3; if (d < near) { near = d; nt = t; }
        if (Math.abs(ar) < 1e-9) continue;
        const w0 = ((P[b] - x) * (P[c + 1] - y) - (P[c] - x) * (P[b + 1] - y)) / ar, w1 = ((P[c] - x) * (P[a + 1] - y) - (P[a] - x) * (P[c + 1] - y)) / ar, w2 = 1 - w0 - w1;
        if (Math.min(w0, w1, w2) >= -1e-3 && z < bz) { bz = z; T[i] = t; B.set([w0, w1, w2], i * 3); }
      }
      if (T[i] < 0) { T[i] = nt; B.set([1 / 3, 1 / 3, 1 / 3], i * 3); }
    }
    const at = D => { const o = new Float64Array(N * 3); for (let i = 0; i < N; i++) for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) o[i * 3 + k] += B[i * 3 + j] * D[tri[T[i] + j] * 3 + k]; return o; };
    const J = []; for (const g of this.genes) { const t = this.model.genes.firstTemplate(g), a = at(await this.shape({ [g]: [t, 255] }, h)), b = at(await this.shape({ [g]: [t, 0] }, h)); J.push(a.map((v, i) => (v - b[i]) / 2)); }
    const L0 = at(V), base = this.bound[sex] = { L0, J };
    base.rest = align(this.find(await this.drawn(this.mean, sex, 320)).p, L0, RIGID).y; return base;
  }
  async measure(im, sex) { const r = this.find(im); if (!r) return null; return { ...r, ...align(r.p, (await this.bind(sex)).L0, RIGID) }; }
  features(m, sex) { return [m.smile, m.jaw, m.yaw / 20, m.pitch / 20, Math.abs(m.yaw) / 20, +(sex === 'female')]; }
  step(dp, x, J, w, s) {
    const n = J.length, q = new Float64Array(N * 3); for (let i = 0; i < N; i++) { const v = Math.sqrt(w[i]) * s; q[i * 3] = v; q[i * 3 + 1] = v; q[i * 3 + 2] = v * .3; }
    const A = J.map(c => c.map((v, i) => v * q[i])), y = new Float64Array(N * 3); for (let i = 0; i < y.length; i++) { let t = dp[i]; for (let j = 0; j < n; j++) t += x[j] * J[j][i]; y[i] = t * q[i]; }
    const H = Array.from({ length: n }, () => new Float64Array(n)), g = new Float64Array(n);
    for (let i = 0; i < n; i++) { for (let j = 0; j <= i; j++) { let t = 0; for (let k = 0; k < y.length; k++) t += A[i][k] * A[j][k]; H[i][j] = H[j][i] = t; } for (let k = 0; k < y.length; k++) g[i] += A[i][k] * y[k]; }
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { H[i][j] += this.prior[i][j]; g[i] += this.prior[i][j] * this.mean[j]; }
    const v = chol(H, g), pin = new Array(n).fill(false);
    for (let r = 0; r < 6; r++) { // sliders that would leave their range stay at its end, the others make up for it
      const out = v.map((a, i) => +(Math.abs(a) > 1 && !pin[i])); if (!out.some(Boolean)) break;
      out.forEach((o, i) => { if (o) { pin[i] = true; v[i] = clamp(v[i], -1, 1); } });
      const f = pin.map((p, i) => p ? -1 : i).filter(i => i >= 0), sub = chol(f.map(i => Float64Array.from(f, j => H[i][j])), Float64Array.from(f, i => g[i] - pin.reduce((t, p, j) => p ? t + H[i][j] * v[j] : t, 0))); f.forEach((i, k) => { v[i] = sub[k]; });
    }
    return v.map(a => clamp(a, -1, 1));
  }
  /** photo -> slider genes; progress(done 0-1) */
  async solve(im, sex, progress = () => {}, steps = 5) {
    await this.start(); const pause = () => new Promise(r => setTimeout(r)); progress(.05); await pause();
    const { J, rest } = await this.bind(sex); progress(.2); await pause();
    const m = await this.measure(im, sex); if (!m) return null;
    const target = Float64Array.from(rest), st = this.stats, f = this.features(m, sex);
    // take out what the smile, the open mouth and the turned head do; what is left is the person
    for (let i = 0; i < target.length; i++) { let e = m.y[i] - st.y[i]; for (let k = 0; k < f.length; k++) e -= (f[k] - st.f[k]) * st.b[k][i]; target[i] += e * 1.25; }
    const w = Float64Array.from(W); for (const i of LIPS) w[i] *= 1 - .7 * m.smile;
    let x = Float64Array.from(this.mean), s = 3, go = .8, best = null;
    for (let i = 0; i <= steps; i++) {
      const a = this.find(await this.drawn(x, sex, 320, { yaw: 0, pitch: 0 })); if (!a) break;   // from the front: turned views are measured too roughly to compare
      const y = align(a.p, (await this.bind(sex)).L0, RIGID).y, dp = target.map((v, k) => v - y[k]); let e = 0; for (let k = 0; k < N; k++) e += w[k] * (dp[k * 3] ** 2 + dp[k * 3 + 1] ** 2); e = Math.sqrt(e / N / 2);
      if (!best || e < best.error * (i === 1 ? 1.08 : 1)) best = { error: e, x: Float64Array.from(x), dp }; else { s *= .7; go *= .45; }   // no better: go back and take a smaller step. The first may be a touch worse, or people near the average would stay there
      if (i < steps) { const z = this.step(best.dp, best.x, J, w, s); x = best.x.map((v, k) => v + go * (z[k] - v)); } progress(.25 + .75 * (i + 1) / (steps + 1)); await pause();
    }
    if (!best) return null;
    let d = best.x; if (d.filter(v => Math.abs(v) > .84).length > 9) d = d.map(v => v * .75);   // strained, usually from a turned head: pull it back
    const dna = {}; this.genes.forEach((g, i) => { dna[g] = [this.model.genes.firstTemplate(g), Math.round(clamp((d[i] + 1) * 127.5, 0, 255))]; });
    return { dna, error: best.error, turn: m.turn, roll: m.roll, faces: m.faces, box: m.box, yaw: m.yaw, pitch: m.pitch, smile: m.smile, size: m.box[3] - m.box[1] };
  }
  /** a made-up face, as varied as the game's own people */
  random(rnd = Math.random) {
    const n = this.genes.length, z = Float64Array.from({ length: n }, () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd()));
    if (!this.L) { const L = this.cov.map(r => Float64Array.from(r)); for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { if (j > i) { L[i][j] = 0; continue; } let s = L[i][j]; for (let k = 0; k < j; k++) s -= L[i][k] * L[j][k]; L[i][j] = i === j ? Math.sqrt(Math.max(s, 1e-9)) : s / L[j][j]; } this.L = L; }
    const d = {}; this.genes.forEach((g, i) => { let v = this.mean[i]; for (let k = 0; k <= i; k++) v += .8 * this.L[i][k] * z[k]; d[g] = [this.model.genes.firstTemplate(g), Math.round(clamp((v + 1) * 127.5, 8, 247))]; }); return d;
  }
}
