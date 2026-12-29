// Turns DNA into geometry and textures: the game's head, its sliders and what is worn on it.
import { parse, get, all, meshes, sliderAnim } from './pdx.js';
import { Genes, interp } from './genes.js';

const P = 'gfx/models/portraits/';
export const url = f => '/@game/' + f.split('/').map(encodeURIComponent).join('/');
export async function bytes(f) { const r = await fetch(url(f)); if (!r.ok) throw new Error('Missing game file: ' + f); return r.arrayBuffer(); }
const once = f => { const m = new Map(); return k => { if (!m.has(k)) { const p = f(k); m.set(k, p); p.catch(() => m.delete(k)); } return m.get(k); }; };

export class Model {
  constructor(t) {
    this.genes = new Genes(t.genes, t.accessories);
    this.lower = new Map(t.files.map(f => [f.toLowerCase(), f])); this.base = new Map(t.files.map(f => [f.slice(f.lastIndexOf('/') + 1).toLowerCase(), f]));
    this.mesh = {}; this.ent = {};
    for (const [f, text] of Object.entries(t.assets)) {
      const dir = f.slice(0, f.lastIndexOf('/') + 1), a = parse(text);
      for (const m of all(a, 'pdxmesh')) this.mesh[get(m, 'name')] = {
        file: this.find(get(m, 'file'), dir), anims: Object.fromEntries(all(m, 'additive_animation').map(x => [get(x, 'id'), this.find(get(x, 'type'), dir)])),
        shapes: Object.fromEntries(all(m, 'blend_shape').map(x => [get(x, 'id'), this.find(get(x, 'type'), dir)])),
        look: all(m, 'meshsettings').map(s => ({ name: get(s, 'name'), shader: get(s, 'shader', ''), tex: ['texture_diffuse', 'texture_normal', 'texture_specular'].map(k => get(s, k) && this.find(get(s, k), dir)) })) };
      for (const e of all(a, 'entity')) {
        const ud = get(get(e, 'game_data', []), 'portrait_entity_user_data', []), iv = get(get(ud, 'color_mask_remap_interval', []), 'interval');
        this.ent[get(e, 'name')] = { mesh: get(e, 'pdxmesh'), attrs: all(e, 'attribute').map(x => ({ name: get(x, 'name'), anim: get(x, 'additive_animation'), shape: get(x, 'blend_shape') })), interval: iv ? iv.map(x => +x[1]) : [0, 1] };
      }
    }
    this.head = once(sex => this.loadHead(sex));
    this.part = once(ent => this.loadPart(ent));
  }
  find(name, dir) { return this.lower.get((dir + name).toLowerCase()) || this.lower.get(name.toLowerCase()) || this.base.get(name.slice(name.lastIndexOf('/') + 1).toLowerCase()) || null; }

  async loadHead(sex) {
    const E = this.ent[`${sex}_head_entity`], M = this.mesh[E.mesh], m = meshes(await bytes(M.file))[0];
    const anims = {}, shapes = {};
    await Promise.all(E.attrs.map(async a => {
      if (/infant/.test(a.name)) return;
      if (a.anim && M.anims[a.anim]) anims[a.name] = sliderAnim(await bytes(M.anims[a.anim]), m.parent);
      if (a.shape && M.shapes[a.shape]) shapes[a.name] = delta(meshes(await bytes(M.shapes[a.shape]))[0].p, m.p);
    }));
    // seam vertices share a position: normals are worked out per position so that no seam shows
    const seen = new Map(), weld = new Int32Array(m.n);
    for (let i = 0; i < m.n; i++) { const k = [0, 1, 2].map(j => m.p[i * 3 + j].toFixed(3)).join(); if (!seen.has(k)) seen.set(k, i); weld[i] = seen.get(k); }
    const h = { sex, m, anims, shapes, weld, look: M.look[0], skin: skinner(m) }; h.n0 = normals(m.p, m.tri, weld);
    h.eyes = await this.part(`${sex}_eyes_entity`); return h;
  }
  async loadPart(name) {
    const E = this.ent[name]; if (!E || !this.mesh[E.mesh]?.file) return null;
    const M = this.mesh[E.mesh], parts = [], ms = meshes(await bytes(M.file));
    for (const [i, m] of ms.entries()) {
      const look = M.look.find(l => l.name === m.name) || M.look[Math.min(i, M.look.length - 1)];
      if (!look?.tex[0]) continue;
      parts.push({ m, look, skin: skinner(m), shapes: {} });
    }
    await Promise.all(E.attrs.filter(a => a.shape && M.shapes[a.shape]).map(async a => {
      const b = meshes(await bytes(M.shapes[a.shape]));
      parts.forEach(p => { const x = b.find(y => y.n === p.m.n && y.name.split('_bs')[0] === p.m.name) || b.find(y => y.n === p.m.n); if (x) p.shapes[a.name] = delta(x.p, p.m.p); });
    }));
    return { name, parts, interval: E.interval };
  }

  /** slider settings -> strength of each of the head's attributes, and the painted layers */
  attributes(dna, sex, age) {
    const att = {}, decals = [], G = this.genes;
    for (const g in dna) {
      const e = G.morph[g]?.[dna[g][0]]?.[sex]; if (!e) continue;
      const x = dna[g][1] / 255;
      for (const s of e.set) { let y = interp(s.pts, x); const f = G.ageFactor(s.age, age); y = G.ageMode[s.age] === 'add' ? y + f : y * f; att[s.attr] = (att[s.attr] || 0) + y; }
      for (const d of e.decal) { const a = interp(d.alpha, x) * (d.age ? Math.min(1, G.ageFactor(d.age, age)) : 1); if (a > .002) decals.push({ ...d, a }); }
    }
    decals.sort((a, b) => a.post - b.post || a.pr - b.pr);
    return { att, decals };
  }
  /** bone movements for these attributes: name -> 3x4 change */
  pose(h, att) {
    const B = {};
    for (const a in att) {
      const an = h.anims[a]; if (!an) continue;
      const x = Math.min(1, Math.max(0, .5 + att[a])) * (an.n - 1), i = Math.min(Math.floor(x), an.n - 2), f = x - i;
      for (const { name, d } of an.moved) { const o = B[name] || (B[name] = new Float64Array(12)), p = d[i], q = d[i + 1]; for (let k = 0; k < 12; k++) o[k] += p[k] * (1 - f) + q[k] * f; }
    }
    return B;
  }
  worn(dna, sex) {
    const out = [];
    for (const g of ['hairstyles', 'beards', 'mustaches', 'props']) { const v = dna[g]; if (!v) continue; const a = this.genes.pick(g, v[0], v[1], sex); for (const e of this.genes.entity[a] || []) out.push({ gene: g, ent: e }); }
    return out;
  }
  complexion(dna, sex) { const G = this.genes.morph.gene_complexion || {}; return (G[dna.gene_complexion?.[0]] || Object.values(G)[0])?.[sex].tex; }
}
function delta(a, b) { const ix = [], v = []; for (let i = 0; i < b.length; i += 3) { const x = a[i] - b[i], y = a[i + 1] - b[i + 1], z = a[i + 2] - b[i + 2]; if (Math.abs(x) + Math.abs(y) + Math.abs(z) > 1e-5) { ix.push(i); v.push(x, y, z); } } return { ix: Int32Array.from(ix), v: Float32Array.from(v) }; }
function skinner(m) {
  if (!m.ix) return null;
  const k = m.ix.length / m.n, w = Float32Array.from(m.w);
  for (let i = 0; i < m.n; i++) { let s = 0; for (let j = 0; j < k; j++) { if (m.ix[i * k + j] < 0) w[i * k + j] = 0; s += w[i * k + j]; } for (let j = 0; j < k; j++) w[i * k + j] /= s || 1; }
  return { k, w };
}
/** moved vertex positions of a mesh part */
export function deform(part, att, B) {
  const { m, shapes, skin } = part, p = Float32Array.from(m.p), o = m.p;
  for (const a in shapes) { const y = att[a]; if (!y) continue; const { ix, v } = shapes[a]; for (let i = 0, j = 0; i < ix.length; i++, j += 3) { const q = ix[i]; p[q] += v[j] * y; p[q + 1] += v[j + 1] * y; p[q + 2] += v[j + 2] * y; } }
  if (!skin) return p;
  const M = m.bones.map(b => B[b]), { k, w } = skin;
  for (let i = 0; i < m.n; i++) {
    const x = o[i * 3], y = o[i * 3 + 1], z = o[i * 3 + 2];
    for (let j = 0; j < k; j++) { const c = w[i * k + j], t = c && M[m.ix[i * k + j]]; if (!t) continue; p[i * 3] += c * (t[0] * x + t[1] * y + t[2] * z + t[3]); p[i * 3 + 1] += c * (t[4] * x + t[5] * y + t[6] * z + t[7]); p[i * 3 + 2] += c * (t[8] * x + t[9] * y + t[10] * z + t[11]); }
  }
  return p;
}
export function normals(p, tri, weld) {
  const n = new Float32Array(p.length);
  for (let t = 0; t < tri.length; t += 3) {
    const a = tri[t] * 3, b = tri[t + 1] * 3, c = tri[t + 2] * 3, ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2];
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
    for (let k = 0; k < 3; k++) { const i = weld[tri[t + k]] * 3; n[i] += x; n[i + 1] += y; n[i + 2] += z; }
  }
  const o = new Float32Array(p.length);
  for (let i = 0; i < weld.length; i++) { const j = weld[i] * 3, l = Math.hypot(n[j], n[j + 1], n[j + 2]) || 1; o[i * 3] = n[j] / l; o[i * 3 + 1] = n[j + 1] / l; o[i * 3 + 2] = n[j + 2] / l; }
  return o;
}
