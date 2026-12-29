const fs=require('fs'),{clipboard,dialog}=require('electron');
module.exports=async({js,shot,wait,until,win})=>{ await until('window.ready'); let n=0,bad=0; const ok=(c,t)=>{n++; if(!c)bad++; console.log(c?'ok  ':'FAIL',t);};
 const nav=n=>js(`[...document.querySelectorAll('#nav button')].find(b=>b.textContent==='${n}').click()`), click=s=>js(`document.querySelector('${s}').click()`);
 const btn=t=>js(`[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>b.textContent.startsWith('${t}')).click()`);
 const dna=()=>js("JSON.stringify(JSON.parse(localStorage.face).dna)"), val=()=>js("document.querySelector('#s_gene_nose_size').value"), toast=()=>js("document.querySelector('#toast').textContent"), F=()=>js("JSON.parse(localStorage.face)");
 const drop=(b,name,type='image/jpeg')=>js(`(()=>{ const u=Uint8Array.from(atob('${b.toString('base64')}'),c=>c.charCodeAt(0)); const dt=new DataTransfer(); dt.items.add(new File([u],'${name}',{type:'${type}'})); window.dispatchEvent(new DragEvent('drop',{dataTransfer:dt,cancelable:true})); })()`);
 const exp=async k=>{ await click('#export'); await btn(k); const t=await js("document.querySelector('dialog textarea').value"); await js("document.querySelector('dialog').close()"); return t; };
 // undo / redo
 await nav('Nose'); const v0=await val(); await js("(()=>{const r=document.querySelector('#s_gene_nose_size'); r.value=200; r.oninput(); r.onchange();})()"); ok(await val()=='200','slider set'); await click('#undo'); ok(await val()==v0,'undo'); await click('#redo'); ok(await val()=='200','redo');
 // open every historical character, export 3 ways, reopen
 const txt=await js("(async()=>{const t=await host.gameTexts(); return Object.values(t.dna).join('\\n')})()");
 await click('#open'); const names=await js("[...document.querySelectorAll('.list button')].map(b=>b.title)"); await js("document.querySelector('dialog').close()"); console.log('characters',names.length);
 let tw=0,sw=0,wo=0; const rows=[];
 for(const k of names.filter((_,i)=>i%16===0)){ await click('#open'); await js(`document.querySelector('.list button[title="${k}"]').click()`); const a=await dna(),f=await F(); if(f.sex==='female')wo++; const T=await exp('DNA entry'),S=await exp('DNA string'),R=await exp('faces.tsv'); rows.push(R);
  await click('#new'); clipboard.writeText(T); await click('#open'); await btn('Paste'); await wait(60); if(await dna()===a)tw++; else console.log('text differs',k);
  await click('#new'); clipboard.writeText(S); await click('#open'); await btn('Paste'); await wait(60); if(await dna()===a)sw++; else console.log('string differs',k,S.length); }
 ok(tw===sw&&tw===rows.length,`round trip text ${tw} string ${sw} of ${rows.length}, women ${wo}`); fs.writeFileSync('/tmp/rows.tsv',rows.map(r=>r.trimEnd()).join('\n')+'\n'); fs.writeFileSync('/tmp/entry.txt',await exp('DNA entry'));
 // save / open file
 dialog.showSaveDialog=async()=>({filePath:'/tmp/lfd_save.txt'}); await click('#export'); await btn('Save file'); await wait(300); ok(fs.readFileSync('/tmp/lfd_save.txt').slice(0,3).toString('hex')==='efbbbf','saved with BOM: '+await toast());
 dialog.showSaveDialog=async()=>({filePath:process.env.LFD_GAME+'/common/x.txt'}); await click('#export'); await btn('Save file'); await wait(300); ok(!fs.existsSync(process.env.LFD_GAME+'/common/x.txt'),'game folder refused: '+await toast()); await js("document.querySelector('dialog').close()");
 const a=await dna(); await click('#new'); dialog.showOpenDialog=async()=>({filePaths:['/tmp/lfd_save.txt']}); await click('#open'); await btn('Open file'); await wait(300); ok(await dna()===a,'file reopened');
 clipboard.writeText('hello { ] "'); await click('#open'); await btn('Paste'); await wait(200); ok(/No portrait DNA/.test(await toast()),'junk paste'); clipboard.writeText('AAAA'.repeat(60)); await btn('Paste'); await wait(200); ok(/No portrait DNA/.test(await toast()),'short string'); clipboard.writeText('/'.repeat(576)); await btn('Paste'); await wait(500); console.log('all-255 string:',await toast(), await js("document.querySelector('dialog').open")); await js("document.querySelector('dialog').close()");
 console.log(bad+" failed of "+n); };