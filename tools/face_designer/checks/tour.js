const fs=require('fs');
module.exports=async({js,shot,wait,until,win})=>{ await until('window.ready'); await shot('start');
 const nav=n=>js(`[...document.querySelectorAll('#nav button')].find(b=>b.textContent==='${n}').click()`);
 const b=fs.readFileSync(process.env.PHOTO).toString('base64');
 await js(`(()=>{ const u=Uint8Array.from(atob('${b}'),c=>c.charCodeAt(0)); const dt=new DataTransfer(); dt.items.add(new File([u],'a.jpg',{type:'image/jpeg'})); window.dispatchEvent(new DragEvent('drop',{dataTransfer:dt,cancelable:true})); })()`);
 await until("document.querySelector('#strength')"); await shot('photo');
 await nav('Hair'); await wait(9000); await shot('hair'); await js("document.querySelectorAll('.grid button')[5].click()"); await nav('Nose'); await shot('nose'); await nav('Facial hair'); await wait(9000); await shot('beard'); await nav('Colors'); await shot('colors'); await nav('Age and skin'); await shot('age');
 await js("document.querySelector('#export').click()"); await shot('export'); console.log(await js("document.querySelector('dialog textarea').value.slice(0,300)")); await js("document.querySelector('dialog').close(); document.querySelector('#open').click()"); await shot('open'); };
