'use strict';
// Builds the downloads: node build.js [win32|linux] -> dist/
// Needs `npm install` first. Works from Linux; the Windows build needs no Windows.
const fs = require('fs'), path = require('path'), crypto = require('crypto'), { execFileSync } = require('child_process');
const at = (...p) => path.join(__dirname, ...p), V = at('app/vendor');
const MODEL = 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task', SUM = '64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff';

async function vendor() {
  fs.mkdirSync(V, { recursive: true }); const mp = at('node_modules/@mediapipe/tasks-vision');
  fs.copyFileSync(path.join(mp, 'vision_bundle.mjs'), path.join(V, 'vision_bundle.mjs'));
  for (const f of ['vision_wasm_internal.js', 'vision_wasm_internal.wasm']) fs.copyFileSync(path.join(mp, 'wasm', f), path.join(V, f));
  const f = path.join(V, 'face_landmarker.task'), ok = () => fs.existsSync(f) && crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex') === SUM;
  if (!ok()) { const r = await fetch(MODEL); if (!r.ok) throw new Error('face model: HTTP ' + r.status); fs.writeFileSync(f, Buffer.from(await r.arrayBuffer())); }
  if (!ok()) throw new Error('the face model is not the expected file');
}
const LAUNCH = `#!/bin/sh
# Some Linux systems forbid the window's own sandbox to apps that were not installed by the system. Start without it there:
# the app only shows its own files and never goes online.
here=$(dirname "$(readlink -f "$0")")
set -- "$here/app/leader-face-designer" "$@"
if [ "$(id -u)" = 0 ] || [ "$(cat /proc/sys/kernel/apparmor_restrict_unprivileged_userns 2>/dev/null)" = 1 ] || ! unshare -Ur true 2>/dev/null; then set -- "$@" --no-sandbox; fi
exec "$@"
`;
async function main() {
  await vendor(); if (process.argv[2] === 'vendor') return;
  const { packager } = await import('@electron/packager'), { version } = require('./app/package.json');
  for (const platform of process.argv[2] ? [process.argv[2]] : ['win32', 'linux']) {
    const win = platform === 'win32', [out] = await packager({ dir: at('app'), out: at('dist/raw'), platform, arch: 'x64', overwrite: true, prune: false, asar: true, quiet: true, electronVersion: require('electron/package.json').version, icon: at('icon.ico'), executableName: win ? 'Leader Face Designer' : 'leader-face-designer', appCopyright: 'Cold War Project', win32metadata: { CompanyName: 'Cold War Project', FileDescription: 'Leader Face Designer', ProductName: 'Leader Face Designer' } });
    for (const l of fs.readdirSync(path.join(out, 'locales'))) if (l !== 'en-US.pak') fs.rmSync(path.join(out, 'locales', l));
    const top = win ? 'Leader Face Designer' : 'leader-face-designer', work = at('dist', platform), dir = path.join(work, top); fs.rmSync(work, { recursive: true, force: true }); fs.mkdirSync(work, { recursive: true });
    if (win) fs.renameSync(out, dir); else { fs.mkdirSync(dir); fs.renameSync(out, path.join(dir, 'app')); fs.writeFileSync(path.join(dir, 'leader-face-designer'), LAUNCH, { mode: 0o755 }); fs.copyFileSync(at('app/icon.png'), path.join(dir, 'icon.png')); }
    const text = fs.readFileSync(at('README.txt'), 'utf8'); fs.writeFileSync(path.join(dir, 'README.txt'), win ? text.replace(/\n/g, '\r\n') : text);
    const from = win ? dir : path.join(dir, 'app'), lic = path.join(dir, 'licenses'); fs.mkdirSync(lic);
    for (const [a, b] of [['LICENSE', 'electron.txt'], ['LICENSES.chromium.html', 'chromium.html']]) fs.renameSync(path.join(from, a), path.join(lic, b)); fs.rmSync(path.join(from, 'version'), { force: true });
    fs.copyFileSync(at('mediapipe-LICENSE.txt'), path.join(lic, 'mediapipe.txt'));
    const file = at('dist', `LeaderFaceDesigner-${version}-${win ? 'windows.zip' : 'linux.tar.gz'}`); fs.rmSync(file, { force: true });
    if (win) execFileSync('zip', ['-9qr', file, top], { cwd: work }); else execFileSync('tar', ['--owner=0', '--group=0', '-czf', file, top], { cwd: work });
    console.log(path.basename(file), (fs.statSync(file).size / 1e6).toFixed(1) + ' MB');
  }
}
main().catch(e => { console.error(e); process.exit(1); });
