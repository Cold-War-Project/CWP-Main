// Draws a face with WebGL2, following the game's portrait shader: painted layers on the skin, palette colors, soft light.
import { dds } from './pdx.js';
import { bytes, deform, normals } from './model.js';

const BG = `vec3 back(vec2 uv){ float d=distance(uv,vec2(.5,.58)); return mix(vec3(.098,.108,.117),vec3(.022,.024,.027),smoothstep(.05,.8,d)); }`;
const VS = `#version 300 es
layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec4 t; layout(location=3) in vec2 uv;
uniform mat3 R; uniform vec4 cam; uniform vec2 wh; out vec3 N,T,B,Q; out vec2 U; out float H;
void main(){ vec3 q=R*(p-vec3(0.,44.,-1.)); N=R*n; T=R*t.xyz; B=cross(N,T)*t.w; U=uv; Q=q; H=p.y;
 float z=q.z+150.; float s=150./(16.5/cam.x); vec2 c=vec2(-q.x+cam.y*z/150.,q.y+cam.z*z/150.)*s; c.x*=min(1.,wh.y/wh.x); c.y*=min(1.,wh.x/wh.y);
 gl_Position=vec4(c,(z-150.)/60.*z,z); }`;
const LIGHT = `
const float PI=3.14159;
vec3 sky(vec3 n){ float u=n.y*.5+.5; vec3 c=mix(vec3(.20,.17,.15),vec3(.52,.54,.58),smoothstep(0.,1.,u)); return c*(.75+.35*max(0.,-n.z)); }
vec3 shade(vec3 alb,vec3 n,float rough,float spec,float metal,float sss){
 vec3 v=vec3(0.,0.,-1.); n=normalize(n); float r=max(.09,rough*rough); vec3 f0=mix(vec3(.08*spec),alb,metal); vec3 dif=alb*(1.-metal);
 vec3 L[2]; L[0]=normalize(vec3(-.42,.52,-.74)); L[1]=normalize(vec3(.86,.22,.12)); vec3 C[2]; C[0]=vec3(1.28,1.24,1.18)*1.12; C[1]=vec3(1.0,.74,.52)*.75;
 vec3 o=dif*sky(n); float nv=max(.05,dot(n,v)); o+=(f0+(1.-f0)*pow(1.-nv,5.)*.25*(1.-rough))*sky(reflect(-v,n))*.6;
 for(int i=0;i<2;i++){ float d=dot(n,L[i]); float w=.28*sss; vec3 wrap=max(vec3(0.),(vec3(d)+vec3(w,w*.45,w*.35))/(1.+w)); vec3 h=normalize(L[i]+v); float nh=max(0.,dot(n,h)),nl=max(0.,d);
  float a2=r*r,dd=nh*nh*(a2-1.)+1.,D=a2/(PI*dd*dd),k=r*.5,G=1./((nl*(1.-k)+k)*(nv*(1.-k)+k)); vec3 F=f0+(1.-f0)*pow(1.-max(0.,dot(h,v)),5.);
  o+=C[i]*(dif*wrap+min(vec3(4.),D*G*F*.25*nl)); }
 float m=max(alb.r,max(alb.g,alb.b)); o+=alb/max(m,.001)*sss*.12*dif; return o; }
vec3 tone(vec3 c){ c*=1.12; c=c*(1.+c/5.)/(1.+c*.62); return pow(clamp(c,0.,1.),vec3(1./2.2)); }`;
const FS = `#version 300 es
precision highp float; in vec3 N,T,B,Q; in vec2 U; in float H; uniform sampler2D dT,nT,pT; uniform vec3 pal; uniform vec2 iv,res; uniform int kind; uniform vec4 eye; out vec4 o;
${BG}${LIGHT}
void main(){ vec4 d=texture(dT,U),pr=texture(pT,U),nr=texture(nT,U); vec3 ns; float al=1.;
 if(kind==0) ns=nr.xyz*2.-1.; else { ns.x=nr.g*2.-1.; ns.y=1.-nr.a*2.; ns.z=sqrt(max(0.,1.-dot(ns.xy,ns.xy))); }
 vec3 n=normalize(N),g=normalize(T),b=normalize(B);
 if(kind>=2){ vec2 dx=dFdx(U*vec2(textureSize(dT,0))),dy=dFdy(U*vec2(textureSize(dT,0))); float mip=max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy)))); float a=d.a*(1.+mip*.25); al=clamp((a-.5)/max(fwidth(a),1e-4)+.5,0.,1.); if(al<.02) discard; if(n.z>0.){ n=-n; } }
 n=normalize(g*ns.x+b*ns.y+n*ns.z);
 float mask=kind==0?0.:kind==1?d.a:kind==2?nr.b:0.; if(mask>0.) d.rgb=mix(d.rgb,d.rgb*pal,mix(iv.x,iv.y,mask));
 float sss=kind==0?pr.r:0.; vec3 c=shade(d.rgb,n,clamp(pr.a,.05,1.),pr.g,pr.b,sss);
 if(kind==1){ float s=smoothstep(1.1,-.6,Q.y-(Q.x>0.?eye.y:eye.w)); c*=mix(.42,.86,s); }
 c=tone(c); vec3 bg=pow(back(gl_FragCoord.xy/res),vec3(1./2.2)); if(kind<2) c=mix(bg,c,smoothstep(26.5,31.5,H)); o=vec4(c,al); }`;
const QUAD = `#version 300 es
out vec2 U; void main(){ U=vec2(gl_VertexID&1,gl_VertexID>>1)*2.; gl_Position=vec4(U*2.-1.,0.,1.); }`;
const DECAL = `#version 300 es
precision highp float; in vec2 U; uniform sampler2D A,B,C,D,E,F; uniform int first; uniform ivec3 use,mode; uniform float wt; uniform vec3 pal; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2;
vec3 un(vec4 s){ vec3 n; n.xy=vec2(s.g*2.-1.,1.-s.a*2.); n.z=sqrt(max(0.,1.-dot(n.xy,n.xy))); return n; }
vec4 bl(int m,vec4 t,vec4 b,float w){ vec4 r=m==1?b:m==3?t*b:m==0?mix(2.*t*b,1.-2.*(1.-t)*(1.-b),step(.5,t)):mix(2.*t*b,1.-2.*(1.-t)*(1.-b),step(.5,b)); return mix(t,r,w); }
void main(){ vec4 d=texture(A,U),p=texture(C,U); vec3 n;
 if(first==1){ n=un(texture(B,U)); o0=d; o1=vec4(n*.5+.5,1.); o2=p; return; }
 n=texture(B,U).xyz*2.-1.;
 if(first==2){ o0=vec4(mix(d.rgb,d.rgb*pal,d.a),d.a); o1=vec4(n*.5+.5,1.); o2=p; return; }
 float w=wt; if(use.x==1){ vec4 s=texture(D,U); w*=s.a; d.rgb=bl(mode.x,vec4(d.rgb,0.),s,w).rgb; }
 if(use.y==1){ vec4 s=texture(E,U); vec3 q; q.xy=vec2(s.g*2.-1.,1.-s.a*2.); float l=dot(q.xy,q.xy); q.xy*=w*smoothstep(.0004,.0029,l); q.z=sqrt(max(0.,1.-dot(q.xy,q.xy))); vec3 r=mode.y==1?q:vec3(n.xy+q.xy,n.z*q.z); n=normalize(mix(n,r,w)); }
 if(use.z==1) p=bl(mode.z,p,texture(F,U),w);
 o0=d; o1=vec4(n*.5+.5,1.); o2=p; }`;
const BACK = `#version 300 es
precision highp float; in vec2 U; out vec4 o; ${BG} void main(){ o=vec4(pow(back(U),vec3(1./2.2)),1.); }`;
const COPY = `#version 300 es
precision highp float; in vec2 U; uniform sampler2D A; out vec4 o; void main(){ o=vec4(texture(A,U).rgb,1.); }`;
const MODES = { overlay: 0, replace: 1, hard_light: 2, multiply: 3 };
const SKIN = 1024;

export class View {
  constructor(canvas, model) {
    this.canvas = canvas; this.model = model;
    const gl = this.gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, preserveDrawingBuffer: true });
    if (!gl) throw new Error('This computer can\u2019t draw 3D pictures here (WebGL2 is missing). Update the graphics driver and try again.');
    this.main = this.program(VS, FS); this.layer = this.program(QUAD, DECAL); this.back = this.program(QUAD, BACK); this.copy = this.program(QUAD, COPY);
    this.tex = new Map(); this.meshes = new WeakMap(); this.none = gl.createVertexArray(); this.samples = Math.min(4, gl.getParameter(gl.MAX_SAMPLES)); this.targets = new Map(); this.pal = null;
    this.skin = [0, 1].map(() => { const t = [gl.SRGB8_ALPHA8, gl.RGBA8, gl.RGBA8].map(f => this.blank(f, SKIN)), fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); t.forEach((x, i) => gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, x, 0)); gl.drawBuffers([0, 1, 2].map(i => gl.COLOR_ATTACHMENT0 + i)); return { t, fb }; });
    this.skinKey = '';
  }
  program(v, f) {
    const gl = this.gl, p = gl.createProgram();
    for (const [k, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(k); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); } return { p, u };
  }
  blank(f, n) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1 + Math.log2(n), f, n, n); this.filter(); return t; }
  filter() { const gl = this.gl; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); }
  async load(file, srgb) {
    const k = (srgb ? 's:' : 'l:') + file, h = this.tex.get(k); if (h) { h.used = performance.now(); return h.p; }
    const e = { used: performance.now(), t: null };
    e.p = (async () => {
      const gl = this.gl; let im; try { im = dds(await bytes(file)); } catch (err) { console.error(file, err); im = { w: 1, h: 1, data: new Uint8Array([128, 128, 128, 128]) }; }
      const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, srgb ? gl.SRGB8_ALPHA8 : gl.RGBA8, im.w, im.h, 0, gl.RGBA, gl.UNSIGNED_BYTE, im.data); gl.generateMipmap(gl.TEXTURE_2D); this.filter(); e.t = t; return t;
    })();
    this.tex.set(k, e); return e.p;
  }
  /** let go of pictures that have not been used lately */
  trim(max = 70) { const l = [...this.tex].filter(e => e[1].t).sort((a, b) => a[1].used - b[1].used); while (this.tex.size > max && l.length) { const [k, e] = l.shift(); if (performance.now() - e.used < 4000) break; this.gl.deleteTexture(e.t); this.tex.delete(k); } }
  async palettes() {
    if (!this.pal) { this.pal = {}; for (const k of ['skin', 'hair', 'eye']) this.pal[k] = dds(await bytes(`gfx/portraits/${k}_palette.dds`)); }
    return this.pal;
  }
  color(k, [x, y]) { const a = this.pal[k], i = Math.min(a.w - 1, Math.floor(x / 255 * a.w)), j = Math.min(a.h - 1, Math.floor(y / 255 * a.h)); return [0, 1, 2].map(c => a.data[(j * a.w + i) * 4 + c]); }
  // the game multiplies by the palette value as it stands, without gamma: that is why skin and hair look lighter than the palette
  linear(k, v) { return this.color(k, v).map(c => c / 255); }

  /** loads everything a face needs and works out its shape; draw() can then be called for any angle and size */
  async prepare(dna, sex, age, opts = {}) {
    const M = this.model, h = await M.head(sex); await this.palettes();
    const { att, decals } = M.attributes(dna, sex, age), B = M.pose(h, att), p = deform({ m: h.m, shapes: h.shapes, skin: h.skin }, att, B), g = normals(p, h.m.tri, h.weld), n = new Float32Array(p.length);
    for (let i = 0; i < n.length; i += 3) { const x = h.m.nrm[i] + g[i] - h.n0[i], y = h.m.nrm[i + 1] + g[i + 1] - h.n0[i + 1], z = h.m.nrm[i + 2] + g[i + 2] - h.n0[i + 2], l = Math.hypot(x, y, z) || 1; n[i] = x / l; n[i + 1] = y / l; n[i + 2] = z / l; }
    const face = { dna, p, att, items: [], decals: [] };
    const base = M.complexion(dna, sex) || h.look.tex;
    const wornEnts = opts.bare ? [] : M.worn(dna, sex), parts = [{ gene: 'eyes', part: h.eyes }, ...(await Promise.all(wornEnts.map(async w => ({ gene: w.gene, part: await M.part(w.ent).catch(() => null) }))))];
    const jobs = [Promise.all([this.load(base[0], true), this.load(base[1]), this.load(base[2])]).then(t => { face.base = t; })];
    face.decals = decals; decals.forEach(d => jobs.push(Promise.all(d.tex.map((f, i) => f ? this.load(f, i === 0) : null)).then(t => { d.t = t; })));
    face.items.push({ kind: 0, m: h.m, p, n });
    for (const { gene, part } of parts) for (const x of part?.parts || []) {
      const kind = gene === 'eyes' ? 1 : /hair/.test(x.look.shader) ? 2 : 3, it = { kind, m: x.m, p: deform(x, att, B), n: x.m.nrm, iv: part.interval, pal: kind === 1 ? this.linear('eye', dna.eye_color) : this.linear('hair', dna.hair_color) };
      jobs.push(Promise.all([this.load(x.look.tex[0], true), x.look.tex[1] ? this.load(x.look.tex[1]) : this.load(base[1]), x.look.tex[2] ? this.load(x.look.tex[2]) : this.load(base[2])]).then(t => { it.t = t; })); face.items.push(it);
      if (kind === 1) { const c = [0, 0, 0, 0], k = [0, 0]; for (let i = 0; i < it.p.length; i += 3) { const s = it.p[i] > 0 ? 0 : 1; c[s * 2] += it.p[i]; c[s * 2 + 1] += it.p[i + 1]; k[s]++; } face.eye = c.map((v, i) => v / k[i >> 1]); }
    }
    await Promise.all(jobs);
    face.key = JSON.stringify([base, dna.skin_color, decals.map(d => [d.tex, d.a])]); this.trim(); return face;
  }
  bind(unit, t, u) { const gl = this.gl; gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); if (u) gl.uniform1i(u, unit); }
  paint(face) {
    if (face.key === this.skinKey) return; this.skinKey = face.key;
    const gl = this.gl, { p, u } = this.layer; gl.useProgram(p); gl.bindVertexArray(this.none); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.viewport(0, 0, SKIN, SKIN);
    let cur = face.base, k = 0;
    const pass = (first, d) => {
      const o = this.skin[k]; k ^= 1; gl.bindFramebuffer(gl.FRAMEBUFFER, o.fb); ['A', 'B', 'C'].forEach((n, i) => this.bind(i, cur[i], u[n])); ['D', 'E', 'F'].forEach((n, i) => this.bind(3 + i, d?.t[i] || face.base[i], u[n]));
      gl.uniform1i(u.first, first); if (first === 2) gl.uniform3fv(u.pal, this.linear('skin', face.dna.skin_color));
      if (d) { gl.uniform3i(u.use, ...d.t.map(t => t ? 1 : 0)); gl.uniform3i(u.mode, ...d.mode.map(m => MODES[m] ?? 0)); gl.uniform1f(u.wt, d.a); }
      gl.drawArrays(gl.TRIANGLES, 0, 3); cur = o.t; for (let i = 0; i < 3; i++) { this.bind(i, cur[i]); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); }
    };
    this.skin.forEach(s => s.t.forEach(t => { this.bind(0, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); }));
    pass(1); for (const d of face.decals) if (!d.post) pass(0, d); pass(2); for (const d of face.decals) if (d.post) pass(0, d);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); cur.forEach((t, i) => { this.bind(i, t); gl.generateMipmap(gl.TEXTURE_2D); this.filter(); }); this.painted = cur;
  }
  buffers(m) {
    let b = this.meshes.get(m); if (b) return b; const gl = this.gl; b = { vao: gl.createVertexArray(), p: gl.createBuffer(), n: gl.createBuffer() }; gl.bindVertexArray(b.vao);
    const at = (i, buf, d, n) => { gl.bindBuffer(gl.ARRAY_BUFFER, buf); if (d) gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 0, 0); };
    at(0, b.p, null, 3); at(1, b.n, null, 3); at(2, gl.createBuffer(), m.tan, 4); at(3, gl.createBuffer(), m.uv, 2);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.tri, gl.STATIC_DRAW); gl.bindVertexArray(null); this.meshes.set(m, b); return b;
  }
  target(w, h) {
    const k = w + 'x' + h; let t = this.targets.get(k); if (t) return t; const gl = this.gl;
    if (this.targets.size > 5) { for (const x of this.targets.values()) { gl.deleteFramebuffer(x.ms); gl.deleteFramebuffer(x.fb); gl.deleteRenderbuffer(x.c); gl.deleteRenderbuffer(x.z); gl.deleteTexture(x.t); } this.targets.clear(); }
    t = { ms: gl.createFramebuffer(), fb: gl.createFramebuffer(), c: gl.createRenderbuffer(), z: gl.createRenderbuffer(), t: gl.createTexture() };
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.ms); gl.bindRenderbuffer(gl.RENDERBUFFER, t.c); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, this.samples, gl.RGBA8, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, t.c);
    gl.bindRenderbuffer(gl.RENDERBUFFER, t.z); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, this.samples, gl.DEPTH_COMPONENT24, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, t.z);
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.fb); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t.t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.t, 0);
    this.targets.set(k, t); return t;
  }
  /** cam: {yaw, pitch (degrees), zoom, x, y} */
  draw(face, w, h, cam = {}) {
    const gl = this.gl, { yaw = 0, pitch = 0, zoom = 1, x = 0, y = 0 } = cam; this.paint(face); const T = this.target(w, h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, T.ms); gl.viewport(0, 0, w, h); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.useProgram(this.back.p); gl.bindVertexArray(this.none); gl.drawArrays(gl.TRIANGLES, 0, 3);
    const a = yaw * Math.PI / 180, b = pitch * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
    const R = [ca, sb * sa, -cb * sa, 0, cb, sb, sa, -sb * ca, cb * ca]; // column major
    const { p, u } = this.main; gl.useProgram(p); gl.uniformMatrix3fv(u.R, false, R); gl.uniform4f(u.cam, zoom, x, y, 0); gl.uniform2f(u.wh, w, h); gl.uniform2f(u.res, w, h); gl.enable(gl.DEPTH_TEST);
    const e = face.eye || [0, 0, 0, 0], ey = q => cb * (q - 44) - sb * 9; gl.uniform4f(u.eye, 0, ey(e[1]), 0, ey(e[3]));
    for (const it of face.items) {
      const m = this.buffers(it.m); gl.bindVertexArray(m.vao);
      if (m.last !== it.p) { m.last = it.p; gl.bindBuffer(gl.ARRAY_BUFFER, m.p); gl.bufferData(gl.ARRAY_BUFFER, it.p, gl.DYNAMIC_DRAW); gl.bindBuffer(gl.ARRAY_BUFFER, m.n); gl.bufferData(gl.ARRAY_BUFFER, it.n, gl.DYNAMIC_DRAW); }
      const t = it.kind === 0 ? this.painted : it.t; this.bind(0, t[0], u.dT); this.bind(1, t[1], u.nT); this.bind(2, t[2], u.pT);
      gl.uniform1i(u.kind, it.kind); gl.uniform3fv(u.pal, it.pal || [1, 1, 1]); gl.uniform2fv(u.iv, it.iv || [0, 1]);
      if (it.kind >= 2) gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE); else gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);
      gl.drawElements(gl.TRIANGLES, it.m.tri.length, gl.UNSIGNED_INT, 0);
    }
    gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE); gl.bindVertexArray(null);
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, T.ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, T.fb); gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST); return T;
  }
  show(face, cam) {
    const gl = this.gl, c = this.canvas, T = this.draw(face, c.width, c.height, cam); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, c.width, c.height); gl.disable(gl.DEPTH_TEST);
    gl.useProgram(this.copy.p); gl.bindVertexArray(this.none); this.bind(0, T.t, this.copy.u.A); gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  /** the face as an ordinary picture */
  image(face, size, cam) {
    const gl = this.gl, T = this.draw(face, size, size, cam), b = new Uint8Array(size * size * 4), o = new Uint8ClampedArray(b.length); gl.bindFramebuffer(gl.FRAMEBUFFER, T.fb); gl.readPixels(0, 0, size, size, gl.RGBA, gl.UNSIGNED_BYTE, b); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    for (let y = 0; y < size; y++) o.set(b.subarray((size - 1 - y) * size * 4, (size - y) * size * 4), y * size * 4);
    for (let i = 3; i < o.length; i += 4) o[i] = 255; return new ImageData(o, size, size);
  }
}
