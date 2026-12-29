// drives the real window and takes screenshots; STEPS = js file exporting async (js, shot, wait)
const fs=require('fs'),path=require('path');
module.exports=({win,app,ipcMain})=>{ win.setContentSize(...(process.env.SIZE||'1360x830').split('x').map(Number)); win.showInactive(); win.webContents.on('did-finish-load',async()=>{ if(global.went) return; global.went=1; const js=s=>win.webContents.executeJavaScript(s,true),wait=ms=>new Promise(r=>setTimeout(r,ms));
 const shot=async n=>{ await wait(500); fs.writeFileSync(`/tmp/ui_${n}.png`,(await win.webContents.capturePage()).toPNG()); };
 const until=async(c,ms=30000)=>{ const t=Date.now(); while(!(await js(c))){ if(Date.now()-t>ms) throw new Error('timeout '+c); await wait(100);} };
 try{ await require(path.resolve(process.env.STEPS))({js,shot,wait,until,win,ipcMain,app}); }catch(e){console.log('ERR',e.stack||e)} app.exit(0); }); };
