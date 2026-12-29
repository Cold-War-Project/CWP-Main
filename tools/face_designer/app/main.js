'use strict';
// Main process: finds the game, serves the app and the game's files to the window, opens dialogs.
// The app never changes the game folder and never goes online.
const { app, BrowserWindow, ipcMain, dialog, protocol, clipboard, Menu, shell } = require('electron');
const fs = require('fs'), path = require('path'), os = require('os');
const { execFileSync } = require('child_process');

const UI = __dirname;
let win = null, gameDir = null;
const testing = !app.isPackaged && process.env.LFD_TEST;            // used by the automated checks only, never in the packaged app
if (process.env.LFD_USERDATA) app.setPath('userData', process.env.LFD_USERDATA);
const settingsFile = () => path.join(app.getPath('userData'), 'settings.json');
const readSettings = () => { try { return JSON.parse(fs.readFileSync(settingsFile(), 'utf8')); } catch { return {}; } };
const writeSettings = s => { try { fs.mkdirSync(path.dirname(settingsFile()), { recursive: true }); fs.writeFileSync(settingsFile(), JSON.stringify(s, null, 1)); } catch (e) { console.error(e); } };

const NEEDS = ['common/genes/01_genes_morph.txt', 'gfx/models/portraits/male_head/male_head.mesh', 'gfx/portraits/skin_palette.dds'];
/** the folder that holds common/ and gfx/, given the install folder, that folder itself, or a folder just inside it */
function asGame(dir) {
  if (!dir) return null;
  for (const d of [dir, path.join(dir, 'game'), path.join(dir, '..', 'game'), path.join(dir, 'Victoria 3', 'game')])
    if (NEEDS.every(n => fs.existsSync(path.join(d, n)))) return path.resolve(d);
  return null;
}
function steamRoots() {
  const h = os.homedir(), r = [];
  if (process.platform === 'win32') {
    for (const [key, val] of [['HKCU\\Software\\Valve\\Steam', 'SteamPath'], ['HKLM\\SOFTWARE\\WOW6432Node\\Valve\\Steam', 'InstallPath']]) {
      try {
        const m = /REG_SZ\s+(.+)/.exec(execFileSync('reg', ['query', key, '/v', val], { encoding: 'utf8', windowsHide: true, timeout: 5000, stdio: ['ignore', 'pipe', 'ignore'] }));
        if (m) r.push(path.normalize(m[1].trim()));
      } catch { /* no Steam there */ }
    }
    r.push('C:\\Program Files (x86)\\Steam', 'C:\\Program Files\\Steam');
  } else r.push(...['.steam/steam', '.steam/root', '.local/share/Steam', '.var/app/com.valvesoftware.Steam/.local/share/Steam', '.var/app/com.valvesoftware.Steam/data/Steam', 'snap/steam/common/.local/share/Steam'].map(x => path.join(h, x)));
  return r;
}
function findGame() {
  for (const root of steamRoots()) {
    const libs = [root];
    try { for (const m of fs.readFileSync(path.join(root, 'steamapps', 'libraryfolders.vdf'), 'utf8').matchAll(/"path"\s+"([^"]+)"/g)) libs.push(m[1].replace(/\\\\/g, '\\')); } catch { /* not a Steam folder */ }
    for (const l of libs) { const g = asGame(path.join(l, 'steamapps', 'common', 'Victoria 3')); if (g) return g; }
  }
  return null;
}

app.commandLine.appendSwitch('host-rules', 'MAP * ~NOTFOUND');   // no connections at all
app.commandLine.appendSwitch('enable-unsafe-swiftshader');       // draws without a graphics card too, only slower
for (const s of ['disable-component-update', 'disable-background-networking', 'disable-domain-reliability', 'no-pings']) app.commandLine.appendSwitch(s);
protocol.registerSchemesAsPrivileged([{ scheme: 'lfd', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } }]);
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.wasm': 'application/wasm', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png' };
function inside(root, rel) {
  const p = path.resolve(root, rel), r = path.resolve(root);
  return p.startsWith(r + path.sep) ? p : null;
}
async function serve(req) {
  const u = new URL(req.url);
  const rel = decodeURIComponent(u.pathname).slice(1), game = rel.startsWith('@game/');
  const p = u.host === 'app' && (game ? gameDir && inside(gameDir, rel.slice(6)) : inside(UI, rel));
  if (!p) return new Response('', { status: 404 });
  try {
    return new Response(await fs.promises.readFile(p), { headers: { 'content-type': MIME[path.extname(p).toLowerCase()] || 'application/octet-stream', 'cache-control': 'no-store' } });
  } catch { return new Response('', { status: 404 }); }
}

const strip = t => t.replace(/^\ufeff/, '');
async function walk(dir, base, out) {
  let list; try { list = await fs.promises.readdir(dir, { withFileTypes: true }); } catch { return out; }
  for (const e of list) {
    const rel = base ? base + '/' + e.name : e.name;
    if (e.isDirectory()) await walk(path.join(dir, e.name), rel, out); else out.push(rel);
  }
  return out;
}
const texts = async (dir, files) => Object.fromEntries(await Promise.all(files.map(async f => [f, strip(await fs.promises.readFile(path.join(dir, f), 'utf8'))])));

/** DNA keys that a folder of character templates gives to women: the DNA itself does not say */
async function women(dir) {
  const out = []; let list; try { list = await fs.promises.readdir(dir); } catch { return out; }
  for (const t of Object.values(await texts(dir, list.filter(f => f.endsWith('.txt')))))
    for (const b of t.replace(/#[^\n]*/g, '').split(/^(?=\w+\s*=\s*\{)/m)) { const d = /^\s*dna\s*=\s*"?(\w+)/m.exec(b); if (d && /^\s*female\s*=\s*yes/m.test(b)) out.push(d[1]); }
  return out;
}
ipcMain.handle('game', () => gameDir);
ipcMain.handle('pickGame', async () => {
  const r = await dialog.showOpenDialog(win, { title: 'Choose the Victoria 3 folder', properties: ['openDirectory'] });
  if (r.canceled) return { canceled: true };
  const g = asGame(r.filePaths[0]);
  if (!g) return { error: 'That folder doesn\u2019t hold the game\u2019s portrait files. Pick the folder named \u201cVictoria 3\u201d in your Steam library.' };
  gameDir = g; writeSettings({ ...readSettings(), game: g }); return { game: g };
});
ipcMain.handle('gameTexts', async () => {
  const portraits = await walk(path.join(gameDir, 'gfx/models/portraits'), 'gfx/models/portraits', []);
  const dir = async d => (await fs.promises.readdir(path.join(gameDir, d))).filter(f => f.endsWith('.txt')).sort().map(f => d + '/' + f);
  return {
    files: portraits,
    genes: await texts(gameDir, (await dir('common/genes')).filter(f => !/9\d_/.test(f))),
    accessories: await texts(gameDir, await dir('gfx/portraits/accessories')),
    assets: await texts(gameDir, portraits.filter(f => f.endsWith('.asset') && !/portraits\/(male|female)_body\//.test(f))),
    dna: await texts(gameDir, await dir('common/dna_data')),
    women: await women(path.join(gameDir, 'common/character_templates')),
  };
});
const DNA_FILTER = [{ name: 'DNA text files', extensions: ['txt'] }, { name: 'All files', extensions: ['*'] }];
ipcMain.handle('openDna', async () => {
  const r = await dialog.showOpenDialog(win, { title: 'Open DNA files', properties: ['openFile', 'multiSelections'], filters: DNA_FILTER });
  if (r.canceled) return null;
  return {
    files: await Promise.all(r.filePaths.map(async p => ({ name: path.basename(p), text: strip(await fs.promises.readFile(p, 'utf8')) }))),
    women: await women(path.join(path.dirname(r.filePaths[0]), '..', 'character_templates')),   // when the file sits in a mod's common/dna_data
  };
});
ipcMain.handle('saveDna', async (_e, name, text) => {
  const r = await dialog.showSaveDialog(win, { title: 'Save DNA file', defaultPath: String(name).replace(/[^\w.-]/g, '_'), filters: DNA_FILTER });
  if (r.canceled) return null;
  if (gameDir && !path.relative(path.dirname(gameDir), r.filePath).startsWith('..') && !path.isAbsolute(path.relative(path.dirname(gameDir), r.filePath)))
    return { error: 'That is inside the game\u2019s own folder. Save it in your mod\u2019s common/dna_data folder instead.' };
  if (process.platform !== 'win32' && fs.existsSync(r.filePath)) {   // Windows asks by itself, Linux does not always
    const a = await dialog.showMessageBox(win, { type: 'warning', message: `Replace \u201c${path.basename(r.filePath)}\u201d?`, detail: 'Everything in that file will be lost, other characters too.', buttons: ['Cancel', 'Replace'], defaultId: 0, cancelId: 0 });
    if (a.response !== 1) return null;
  }
  try { await fs.promises.writeFile(r.filePath, '\ufeff' + text, 'utf8'); return { path: r.filePath }; } catch (e) { return { error: 'Couldn\u2019t save the file: ' + e.message }; }
});
ipcMain.handle('copy', (_e, t) => clipboard.writeText(String(t)));
ipcMain.handle('paste', () => clipboard.readText());

function menu() {
  const send = c => () => win && win.webContents.send('command', c);
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    { label: 'File', submenu: [
      { label: 'New Face', accelerator: 'CmdOrCtrl+N', click: send('new') },
      { label: 'Open DNA File…', accelerator: 'CmdOrCtrl+O', click: send('open') },
      { label: 'Open Photo…', accelerator: 'CmdOrCtrl+P', click: send('photo') },
      { label: 'Export DNA…', accelerator: 'CmdOrCtrl+S', click: send('export') },
      { type: 'separator' }, { label: 'Change Game Folder…', click: send('gamefolder') }, { type: 'separator' }, { role: 'quit' }] },
    { label: 'Edit', submenu: [
      { label: 'Undo', accelerator: 'CmdOrCtrl+Z', click: send('undo') }, { label: 'Redo', accelerator: 'CmdOrCtrl+Y', click: send('redo') },
      { type: 'separator' }, { role: 'cut' }, { role: 'copy' }, { role: 'paste' }, { role: 'selectAll' }] },
    { label: 'View', submenu: [{ role: 'zoomIn' }, { role: 'zoomOut' }, { role: 'resetZoom' }, { type: 'separator' }, { role: 'togglefullscreen' }, { role: 'toggleDevTools' }] },
  ]));
}
app.whenReady().then(() => {
  protocol.handle('lfd', serve);
  gameDir = asGame(process.env.LFD_GAME) || asGame(readSettings().game) || findGame();
  menu();
  win = new BrowserWindow({ width: 1360, height: 860, minWidth: 980, minHeight: 620, backgroundColor: '#1b1d1f', title: 'Leader Face Designer', show: !testing, icon: path.join(UI, 'icon.png'),
    webPreferences: { preload: path.join(UI, 'preload.js'), contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false } });
  win.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  win.webContents.on('will-navigate', e => e.preventDefault());
  if (testing) win.webContents.on('console-message', d => console.log('[ui]', d.message));
  win.loadURL('lfd://app/ui/index.html');
  if (testing) require(path.resolve(testing))({ win, app, ipcMain });
});
app.on('window-all-closed', () => app.quit());
// two copies would overwrite each other's work, so a second start brings the first one forward
if (!app.requestSingleInstanceLock()) app.exit(0);
app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
