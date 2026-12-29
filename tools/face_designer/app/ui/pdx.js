// Readers for the game's own formats: script text, binary .mesh/.anim, .dds pictures.

/** script text -> nested [key, value] lists; key is null for bare values */
export function parse(text) {
  const tk = text.replace(/\ufeff/g, '').replace(/#[^\n]*/g, '').match(/"[^"]*"|[{}=]|[^\s{}="]+/g) || [];
  let i = 0;
  const un = s => s[0] === '"' ? s.slice(1, -1) : s;
  const block = () => {
    const out = [];
    while (i < tk.length) {
      const t = tk[i];
      if (t === '}') { i++; return out; }
      if (t === '=') { i++; continue; }
      if (tk[i + 1] === '=') {
        i += 2;
        if (tk[i] === '{') { i++; out.push([un(t), block()]); }
        else out.push([un(t), un(tk[i++] ?? '')]);
      } else if (t === '{') { i++; out.push([null, block()]); }
      else { out.push([null, un(t)]); i++; }
    }
    return out;
  };
  return block();
}
export const get = (l, k, d) => { if (Array.isArray(l)) for (const e of l) if (e[0] === k) return e[1]; return d; };
export const all = (l, k) => Array.isArray(l) ? l.filter(e => e[0] === k).map(e => e[1]) : [];

const latin = new TextDecoder('latin1');
/** Paradox binary asset -> tree of {name, p: properties, c: children} */
export function binary(buf) {
  const b = new Uint8Array(buf), dv = new DataView(buf);
  if (latin.decode(b.subarray(0, 4)) !== '@@b@') throw new Error('not a Paradox mesh');
  const root = { name: 'root', p: {}, c: [] }; let st = [root], i = 4;
  const str = (o, n) => latin.decode(b.subarray(o, o + n)).replace(/\0+$/, '');
  while (i < b.length) {
    if (b[i] === 33) {
      const n = b[i + 1], name = str(i + 2, n); i += 2 + n;
      const t = b[i++], cnt = dv.getUint32(i, true); i += 4; let v;
      if (t === 105 || t === 102) { v = new (t === 105 ? Int32Array : Float32Array)(buf.slice(i, i + 4 * cnt)); i += 4 * cnt; }
      else if (t === 115) { v = []; for (let k = 0; k < cnt; k++) { const l = dv.getUint32(i, true); i += 4; v.push(str(i, l)); i += l; } }
      else throw new Error('unknown mesh data');
      st[st.length - 1].p[name] = v;
    } else if (b[i] === 91) {
      let d = 0; while (b[i] === 91) { d++; i++; }
      const e = b.indexOf(0, i), node = { name: str(i, e - i), p: {}, c: [] }; i = e + 1;
      st = st.slice(0, d); st[st.length - 1].c.push(node); st.push(node);
    } else throw new Error('damaged mesh file');
  }
  return root;
}
const kid = (n, name) => n && n.c.find(x => x.name === name);
const bone = n => n.slice(n.lastIndexOf(':') + 1);

/** .mesh -> list of drawable parts */
export function meshes(buf) {
  const out = [];
  for (const sh of (kid(binary(buf), 'object') || { c: [] }).c) {
    const sk = kid(sh, 'skeleton'), bones = sk ? sk.c.map(b => bone(b.name)) : null;
    for (const m of sh.c) {
      if (m.name !== 'mesh' || !m.p.p || !m.p.tri) continue;
      const s = kid(m, 'skin'), n = m.p.p.length / 3;
      out.push({ name: sh.name, n, p: m.p.p, nrm: m.p.n || new Float32Array(n * 3), tan: m.p.ta || new Float32Array(n * 4).fill(1), uv: m.p.u0 || new Float32Array(n * 2), tri: m.p.tri,
        ix: s ? s.p.ix : null, w: s ? s.p.w : null, bones, parent: sk ? Object.fromEntries(sk.c.map(b => [bone(b.name), b.p.pa ? bones[b.p.pa[0]] : null])) : null });
    }
  }
  return out;
}

function trs(t, q, s) { // row-major 3x4
  let [x, y, z, w] = q; const l = Math.hypot(x, y, z, w) || 1; x /= l; y /= l; z /= l; w /= l;
  return [s * (1 - 2 * (y * y + z * z)), s * 2 * (x * y - z * w), s * 2 * (x * z + y * w), t[0],
    s * 2 * (x * y + z * w), s * (1 - 2 * (x * x + z * z)), s * 2 * (y * z - x * w), t[1],
    s * 2 * (x * z - y * w), s * 2 * (y * z + x * w), s * (1 - 2 * (x * x + y * y)), t[2]];
}
const mul = (a, b) => { const o = new Array(12); for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) o[r * 4 + c] = a[r * 4] * b[c] + a[r * 4 + 1] * b[4 + c] + a[r * 4 + 2] * b[8 + c] + (c === 3 ? a[r * 4 + 3] : 0); return o; };
function inv(m) {
  const [a, b, c, x, d, e, f, y, g, h, i, z] = m, A = e * i - f * h, B = f * g - d * i, C = d * h - e * g, D = 1 / (a * A + b * B + c * C);
  const r = [A * D, (c * h - b * i) * D, (b * f - c * e) * D, B * D, (a * i - c * g) * D, (c * d - a * f) * D, C * D, (b * g - a * h) * D, (a * e - b * d) * D];
  return [r[0], r[1], r[2], -(r[0] * x + r[1] * y + r[2] * z), r[3], r[4], r[5], -(r[3] * x + r[4] * y + r[5] * z), r[6], r[7], r[8], -(r[6] * x + r[7] * y + r[8] * z)];
}
/** .anim of one slider -> per bone and step, the change against the neutral middle step */
export function sliderAnim(buf, parent) {
  const root = binary(buf), info = kid(root, 'info'), n = info.p.sa[0], J = info.c, s = kid(root, 'samples');
  const has = (j, c) => (Array.isArray(j.p.sa) ? j.p.sa[0] : '').includes(c), cnt = c => J.filter(j => has(j, c)).length;
  const nt = cnt('t'), nq = cnt('q'), ns = cnt('s'), sw = ns && s.p.s ? s.p.s.length / n / ns : 1;
  const names = J.map(j => bone(j.name)), index = new Map(names.map((x, i) => [x, i])), steps = [];
  for (let f = 0; f < n; f++) {
    let it = 0, iq = 0, is = 0; const L = [], W = new Array(J.length);
    for (const j of J) {
      let t = j.p.t, q = j.p.q, sc = j.p.s ? j.p.s[0] : 1;
      if (has(j, 't')) { const o = (f * nt + it++) * 3; t = s.p.t.subarray(o, o + 3); }
      if (has(j, 'q')) { const o = (f * nq + iq++) * 4; q = s.p.q.subarray(o, o + 4); }
      if (has(j, 's')) sc = s.p.s[(f * ns + is++) * sw];
      L.push(trs(t, q, sc));
    }
    const go = i => W[i] || (W[i] = (p => p == null || !index.has(p) ? L[i] : mul(go(index.get(p)), L[i]))(parent[names[i]]));
    names.forEach((_, i) => go(i)); steps.push(W);
  }
  const mid = steps[(n - 1) >> 1].map(inv), moved = [];
  names.forEach((name, i) => {
    const d = steps.map(W => { const m = mul(W[i], mid[i]); m[0] -= 1; m[5] -= 1; m[10] -= 1; return m; });
    if (d.some(m => m.some(v => Math.abs(v) > 1e-5))) moved.push({ name, d });
  });
  return { n, moved };
}

/** .dds -> {w, h, data: RGBA bytes} (top level only) */
export function dds(buf) {
  const dv = new DataView(buf), b = new Uint8Array(buf), h = dv.getUint32(12, true), w = dv.getUint32(16, true);
  const cc = latin.decode(b.subarray(84, 88)), out = new Uint8Array(w * h * 4);
  if (cc.startsWith('DXT')) {
    const v = +cc[3], sz = v === 1 ? 8 : 16, c = new Uint8Array(16), al = new Uint8Array(8); let o = 128;
    for (let y = 0; y < h; y += 4) for (let x = 0; x < w; x += 4, o += sz) {
      const q = o + sz - 8, c0 = dv.getUint16(q, true), c1 = dv.getUint16(q + 2, true), bits = dv.getUint32(q + 4, true);
      [c0, c1].forEach((k, j) => { const r = k >> 11, g = k >> 5 & 63, bl = k & 31; c[j * 4] = r << 3 | r >> 2; c[j * 4 + 1] = g << 2 | g >> 4; c[j * 4 + 2] = bl << 3 | bl >> 2; c[j * 4 + 3] = 255; });
      const four = v !== 1 || c0 > c1;
      for (let k = 0; k < 3; k++) { c[8 + k] = four ? (2 * c[k] + c[4 + k]) / 3 : (c[k] + c[4 + k]) / 2; c[12 + k] = four ? (c[k] + 2 * c[4 + k]) / 3 : 0; }
      c[11] = 255; c[15] = four ? 255 : 0;
      let lo = 0, hi = 0;
      if (v === 5) {
        const a0 = al[0] = b[o], a1 = al[1] = b[o + 1];
        for (let k = 1; k < 7; k++) al[k + 1] = a0 > a1 ? ((7 - k) * a0 + k * a1) / 7 : k < 5 ? ((5 - k) * a0 + k * a1) / 5 : k === 5 ? 0 : 255;
        lo = b[o + 2] | b[o + 3] << 8 | b[o + 4] << 16; hi = b[o + 5] | b[o + 6] << 8 | b[o + 7] << 16;
      }
      for (let k = 0; k < 16; k++) {
        const px = x + (k & 3), py = y + (k >> 2); if (px >= w || py >= h) continue;
        const d = (py * w + px) * 4, s = (bits >>> (2 * k) & 3) * 4;
        out[d] = c[s]; out[d + 1] = c[s + 1]; out[d + 2] = c[s + 2];
        out[d + 3] = v === 1 ? c[s + 3] : v === 3 ? (b[o + (k >> 1)] >> ((k & 1) * 4) & 15) * 17 : al[(k < 8 ? lo >> (3 * k) : hi >> (3 * (k - 8))) & 7];
      }
    }
    return { w, h, data: out };
  }
  const bpp = dv.getUint32(88, true) / 8, masks = [92, 96, 100, 104].map(o => dv.getUint32(o, true));
  if (cc.replace(/\0/g, '') || !(bpp === 4 || bpp === 3)) throw new Error('unsupported picture format ' + cc);
  const at = masks.map(m => m ? (31 - Math.clz32(m & -m)) >> 3 : -1);
  for (let i = 0, s = 128, d = 0; i < w * h; i++, s += bpp, d += 4) for (let k = 0; k < 4; k++) out[d + k] = at[k] < 0 ? 255 : b[s + at[k]];
  return { w, h, data: out };
}
