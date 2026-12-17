// Keeps the log on this phone, in place of Claude's storage. Nothing is sent anywhere.
(()=>{const KEY='workout-tracker-v1',load=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch(e){return{}}};let D=load();const subs=new Set(),cp=x=>x===undefined?x:JSON.parse(JSON.stringify(x));
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(D))}catch(e){throw{code:'quota_exceeded'}}},fire=()=>subs.forEach(f=>f());
const merge=(a,b)=>{for(const k in b)a[k]=b[k]&&typeof b[k]==='object'&&!Array.isArray(b[k])&&a[k]&&typeof a[k]==='object'?merge(a[k],b[k]):cp(b[k]);return a};
const snap=(id,b)=>({id,exists:b!==undefined,data:()=>cp(b),metadata:{fromCache:false,hasPendingWrites:false}}),on=f=>{subs.add(f);setTimeout(f,0);return()=>subs.delete(f)};
const put=(p,v)=>{const old=D[p];D[p]=v;try{save()}catch(e){old===undefined?delete D[p]:D[p]=old;throw e}setTimeout(fire,0)};
const db={doc:p=>({async set(v){put(p,cp(v))},async update(v){if(!D[p])throw{code:'invalid_argument'};put(p,merge(cp(D[p]),v))},onSnapshot:f=>on(()=>f(snap(p.split('/').pop(),D[p])))}),
 collection:c=>({onSnapshot:f=>on(()=>f({docs:Object.keys(D).filter(k=>k.startsWith(c+'/')).map(k=>snap(k.slice(c.length+1),D[k])),metadata:{fromCache:false}}))})};
async function give(name,data,type){const f=new File([data],name,{type});if(navigator.canShare?.({files:[f]})){try{await navigator.share({files:[f]});return}catch(e){if(e.name==='AbortError')return}}const a=document.createElement('a');a.href=URL.createObjectURL(f);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),9e3)}
window.claude={use:async n=>n==='db'?db:n==='downloads'?{save:o=>give(o.filename,o.data,'text/csv')}:null};
window.LOCAL={backup:()=>give('workout-backup.json',JSON.stringify({app:'workout-tracker',v:1,docs:D}),'application/json'),
 check(t){try{const o=JSON.parse(t);if(o.app!=='workout-tracker'||!Array.isArray(o.docs?.['app/settings']?.ex))return null;const ds=[];for(const k in o.docs)if(/^log\/\d{4}-\d\d$/.test(k))for(const d in o.docs[k].days||{}){const r=o.docs[k].days[d];if(/^\d{4}-\d\d-\d\d$/.test(d)&&(Object.values(r.s||{}).some(a=>a.length)||Object.values(r.m||{}).some(Boolean)))ds.push(d)}ds.sort();return ds.length?{docs:o.docs,n:ds.length,last:ds[ds.length-1]}:null}catch(e){return null}},
 restore(o){const keep={};for(const k in o.docs)if(k==='app/settings'||/^log\/\d{4}-\d\d$/.test(k))keep[k]=o.docs[k];D=keep;save();location.reload()}};
addEventListener('storage',e=>{if(e.key===KEY){D=load();fire()}});navigator.storage?.persist?.().catch(()=>{});
if('serviceWorker'in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))})();
