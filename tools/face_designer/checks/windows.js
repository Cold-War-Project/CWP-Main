// Tries the packaged app on a machine without Victoria 3: node checks/windows.js <exe> <out folder>
// Starts it with no game, then with a stand-in Steam library, and tries WebGL and the face detector inside its window.
const { spawn, execFileSync } = require('child_process'), fs = require('fs'), path = require('path');
const [exe, out] = process.argv.slice(2), wait = ms => new Promise(r => setTimeout(r, ms)); let bad = 0; fs.mkdirSync(out, { recursive: true });
const ok = (c, t) => { if (!c) bad++; console.log(c ? 'ok  ' : 'FAIL', t); };
async function run(port, args, fn) {
  const p = spawn(exe, [`--remote-debugging-port=${port}`, ...args], { stdio: 'inherit' }); let page;
  try {
    for (let i = 0; i < 60 && !page; i++) { await wait(500); try { page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page'); } catch { /* not up yet */ } }
    if (!page) return ok(false, 'the window opened');
    const ws = new WebSocket(page.webSocketDebuggerUrl), waiting = new Map(); let n = 0; await new Promise(r => { ws.onopen = r; });
    ws.onmessage = m => { const d = JSON.parse(m.data); waiting.get(d.id)?.(d); }; const send = (method, params = {}) => new Promise(r => { waiting.set(++n, r); ws.send(JSON.stringify({ id: n, method, params })); });
    const js = async expression => { const r = (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result; return r.exceptionDetails ? 'ERROR ' + (r.exceptionDetails.exception?.description || r.exceptionDetails.text) : r.result.value; };
    await wait(4000); await fn(js, async name => fs.writeFileSync(path.join(out, name + '.png'), Buffer.from((await send('Page.captureScreenshot')).result.data, 'base64')));
  } finally { if (process.platform === 'win32') execFileSync('taskkill', ['/pid', p.pid, '/T', '/F']); else p.kill(); await wait(1500); }
}
(async () => {
  await run(9411, [], async (js, shot) => {
    ok(await js('host.game()') === null, 'no game found on a machine without it'); ok(/couldn/.test(await js("document.querySelector('#startmsg').textContent")) && !await js("document.querySelector('#pick').hidden"), 'it asks for the folder'); await shot('nogame');
    console.log('     graphics:', await js("(()=>{const g=document.createElement('canvas').getContext('webgl2');return g?g.getParameter(g.VERSION)+' '+g.getExtension('WEBGL_debug_renderer_info')&&g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL):'none'})()"));
    ok(await js("!!document.createElement('canvas').getContext('webgl2')"), 'WebGL 2');
    const f = await js("(async()=>{const v=await import('lfd://app/vendor/vision_bundle.mjs'),b='lfd://app/vendor/';const l=await v.FaceLandmarker.createFromOptions({wasmLoaderPath:b+'vision_wasm_internal.js',wasmBinaryPath:b+'vision_wasm_internal.wasm'},{baseOptions:{modelAssetPath:b+'face_landmarker.task',delegate:'CPU'},runningMode:'IMAGE'});const c=new ImageData(300,300);return 'faces '+l.detect(c).faceLandmarks.length})()"); ok(f === 'faces 0', 'the face detector runs: ' + f);
  });
  if (process.platform !== 'win32') return;
  const steam = 'C:\\Program Files (x86)\\Steam\\steamapps', lib = 'C:\\Gämes 2', g = lib + '\\steamapps\\common\\Victoria 3\\game';   // a second library, named in Steam's own file
  for (const f of ['common/genes/01_genes_morph.txt', 'gfx/models/portraits/male_head/male_head.mesh', 'gfx/portraits/skin_palette.dds']) { fs.mkdirSync(path.join(g, path.dirname(f)), { recursive: true }); fs.writeFileSync(path.join(g, f), ''); }
  fs.mkdirSync(steam, { recursive: true }); fs.writeFileSync(steam + '\\libraryfolders.vdf', `"libraryfolders"\n{\n\t"1"\n\t{\n\t\t"path"\t\t"${lib.replace(/\\/g, '\\\\')}"\n\t}\n}\n`);
  await run(9412, [], async (js, shot) => { ok(await js('host.game()') === g, 'finds the game in a second Steam library: ' + await js('host.game()')); await shot('badgame'); console.log('     with empty game files:', await js("document.querySelector('#startmsg').textContent")); });
})().catch(e => { console.error(e); bad++; }).finally(() => { console.log(bad ? bad + ' failed' : 'all passed'); process.exit(bad ? 1 : 0); });
