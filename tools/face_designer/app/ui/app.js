import { Model } from './model.js';
import { View } from './view.js';
import { Solver } from './solver.js';
import { COLORS } from './genes.js';

const $ = s => document.querySelector(s);
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
let M, G, V, S, known = [], thumbs, st, face = null, photo = null, section = 'Photo';
const cam = { yaw: 18, pitch: 0, zoom: .92, x: 0, y: 0 };

// ---------------------------------------------------------------- which slider goes where, and what it is called
const PARTS = [
  ['Photo'], ['Hair', 'hairstyles'], ['Facial hair', 'beards', 'mustaches', 'gene_stubble'], ['Glasses', 'props'], ['Colors'], null,
  ['Head', /^gene_(asian|head)/], ['Forehead and brows', /^gene_(forehead|eyebrows)/], ['Eyes', /^gene_eye_/], ['Nose', /^gene_nose/], ['Mouth', /^gene_mouth/], ['Cheeks', /^gene_cheek/], ['Jaw and chin', /^gene_(jaw|chin)/], ['Ears', /^gene_ear/], ['Neck and build', /^gene_(neck|bs_body|height)/], ['Age and skin', /^gene_(age|old|complexion|crowfeet|face|frown|surprise)/], null, ['Other', null],
];
const NAMES = { gene_asian_east: 'East Asian features', gene_head_profile: 'Head profile', gene_forehead_brow_forward: 'Brow ridge', gene_eyebrows_shape: 'Eyebrow shape', gene_eyebrows_fullness: 'Eyebrow fullness', gene_eye_shut: 'Eyes narrowed', gene_eye_corner_def: 'Eye corner definition', gene_eye_corner_depth_min: 'Eye corner depth',
  gene_nose_hawk: 'Hooked nose', gene_nose_ridge_def: 'Ridge definition', gene_nose_ridge_def_min: 'Ridge flatness', gene_bs_body_type: 'Weight', gene_height: 'Body height', gene_age: 'Aging', gene_face_dacals: 'Face marks', gene_crowfeet: 'Crow\u2019s feet', gene_surprise: 'Forehead lines', gene_frown: 'Frown lines', gene_stubble: 'Stubble', gene_cheek_prom: 'Cheek prominence', gene_complexion: 'Complexion' };
const HINTS = { gene_height: 'Not visible here: the preview shows only the head.', gene_age: 'The \u201cOld\u201d settings also turn hair gray from about age 50. \u201cNo aging\u201d keeps the hair color you choose.' };
const nice = s => { s = s.replace(/^gene_/, '').replace(/_/g, ' ').replace(/\bdef\b/, 'definition').replace(/\bphiltrum\b/, 'philtrum').replace(/\b0(\d)\b/g, '$1').trim(); return s[0].toUpperCase() + s.slice(1); };
const label = (g, part) => { if (NAMES[g]) return NAMES[g]; const s = nice(g), w = { Nose: 'Nose ', Mouth: 'Mouth ', Cheeks: 'Cheek ', Ears: 'Ear ', Eyes: 'Eye ', Head: 'Head ' }[part]; return w && s.startsWith(w) && s.length > w.length + 3 && !/^(size|width|height|length|forward|angle|curve|depth|out|distance)$/.test(s.slice(w.length)) ? nice(s.slice(w.length)) : s; };
const genesOf = p => { const t = p.slice(1); if (t[0] === null) { const used = new Set(PARTS.filter(q => q && q !== p).flatMap(genesOf)); return G.order.filter(g => !used.has(g) && G.morph[g]); } return G.order.filter(g => t.some(x => x instanceof RegExp ? x.test(g) : x === g)); };
const emptyTemplate = g => Object.keys(G.acc[g]).find(t => /^no_/.test(t)) || Object.keys(G.acc[g])[0];

// ---------------------------------------------------------------- state, undo, drawing
let past = [], future = [], shot = '';
const snap = () => JSON.stringify({ sex: st.sex, key: st.key, dna: st.dna });
function commit() { const s = snap(); if (s !== shot) { past.push(shot); if (past.length > 200) past.shift(); future = []; shot = s; } buttons(); save(); }
function restore(from, to) { if (!from.length) return; to.push(shot); shot = from.pop(); Object.assign(st, JSON.parse(shot)); refresh(); }
const save = () => { try { localStorage.setItem('face', JSON.stringify(st)); } catch { /* full: the work is still on screen */ } };
const buttons = () => { $('#undo').disabled = !past.length; $('#redo').disabled = !future.length; };
function refresh() { buttons(); save(); $('#key').value = st.key; $('#age').value = st.age; $('#ageout').value = st.age; document.querySelectorAll('#sex button').forEach(b => { const on = b.dataset.v === st.sex; b.classList.toggle('on', on); b.setAttribute('aria-checked', on); }); panel(); redraw(); }

let busy = false, again = false;
async function redraw() {
  if (busy) { again = true; return; } busy = true;
  try { do { again = false; face = await V.prepare(st.dna, st.sex, st.age); show(); } while (again); } catch (e) { console.error(e); toast('Couldn\u2019t draw this face: ' + e.message); } finally { busy = false; }
}
let queued = false;
const show = () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; if (face) V.show(face, cam); }); } };
function toast(t, ms = 4500) { const e = $('#toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toast.t); toast.t = setTimeout(() => e.classList.remove('on'), ms); }

// ---------------------------------------------------------------- panels
function panel() {
  const p = $('#panel'), top = p.dataset.s === section ? p.scrollTop : 0; p.dataset.s = section; p.textContent = ''; thumbs.stop();
  document.querySelectorAll('#nav button').forEach(b => { b.classList.toggle('on', b.textContent === section); b.setAttribute('aria-current', b.textContent === section); });
  const part = PARTS.find(q => q && q[0] === section), genes = section === 'Photo' || section === 'Colors' ? [] : genesOf(part), h = el('h2', {}, section); p.append(h);
  if (section === 'Photo') photoPanel(p); else if (section === 'Colors') for (const c of ['skin_color', 'eye_color', 'hair_color']) picker(p, c);
  else h.append(el('button', { textContent: 'Reset', onclick: () => { const n = G.neutral(st.sex); for (const g of genes) st.dna[g] = n[g]; commit(); panel(); redraw(); } }));
  for (const g of genes) { if (G.acc[g]) grid(p, g, genes.length > 1); else slider(p, g); if (g === 'hairstyles') picker(p, 'hair_color'); }
  p.scrollTop = top;
}
function slider(p, g) {
  const v = st.dna[g], id = 's_' + g, n = el('input', { type: 'number', min: 0, max: 255, value: Math.round(v[1]) }), r = el('input', { type: 'range', id, min: 0, max: 255, value: v[1] }), T = Object.keys(G.morph[g]);
  const set = (x, done) => { photo?.hand.add(g); x = clamp(Math.round(+x) || 0, 0, 255); st.dna[g] = [st.dna[g][0], x]; r.value = x; if (document.activeElement !== n || done) n.value = x; redraw(); if (done) commit(); };
  n.setAttribute('aria-label', label(g, section) + ', value'); r.oninput = () => set(r.value); r.onchange = () => set(r.value, true); n.oninput = () => set(n.value); n.onchange = () => set(n.value, true);
  const lab = el('label', { htmlFor: id, textContent: label(g, section), title: 'Double-click to reset' }); lab.ondblclick = () => { st.dna[g] = G.neutral(st.sex)[g]; commit(); panel(); redraw(); };
  const row = el('div', { className: 'row' }, el('div', { className: 'top' }, lab, n), r);
  if (T.length > 1) { const s = el('select', {}, ...T.map(t => el('option', { value: t, textContent: nice(t), selected: t === v[0] }))); s.setAttribute('aria-label', label(g, section) + ', type'); s.onchange = () => { st.dna[g] = [s.value, st.dna[g][1]]; commit(); redraw(); }; row.append(s); }
  if (HINTS[g]) row.append(el('p', { className: 'hint', textContent: HINTS[g] })); p.append(row);
}
const WORN = /glass|lenc|monocle|pince|lorgnette/i;
function grid(p, g, title) {
  if (title) p.append(el('h3', { textContent: { beards: 'Beard', mustaches: 'Moustache' }[g] || nice(g) }));
  const list = G.choices(g, st.sex).filter(c => !/art_test/.test(c.name) && !(st.sex === 'female' && /^(beards|mustaches)$/.test(g)) && (g !== 'props' || WORN.test(c.name))), now = G.pick(g, st.dna[g][0], st.dna[g][1], st.sex), box = el('div', { className: 'grid' });
  const pick = (tpl, val) => { st.dna[g] = [tpl, val]; commit(); panel(); redraw(); };
  const none = el('button', { textContent: 'None', onclick: () => pick(emptyTemplate(g), 0) }); none.classList.toggle('on', !G.entity[now]); box.append(none);
  for (const c of list) { const cv = el('canvas', { width: 160, height: 160 }), b = el('button', { title: nice(c.name.replace(/^(fe)?male_/, '')), onclick: () => pick(c.tpl, c.val) }, cv); b.setAttribute('aria-label', b.title); b.classList.toggle('on', c.name === now); box.append(b); thumbs.add(cv, g, c, st.sex); }
  p.append(box); if (st.sex === 'female' && !list.length) p.append(el('p', { className: 'hint', textContent: 'The game has none of these for women.' }));
}
/** small pictures of hair, beards and glasses, drawn one by one while nothing else is happening */
class Thumbs {
  constructor() { this.q = []; this.done = new Map(); this.on = false; }
  stop() { this.q = []; }
  add(cv, g, c, sex) { const k = sex + c.name, im = this.done.get(k); if (im) cv.getContext('2d').putImageData(im, 0, 0); else { this.q.push([cv, g, c, sex, k]); this.run(); } }
  async run() {
    if (this.on) return; this.on = true;
    while (this.q.length) {
      const [cv, g, c, sex, k] = this.q.shift(); await new Promise(r => setTimeout(r)); while (busy) await new Promise(r => setTimeout(r, 15));
      try { const d = { ...G.neutral(sex), hair_color: [76, 210], [g]: [c.tpl, c.val] }, f = await V.prepare(d, sex, 35), im = V.image(f, 160, { yaw: 24, zoom: g === 'hairstyles' ? .88 : 1.3, y: g === 'hairstyles' ? -2 : g === 'props' ? 0 : 3 }); this.done.set(k, im); cv.getContext('2d').putImageData(im, 0, 0); if (face) show(); } catch (e) { console.error(c.name, e); }
    }
    this.on = false;
  }
}
function picker(p, c) {
  const k = c.split('_')[0], a = V.pal[k], cv = el('canvas', { width: a.w, height: a.h }), im = new ImageData(a.w, a.h), dot = el('i'), box = el('div', { className: 'pal', tabIndex: 0 }, cv, dot), lift = { skin: .72, hair: .62, eye: .9 }[k];
  for (let i = 0; i < im.data.length; i += 4) { for (let j = 0; j < 3; j++) im.data[i + j] = 255 * ((a.data[i + j] / 255) ** (1 / 2.2)) * lift; im.data[i + 3] = 255; }
  cv.getContext('2d').putImageData(im, 0, 0); box.setAttribute('role', 'application'); box.setAttribute('aria-label', nice(c) + '. Drag, or use the arrow keys.');
  const mark = () => { dot.style.left = st.dna[c][0] / 255 * 100 + '%'; dot.style.top = st.dna[c][1] / 255 * 100 + '%'; }, set = (x, y) => { st.dna[c] = [clamp(Math.round(x), 0, 255), clamp(Math.round(y), 0, 255)]; mark(); redraw(); }; mark();
  const at = e => { const r = cv.getBoundingClientRect(); set((e.clientX - r.left) / r.width * 255, (e.clientY - r.top) / r.height * 255); };
  box.onpointerdown = e => { box.setPointerCapture(e.pointerId); at(e); box.onpointermove = at; }; box.onpointerup = box.onpointercancel = () => { box.onpointermove = null; commit(); };
  box.onkeydown = e => { const d = { ArrowLeft: [-3, 0], ArrowRight: [3, 0], ArrowUp: [0, -3], ArrowDown: [0, 3] }[e.key]; if (d) { e.preventDefault(); set(st.dna[c][0] + d[0], st.dna[c][1] + d[1]); } }; box.onkeyup = e => { if (e.key.startsWith('Arrow')) commit(); };
  p.append(el('h3', { textContent: nice(c) }), box);
}

// ---------------------------------------------------------------- photo
function photoPanel(p) {
  const file = el('input', { type: 'file', accept: 'image/*', hidden: true, onchange: () => file.files[0] && usePhoto(file.files[0]) });
  p.append(el('div', { className: 'drop' }, el('p', { textContent: 'Drop a photo of the person here. A sharp one, looking at the camera, works best.' }), el('button', { textContent: photo ? 'Choose another photo…' : 'Choose photo…', className: photo ? '' : 'main', onclick: () => file.click() }), file));
  photoPanel.pick = () => file.click();
  if (photo) {
    if (photo.busy) p.append(el('p', { textContent: 'Shaping the face…' }), el('progress', { value: photo.at || 0, max: 1, id: 'prog' }));
    else {
      for (const t of photo.notes || []) p.append(el('p', { className: 'hint' + (t[1] ? ' warn' : ''), textContent: t[0] }));
      if (photo.fit) {
        const r = el('input', { type: 'range', min: 0, max: 200, step: 5, value: photo.strength, id: 'strength' }), o = el('span', { textContent: photo.strength + '%' });
        r.oninput = () => { photo.strength = +r.value; o.textContent = r.value + '%'; applyFit(); redraw(); }; r.onchange = commit;
        p.append(el('div', { className: 'row' }, el('div', { className: 'top' }, el('label', { htmlFor: 'strength', textContent: 'How strongly to follow the photo' }), o), r));
      }
      p.append(el('button', { textContent: 'Shape the face again', title: 'Also undoes what you changed by hand on the shape of the face', onclick: () => { photo.hand.clear(); shape(); } }), ' ', el('button', { textContent: 'Turn photo', onclick: turnPhoto })); if ($('#ref').hidden) p.append(' ', el('button', { textContent: 'Show the photo', onclick: () => { $('#ref').hidden = false; panel(); } }));
    }
    p.append(el('p', { className: 'hint', textContent: 'The photo sets the shape of the face. Choose hair, beard, glasses and colors yourself.' }));
  }
  p.append(el('h3', { textContent: 'No photo?' }), el('button', { textContent: 'Make up a face', onclick: () => { Object.assign(st.dna, S.random()); commit(); redraw(); } }));
}
async function usePhoto(f) {
  let b; try { b = await createImageBitmap(f, { imageOrientation: 'from-image' }); } catch { return toast('That file isn\u2019t a picture this app can read. Try a JPG or PNG.'); }
  const k = Math.min(1, 1400 / Math.max(b.width, b.height)), c = new OffscreenCanvas(Math.max(1, Math.round(b.width * k)), Math.max(1, Math.round(b.height * k))), x = c.getContext('2d', { willReadFrequently: true }); x.fillStyle = '#808080'; x.fillRect(0, 0, c.width, c.height); x.drawImage(b, 0, 0, c.width, c.height);
  photo = { im: x.getImageData(0, 0, c.width, c.height), src: c, strength: 100, hand: new Set() }; section = 'Photo'; $('#ref').hidden = false; drawPhoto(); sized(); await shape();
}
function turnPhoto() {
  const s = photo.src, c = new OffscreenCanvas(s.height, s.width), x = c.getContext('2d', { willReadFrequently: true }); x.translate(c.width, 0); x.rotate(Math.PI / 2); x.drawImage(s, 0, 0);
  photo = { im: x.getImageData(0, 0, c.width, c.height), src: c, strength: photo.strength, hand: photo.hand }; drawPhoto(); shape();
}
function drawPhoto() {
  const c = $('#photo'), x = c.getContext('2d'), { src, fit } = photo; x.fillStyle = '#0d0e0f'; x.fillRect(0, 0, c.width, c.height);
  let w, cx, cy; if (fit) { const [a, b, d, e] = fit.box; w = Math.max(d - a, e - b) * 2; cx = (a + d) / 2; cy = (b + e) / 2 - w * .05; } else { w = Math.max(src.width, src.height); cx = src.width / 2; cy = src.height / 2; }
  x.imageSmoothingQuality = 'high'; const s = c.width / w; x.drawImage(src, (w / 2 - cx) * s, (w / 2 - cy) * s, src.width * s, src.height * s);
}
async function shape() {
  const me = photo; if (!me || me.busy) return; me.busy = true; me.notes = []; panel(); await new Promise(r => setTimeout(r, 30));
  try {
    while (busy) await new Promise(r => setTimeout(r, 15)); const sex = st.sex, r = await S.solve(me.im, sex, v => { me.at = v; const e = $('#prog'); if (e) e.value = v; });
    if (photo !== me) return; me.busy = false; if (st.sex !== sex) { setTimeout(shape); return; }   // switched while this was running
    if (!r) me.notes = [['No face found in this photo. Try one where the whole face is visible and larger.', 1]];
    else {
      me.fit = r; me.sex = sex; if (r.faces > 1) me.notes.push([`${r.faces} faces found. The largest one was used.`]);
      if (Math.abs(r.roll) > 40) me.notes.push(['The photo seems to lie on its side. Turn it for a better match.', 1]); else if (r.turn > 22) me.notes.push(['The head is turned well to the side here, so one half of the face is a guess.', 1]); else if (r.size < 90) me.notes.push(['The face is small in this photo, so details are rough.', 1]); else if (r.error > .3) me.notes.push(['This is a loose match. Adjust the sliders by hand or try another photo.', 1]);
      if (r.smile > .6) me.notes.push(['The person is smiling. The mouth and cheeks may need adjusting.']);
      applyFit(); commit(); cam.yaw = r.yaw; cam.pitch = r.pitch; angles(); drawPhoto();
    }
  } catch (e) { console.error(e); me.notes = [['Matching the photo failed: ' + e.message, 1]]; } finally { me.busy = false; }
  panel(); redraw();
}
/** sliders moved by hand stay as they are */
function applyFit() { const { fit, strength, hand } = photo; S.genes.forEach((g, i) => { if (hand.has(g)) return; const m = (S.mean[i] + 1) * 127.5; st.dna[g] = [fit.dna[g][0], Math.round(clamp(m + (fit.dna[g][1] - m) * strength / 100, 0, 255))]; }); }

// ---------------------------------------------------------------- open and export
function dialog(title, ...kids) { const d = $('#dlg'); d.textContent = ''; d.append(el('h2', { textContent: title }), ...kids); if (!d.open) d.showModal(); return d; }
const close = () => $('#dlg').close();
let women = new Set();
function take(e, w = women, mine = true) {
  const sex = e.sex || (w.has(e.key) ? 'female' : mine ? '' : 'male');   // for the game's own characters the list of women is complete
  st.dna = e.dna; if (e.key) st.key = e.key; if (sex) st.sex = sex; commit(); section = section === 'Photo' ? 'Head' : section; if (photo) { photo = null; $('#ref').hidden = true; sized(); angles(); } refresh(); close(); if (!sex) toast('This DNA doesn\u2019t say if it\u2019s a man or a woman. If the face looks wrong, switch at the top.', 6000);
  if (e.skipped.length) toast(`${e.skipped.length} setting${e.skipped.length > 1 ? 's' : ''} in this DNA ${e.skipped.length > 1 ? 'aren\u2019t' : 'isn\u2019t'} known to your version of the game and ${e.skipped.length > 1 ? 'were' : 'was'} left out.`, 6000);
}
function openDialog() {
  const q = el('input', { placeholder: 'Search', type: 'search', style: 'width:100%' }), list = el('div', { className: 'list' }); let from = known, w = women;
  q.setAttribute('aria-label', 'Search the characters');
  const fill = () => { const t = q.value.toLowerCase().replace(/[\s_]+/g, '_'), hit = from.filter(e => e.key.toLowerCase().includes(t)).slice(0, 700); list.replaceChildren(...hit.map(e => el('button', { textContent: nice(e.key.replace(/^dna_/, '')).replace(/ (\w)/g, m => m.toUpperCase()).replace(/ (Ii|Iii|Iv|Vi|Vii|Viii|Ix)\b/g, m => m.toUpperCase()), title: e.key, onclick: () => take(e, w, from !== known) }))); if (!hit.length) list.append(el('p', { textContent: 'No character by that name.' })); };
  const use = (found, ww) => { if (!found.length) return toast('No portrait DNA found there.'); if (found.length === 1) return take(found[0], ww); from = found; w = ww; q.value = ''; h.textContent = `${found.length} characters in the file. Pick one:`; fill(); };
  const h = el('p', { className: 'hint', textContent: 'Pick one of the game\u2019s historical characters, or open DNA of your own.' }); q.oninput = fill; fill();
  const read = t => G.read(t, st.sex);
  dialog('Open a face', h, q, list, el('div', { className: 'foot' }, el('button', { textContent: 'Open file…', onclick: async () => { const r = await host.openDna(); if (r) use(r.files.flatMap(f => read(f.text)), new Set(r.women)); } }), el('button', { textContent: 'Paste from clipboard', onclick: async () => use(read(await host.paste()), women.size ? new Set() : women) }), el('span', { className: 'grow' }), el('button', { textContent: 'Cancel', onclick: close })));
}
const cleanKey = k => k.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').trim().replace(/[^A-Za-z0-9_]+/g, '_').replace(/^_+|_+$/g, '');
function exportDialog() {
  let kind = 'text'; const key = cleanKey(st.key) || 'dna_new_leader', t = el('textarea', { readOnly: true, spellcheck: false }), note = el('p', { className: 'hint' }), seg = el('div', { className: 'seg' }), saveB = el('button', { textContent: 'Save file…', className: 'main' });
  const kinds = { text: ['DNA entry', () => G.toText(key, st.dna, st.sex), `Save this in your mod\u2019s common/dna_data folder. Then add the line dna = ${key} to the character\u2019s template.` + (st.sex === 'female' ? ' As she is a woman, the template also needs female = yes.' : '')], string: ['DNA string', () => G.toString(st.dna), 'The same face in the game\u2019s short form.'], row: ['faces.tsv row', () => G.toRow(key.replace(/^dna_(cwp_)?/, ''), st.dna, st.sex), 'For the Cold War Project\u2019s tools/portraits/faces.tsv. The first column must be the character template\u2019s key.'] };
  const fill = () => { t.value = kinds[kind][1](); note.textContent = kinds[kind][2]; t.classList.toggle('wrap', kind !== 'text'); saveB.hidden = kind !== 'text'; seg.childNodes.forEach(b => b.classList.toggle('on', b.dataset.k === kind)); t.scrollTop = 0; };
  for (const k in kinds) { const b = el('button', { textContent: kinds[k][0], onclick: () => { kind = k; fill(); } }); b.dataset.k = k; seg.append(b); }
  saveB.onclick = async () => { const r = await host.saveDna(key.replace(/^dna_/, '') + '.txt', t.value); if (r?.error) toast(r.error, 7000); else if (r) { close(); toast('Saved ' + r.path); } };
  dialog('Export DNA', seg, t, note, el('div', { className: 'foot' }, el('button', { textContent: 'Close', onclick: close }), el('button', { textContent: 'Copy', onclick: async () => { await host.copy(t.value); toast('Copied'); } }), saveB)); fill();
}

// ---------------------------------------------------------------- window
function sized() { const c = $('#view'), r = c.getBoundingClientRect(), k = Math.min(devicePixelRatio || 1, 2), w = Math.max(2, Math.round(r.width * k)), h = Math.max(2, Math.round(r.height * k)); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; if (face) V.show(face, cam); } }
const angles = () => document.querySelectorAll('#angles button').forEach(b => { const y = b.dataset.yaw === 'photo' ? photo?.fit?.yaw : +b.dataset.yaw; if (b.dataset.yaw === 'photo') b.hidden = !photo?.fit; b.classList.toggle('on', y != null && Math.abs(cam.yaw - y) < .5 && (b.dataset.yaw === 'photo' || cam.pitch === 0)); });
const COMMANDS = {
  new: () => { st.dna = G.neutral(st.sex); st.key = 'dna_new_leader'; photo = null; $('#ref').hidden = true; sized(); angles(); commit(); refresh(); }, open: openDialog, export: exportDialog,
  photo: () => { section = 'Photo'; panel(); photoPanel.pick(); }, undo: () => restore(past, future), redo: () => restore(future, past), gamefolder: async () => { const r = await host.pickGame(); if (r.error) toast(r.error, 7000); else if (r.game) location.reload(); },
};
function wire() {
  for (const b of ['undo', 'redo', 'new', 'open', 'export']) $('#' + b).onclick = COMMANDS[b];
  host.onCommand(c => { if (!st) return c === 'gamefolder' && $('#pick').click(); const a = document.activeElement; if ((c === 'undo' || c === 'redo') && a?.matches('input:not([type=range]),textarea')) return document.execCommand(c); if ($('#dlg').open && c !== 'gamefolder') return; COMMANDS[c]?.(); });
  $('#key').oninput = e => { st.key = e.target.value; save(); }; $('#key').onchange = e => { if (e.target.value.trim() && !cleanKey(e.target.value)) toast('The game\u2019s keys can only use the letters A to Z, digits and _. Write the name in those.', 6000); st.key = e.target.value = cleanKey(e.target.value) || 'dna_new_leader'; commit(); };
  $('#sex').onclick = e => { const v = e.target.dataset.v; if (!v || v === st.sex) return; st.sex = v; for (const g of ['hairstyles', 'beards', 'mustaches', 'props']) if (st.dna[g] && (!G.entity[G.pick(g, ...st.dna[g], v)] || (v === 'female' && /^(beards|mustaches)$/.test(g)))) st.dna[g] = [emptyTemplate(g), 0]; if (v === 'female' && st.dna.gene_stubble) st.dna.gene_stubble = [st.dna.gene_stubble[0], 0]; commit(); refresh(); if (photo?.fit && photo.sex !== v && !photo.busy) shape(); };
  $('#age').oninput = e => { st.age = +e.target.value; $('#ageout').value = st.age; save(); redraw(); }; $('#hide').onclick = () => { $('#ref').hidden = true; if (section === 'Photo') panel(); };
  $('#angles').onclick = e => { const y = e.target.dataset.yaw; if (y === undefined) return; if (y === 'photo') { cam.yaw = photo.fit.yaw; cam.pitch = photo.fit.pitch; } else { cam.yaw = +y; cam.pitch = 0; } cam.x = cam.y = 0; cam.zoom = .92; angles(); show(); };
  const v = $('#view'); v.onpointerdown = e => { v.setPointerCapture(e.pointerId); v.onpointermove = m => { if (e.button === 0 && !e.shiftKey) { cam.yaw = ((cam.yaw - m.movementX * .4 + 540) % 360) - 180; cam.pitch = clamp(cam.pitch + m.movementY * .3, -50, 50); } else { const k = 33 / Math.min(v.clientWidth, v.clientHeight) / cam.zoom; cam.x += m.movementX * k; cam.y -= m.movementY * k; } angles(); show(); }; };
  v.onpointerup = v.onpointercancel = () => { v.onpointermove = null; }; v.oncontextmenu = e => e.preventDefault(); v.onwheel = e => { e.preventDefault(); cam.zoom = clamp(cam.zoom * Math.exp(-e.deltaY * .0012), .5, 6); show(); };
  v.onkeydown = e => { const d = { ArrowLeft: [6, 0], ArrowRight: [-6, 0], ArrowUp: [0, -4], ArrowDown: [0, 4] }[e.key]; if (d) { e.preventDefault(); cam.yaw += d[0]; cam.pitch = clamp(cam.pitch + d[1], -50, 50); angles(); show(); } else if (e.key === '+' || e.key === '=') { cam.zoom = Math.min(6, cam.zoom * 1.1); show(); } else if (e.key === '-') { cam.zoom = Math.max(.5, cam.zoom / 1.1); show(); } };
  v.addEventListener('webglcontextlost', () => { save(); const last = +sessionStorage.getItem('lost') || 0; sessionStorage.setItem('lost', Date.now()); if (Date.now() - last > 20000) location.reload(); else toast('The graphics driver stopped responding. Your face is saved: close the app and open it again.', 60000); }); new ResizeObserver(sized).observe($('#viewbox'));
  addEventListener('dragover', e => { e.preventDefault(); document.body.classList.add('over'); }); addEventListener('dragleave', e => { if (!e.relatedTarget) document.body.classList.remove('over'); });
  addEventListener('drop', async e => { e.preventDefault(); document.body.classList.remove('over'); const f = e.dataTransfer.files[0]; if (!f || $('#dlg').open) return; if (/\.txt$/i.test(f.name)) { const r = G.read(await f.text(), st.sex); if (!r.length) toast('No portrait DNA found in that file.'); else { if (r.length > 1) toast(`That file holds ${r.length} faces. Opened the first; use Open… to pick another.`, 6000); take(r[0], new Set()); } } else usePhoto(f); });
  $('#nav').append(...PARTS.filter(p => !p || p[0] !== 'Other' || genesOf(p).length).filter((p, i, a) => p || (a[i + 1])).map(p => p ? el('button', { textContent: p[0], onclick: () => { section = p[0]; panel(); $('#panel').scrollTop = 0; } }) : el('hr')));
}
async function begin() {
  const msg = t => { $('#startmsg').textContent = t; };
  $('#pick').onclick = async () => { const r = await host.pickGame(); if (r.error) msg(r.error); else if (r.game) location.reload(); };
  if (!await host.game()) { msg('This app draws faces with the files of your own copy of Victoria 3, and couldn\u2019t find it on this computer. Choose the folder named \u201cVictoria 3\u201d in your Steam library.'); $('#pick').hidden = false; host.onCommand(c => c === 'gamefolder' && $('#pick').click()); return; }
  if (!document.createElement('canvas').getContext('webgl2')) return msg('This app needs WebGL 2 to draw faces, and the graphics driver on this computer doesn\u2019t offer it. Updating the driver usually helps.');
  try {
    const t = await host.gameTexts(); M = new Model(t); G = M.genes; V = new View($('#view'), M); thumbs = new Thumbs(); women = new Set(t.women);
    known = Object.keys(t.dna).sort().flatMap(f => G.read(t.dna[f])).filter(e => e.key).sort((a, b) => a.key.localeCompare(b.key)); S = new Solver(M, V, known.map(e => e.dna));
    let old = null; try { old = JSON.parse(localStorage.getItem('face')); } catch { /* start fresh */ }
    st = { sex: 'male', age: 50, key: 'dna_new_leader', ...(old || {}) }; if (st.sex !== 'female') st.sex = 'male'; st.age = clamp(+st.age || 50, 18, 90); const base = G.neutral(st.sex), dna = {};
    for (const g in base) { const v = old?.dna?.[g]; dna[g] = v && +v[1] >= 0 && +v[1] <= 255 && (COLORS.includes(g) ? +v[0] >= 0 && +v[0] <= 255 : G.index[g][v[0]] !== undefined) ? v : base[g]; } st.dna = dna;
    if (!old && G.acc.hairstyles) { const h = G.choices('hairstyles', 'male').find(c => /european_10/.test(c.name)); if (h) st.dna.hairstyles = [h.tpl, h.val]; }
    face = await V.prepare(st.dna, st.sex, st.age); shot = snap(); $('#app').hidden = false; wire(); sized(); angles(); refresh(); $('#start').hidden = true; window.ready = true;
  } catch (e) { console.error(e); msg('The game\u2019s portrait files couldn\u2019t be read: ' + e.message); $('#pick').hidden = false; }
}
if (window.LFD_DEV !== 1) begin();
