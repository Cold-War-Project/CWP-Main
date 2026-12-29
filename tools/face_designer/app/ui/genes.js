// The gene database (what each slider does) and the DNA text and string formats.
import { parse, get } from './pdx.js';

export const COLORS = ['hair_color', 'skin_color', 'eye_color'];
const isL = Array.isArray;
export function interp(p, x) {
  if (x <= p[0][0]) return p[0][1];
  for (let i = 1; i < p.length; i++) if (x <= p[i][0]) { const [a, b] = p[i - 1], [c, d] = p[i]; return c > a ? b + (d - b) * (x - a) / (c - a) : d; }
  return p[p.length - 1][1];
}

export class Genes {
  /** files: {path: text} of common/genes; accessories: same for gfx/portraits/accessories */
  constructor(files, accessories) {
    this.vars = {}; this.morph = {}; this.acc = {}; this.order = []; this.index = {}; this.ages = {}; this.ageMode = {};
    const num = v => v[0] === '@' ? this.vars[v] : +v;
    const curve = c => c.map(e => [num(e[1][0][1]), num(e[1][1][1])]);
    const names = Object.keys(files).sort();
    for (const f of names) {
      const t = parse(files[f]);
      for (const [k, v] of t) if (k && k[0] === '@') this.vars[k] = +v;
      for (const [k, v] of get(t, 'age_presets', [])) if (isL(v)) { this.ages[k] = curve(get(v, 'curve')); this.ageMode[k] = get(v, 'mode'); }
      for (const [g, ts] of get(t, 'morph_genes', [])) {
        if (!isL(ts)) continue;
        this.note(g, ts); const G = this.morph[g] = {};
        for (const [name, b] of ts) {
          if (!isL(b)) continue;
          const e = {};
          for (const sex of ['male', 'female']) {
            let s = get(b, sex); if (s === 'male') s = get(b, 'male'); if (!isL(s)) s = [];
            const set = [], decal = []; let tex = null;
            for (const [a, v] of s) {
              if (a === 'setting') {
                const c = get(v, 'curve'), m = get(v, 'value');
                set.push({ attr: get(v, 'attribute'), pts: c ? curve(c) : [[0, num(get(m, 'min'))], [1, num(get(m, 'max'))]], age: get(v, 'age') });
              } else if (a === 'decal') {
                const tx = get(v, 'textures', []), bm = get(v, 'blend_modes', []), ac = get(v, 'alpha_curve'), ag = get(v, 'age');
                if (get(v, 'body_part', 'head') !== 'head') continue;
                decal.push({ pr: +get(v, 'priority', 0), tex: ['diffuse', 'normal', 'properties'].map(k => get(tx, k) || null), mode: ['diffuse', 'normal', 'properties'].map(k => get(bm, k) || 'overlay'),
                  alpha: ac ? curve(ac) : [[0, 0], [1, 1]], age: isL(ag) ? curve(get(ag, 'curve')) : ag, post: get(v, 'decal_apply_order') === 'post_skin_color' });
              } else if (a === 'texture_override') tex = ['diffuse', 'normal', 'specular'].map(k => get(v, k));
            }
            e[sex] = { set, decal, tex };
          }
          G[name] = e;
        }
      }
      for (const [g, ts] of get(t, 'accessory_genes', [])) {
        if (!isL(ts)) continue;
        this.note(g, ts); const G = this.acc[g] = {};
        for (const [name, b] of ts) {
          if (!isL(b)) continue;
          G[name] = {};
          for (const sex of ['male', 'female']) {
            let s = get(b, sex); if (typeof s === 'string') s = get(b, s);
            G[name][sex] = (isL(s) ? s : []).filter(([w, a]) => w && /^[\d.]+$/.test(w) && typeof a === 'string').map(([w, a]) => [+w, a]);
          }
        }
      }
    }
    this.entity = {}; // accessory name -> entity names worn on the head
    for (const f of Object.keys(accessories)) for (const [k, v] of parse(accessories[f])) {
      if (!isL(v)) continue;
      const es = v.filter(e => e[0] === 'entity' && !get(e[1], 'required_tags') && get(e[1], 'shared_pose_entity') === 'head' && get(e[1], 'entity')).map(e => get(e[1], 'entity'));
      if (es.length) this.entity[k] = es;
    }
  }
  note(g, ts) { if (!this.index[g]) this.order.push(g); this.index[g] = Object.fromEntries(ts.filter(e => isL(e[1])).map(e => [e[0], +get(e[1], 'index', 0)])); }
  ageFactor(preset, age) { return !preset ? 1 : isL(preset) ? interp(preset, age / 100) : this.ages[preset] ? interp(this.ages[preset], age / 100) : 1; }

  /** the accessory a value picks inside a template (weights share out 0-255) */
  pick(gene, tpl, val, sex) {
    const L = this.acc[gene]?.[tpl]?.[sex] || []; if (!L.length) return null;
    const x = val / 255 * L.reduce((s, e) => s + e[0], 0); let c = 0;
    for (const [w, a] of L) { c += w; if (x <= c) return a; }
    return L[L.length - 1][1];
  }
  /** every different thing a gene can put on the head: [{name, tpl, val}] */
  choices(gene, sex) {
    const seen = new Set(), out = [];
    for (const [tpl, v] of Object.entries(this.acc[gene] || {})) {
      const L = v[sex], tot = L.reduce((s, e) => s + e[0], 0); let c = 0;
      for (const [w, a] of L) {
        const val = Math.round((c + w / 2) / tot * 255); c += w;
        if (seen.has(a) || !this.entity[a] || this.pick(gene, tpl, val, sex) !== a) continue;
        seen.add(a); out.push({ name: a, tpl, val });
      }
    }
    return out;
  }
  firstTemplate(g) { return Object.keys(this.morph[g] || this.acc[g])[0]; }

  neutral(sex) {
    const d = { hair_color: [76, 230], skin_color: [115, 30], eye_color: [60, 215] };
    for (const g of this.order) d[g] = [this.firstTemplate(g), this.acc[g] ? 0 : 127];
    const set = (g, t, v) => { if (this.morph[g]?.[t] || this.acc[g]?.[t]) d[g] = [t, v]; };
    set('gene_asian_east', 'asian_east', 0); set('gene_age', 'no_aging', 127);
    set('gene_bs_body_type', 'body_fat_head_fat_medium', 110); set('gene_eyebrows_shape', 'avg_spacing_avg_thickness', 140); set('gene_eyebrows_fullness', 'layer_2_avg_thickness', 140);
    for (const g of ['gene_old_ears', 'gene_old_eyes', 'gene_old_forehead', 'gene_old_mouth', 'gene_old_nose']) if (d[g]) d[g][1] = 120;
    for (const g of ['gene_stubble', 'gene_crowfeet', 'gene_frown', 'gene_surprise', 'gene_face_dacals', 'gene_complexion']) if (d[g]) d[g][1] = sex === 'male' && g === 'gene_stubble' ? 40 : 0;
    set('hairstyles', 'no_hairstyles', 0); set('beards', 'no_beard', 0); set('mustaches', 'no_mustache', 0); set('props', 'no_prop', 0);
    return d;
  }

  /** all DNA entries in a file: "key = { portrait_info = { genes = {...} } }", a bare genes block, or dna strings */
  read(text, sexHint) {
    const out = [], t = parse(text), sexes = {}; for (const m of text.matchAll(/^[ \t]*# Leader Face Designer: (male|female)\b[^\n]*\n\s*(\w+)\s*=/gm)) sexes[m[2]] = m[1];
    const fromGenes = (key, g) => {
      const d = this.neutral(sexHint || 'male'), skipped = []; let n = 0;
      for (const [k, v] of g) {
        if (!isL(v)) continue;
        const z = v.map(e => e[1]);
        if (COLORS.includes(k)) { if (z.length >= 2 && z.slice(0, 2).every(x => byte(x) != null)) { d[k] = [byte(z[0]), byte(z[1])]; n++; } }
        else if (this.index[k]) { if (this.index[k][z[0]] !== undefined && byte(z[1]) != null) { d[k] = [z[0], byte(z[1])]; n++; } else skipped.push(k); }
        else if (/^gene_/.test(k) && k !== 'gene_shrink_body') skipped.push(k);
      }
      if (n) out.push({ key, dna: d, skipped });
    };
    const visit = (key, l) => {
      const pi = get(l, 'portrait_info'), g = get(isL(pi) ? pi : l, 'genes'), s = get(l, 'dna');
      if (isL(g)) fromGenes(key, g);
      else if (typeof s === 'string' && s.length > 40) { const d = this.fromString(s); if (d) out.push({ key, dna: d, skipped: [] }); }
    };
    for (const [k, v] of t) if (k && isL(v) && k !== 'genes') visit(k, v);
    if (!out.length) visit('', t);
    if (!out.length) fromGenes('', t);
    if (!out.length) { const m = /[A-Za-z0-9+/]{200,}=*/.exec(text.replace(/\s+/g, m => m.includes('\n') ? '\n' : '')), d = m && this.fromString(m[0]); if (d) out.push({ key: '', dna: d, skipped: [] }); }
    for (const e of out) e.sex = sexes[e.key]; return out;
  }
  /** the game's short form: 3 colors, then every gene in file order, each as two pairs of bytes */
  fromString(s) {
    let b; try { b = Uint8Array.from(atob(s.trim()), c => c.charCodeAt(0)); } catch { return null; }
    let genes = this.order;
    if (b.length === 12 + 4 * (genes.length - 1)) genes = genes.filter(g => g !== 'gene_asian_east'); // strings from before that slider existed
    if (b.length !== 12 + 4 * genes.length) return null;
    const d = this.neutral('male'); COLORS.forEach((c, i) => { d[c] = [b[i * 4], b[i * 4 + 1]]; });
    for (let i = 0; i < genes.length; i++) {
      const g = genes[i], o = 12 + 4 * i, t = Object.keys(this.index[g]).find(k => this.index[g][k] === b[o]);
      if (t === undefined) return null;
      d[g] = [t, b[o + 1]];
    }
    return d;
  }
  toString(d) {
    const b = []; for (const c of COLORS) b.push(...d[c], ...d[c]);
    for (const g of this.order) { const p = [this.index[g][d[g][0]] ?? 0, d[g][1]]; b.push(...p, ...p); }
    return btoa(String.fromCharCode(...b));
  }
  /** the comment carries what DNA itself cannot say, for reading the file back */
  toText(key, d, sex) {
    const l = [`# Leader Face Designer: ${sex}${sex === 'female' ? '. Her character template also needs the line female = yes' : ''}`, `${key} = {`, '\tportrait_info = {', '\t\tgenes = {'];
    for (const c of COLORS) l.push(`\t\t\t${c}={ ${d[c].join(' ')} ${d[c].join(' ')} }`);
    for (const g of this.order) l.push(`\t\t\t${g}={ "${d[g][0]}" ${d[g][1]} "${d[g][0]}" ${d[g][1]} }`);
    return l.concat('\t\t}', '\t}', '\tenabled = yes', '}', '').join('\n');
  }
  /** a row for the Cold War Project's tools/portraits/faces.tsv */
  toRow(key, d, sex) {
    const p = [...COLORS, ...this.order].map(g => `gene_${d[g][0]}` === g ? `${d[g][0]}:${d[g][1]}` : `${g}=${d[g][0]}:${d[g][1]}`);
    return `${key}\t\t${sex[0]}\t${p.join(' ')}`;
  }
}
function byte(s) { return /^\d{1,3}$/.test(s) && +s <= 255 ? +s : null; }
