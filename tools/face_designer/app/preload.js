'use strict';
const { contextBridge, ipcRenderer } = require('electron');
const call = n => (...a) => ipcRenderer.invoke(n, ...a);
contextBridge.exposeInMainWorld('host', Object.fromEntries([
  ...['game', 'pickGame', 'gameTexts', 'openDna', 'saveDna', 'copy', 'paste'].map(n => [n, call(n)]),
  ['onCommand', f => ipcRenderer.on('command', (_e, c) => f(c))],
]));
