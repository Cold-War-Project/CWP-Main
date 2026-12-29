const fs=require('fs'),{clipboard,dialog}=require('electron');
module.exports=async({js,shot,wait,until,win})=>{ await until('window.ready'); let n=0,bad=0; const ok=(c,t)=>{n++; if(!c)bad++; console.log(c?'ok  ':'FAIL',t);};
 const nav=n=>js(`[...document.querySelectorAll('#nav button')].find(b=>b.textContent==='${n}').click()`), click=s=>js(`document.querySelector('${s}').click()`);
 const btn=t=>js(`[...document.querySelectorAll('button')].filter(b=>b.offsetParent).find(b=>b.textContent.startsWith('${t}')).click()`);
 const dna=()=>js("JSON.stringify(JSON.parse(localStorage.face).dna)"), val=()=>js("document.querySelector('#s_gene_nose_size').value"), toast=()=>js("document.querySelector('#toast').textContent"), F=()=>js("JSON.parse(localStorage.face)");
 const drop=(b,name,type='image/jpeg')=>js(`(()=>{ const u=Uint8Array.from(atob('${b.toString('base64')}'),c=>c.charCodeAt(0)); const dt=new DataTransfer(); dt.items.add(new File([u],'${name}',{type:'${type}'})); window.dispatchEvent(new DragEvent('drop',{dataTransfer:dt,cancelable:true})); })()`);
 const exp=async k=>{ await click('#export'); await btn(k); const t=await js("document.querySelector('dialog textarea').value"); await js("document.querySelector('dialog').close()"); return t; };
 // woman
 await click('#new'); await js("document.querySelector('#sex [data-v=female]').click()"); await nav('Hair'); await wait(6000); await js("document.querySelectorAll('.grid button')[3].click()"); await wait(1200); await shot('woman'); await nav('Facial hair'); await shot('womanbeard'); await nav('Photo'); await btn('Make up'); await wait(1200); await shot('random');
 // photos
  await drop(fs.readFileSync(process.env.PHOTO),'t.jpg'); await until("document.querySelector('#strength')"); await wait(1000); await shot('thatcher');
 await drop(Buffer.from('not a picture'),'x.jpg'); await wait(400); ok(/picture/.test(await toast()),'bad image: '+await toast());
 await drop(fs.readFileSync('/tmp/flat.png'),'n.png'); await until("/No face/.test(document.querySelector('#panel').textContent)"); ok(true,'no face: '+await js("document.querySelector('.warn').textContent"));
 await drop(fs.readFileSync('/tmp/two.png'),'two.png'); await until("!/No face/.test(document.querySelector('#panel').textContent) && document.querySelector('#strength')"); ok(/2 faces/.test(await js("document.querySelector('#panel').textContent")),'two faces');
 win.setContentSize(980,620); await wait(1000); await shot('small'); console.log(bad+' failed of '+n); };
