// Keeps the log on this phone, in place of Claude's storage. Nothing is sent anywhere.
(()=>{let DM=null;try{DM=localStorage.getItem('workout-demo')}catch(e){}const DEMO=/[?&]demo\b/.test(location.search)||DM==='1',KEY=DEMO?'workout-tracker-demo':'workout-tracker-v1',load=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch(e){return{}}};let D=load();
// ?demo: a separate made-up log to try the app with. The real log is never read or written.
if(DEMO&&D['app/settings']?.dv!==3){const z=n=>String(n).padStart(2,'0'),ds=t=>t.getFullYear()+'-'+z(t.getMonth()+1)+'-'+z(t.getDate()),now=new Date();now.setHours(12,0,0,0);
 const NW=260,NC=NW/4+1,sun=new Date(now);sun.setDate(sun.getDate()-sun.getDay()-7*NW);let r=7;const rnd=()=>(r=(r*9301+49297)%233280)/233280;
 const ex=[{id:'pushups',name:'Push-ups',color:'red',goal:50,pct:80,sets:3},{id:'pullups',name:'Pull-ups',color:'blue',goal:20,pct:80,sets:3},{id:'curls',name:'Curls',color:'purple',goal:70,pct:80,sets:3,wt:30,mk:'lb',start:10},{id:'bench',name:'Bench Press',color:'gold',goal:225,pct:80,sets:3,mk:'lb',start:8,wt:155},{id:'plank',name:'Plank',color:'teal',goal:180,pct:80,sets:3,sec:1}];
 const L={pushups:[22,26,29,28,33],pullups:[6,7,9,10,12],curls:[40,45,45,50,55],bench:[155,165,175,175,185],plank:[60,75,90,100,120]},S0={pushups:8,pullups:1,curls:20,bench:95,plank:20},
  LW={curls:[30,30,35,35,40],bench:[125,135,140,145,155]},W0={curls:15,bench:65},mx={},wt={},mw={pullups:[]};
 // five years of maxes: a slow climb with a few dips, ending on the last five tests
 for(const e of ex){const a=[],l=L[e.id],st=S0[e.id],k=NC-5,r5=e.mk?5:1;for(let c=0;c<k;c++){const f=1-Math.pow(1-c/k,1.6),dip=(c%13===7||c===30||c===31)?.88:1;let v=(st+(l[0]*.92-st)*f)*dip*(1+(rnd()-.5)*.06);a.push(Math.max(1,Math.round(v/r5)*r5))}mx[e.id]=a.concat(l);
  if(LW[e.id]){const w=[],lw=LW[e.id];for(let c=0;c<k;c++)w.push(Math.round((W0[e.id]+(lw[0]-W0[e.id])*c/k)/5)*5);wt[e.id]=w.concat(lw)}}
 for(let c=0;c<NC;c++)mw.pullups.push(c>=NC-2?10:0);
 const docs={'app/settings':{ex,goal:2,kv:1,dv:3,name:'',start:ds(sun),testWeeks:4,won:{},plan:[]}},put1=(t,o)=>{const k='log/'+ds(t).slice(0,7);(docs[k]??={days:{}}).days[ds(t)]=o};
 for(let w=0;w<=NW;w++){const b=new Date(sun);b.setDate(b.getDate()+7*w);const c=w>>2,brk=(w>=70&&w<77)||(w>=150&&w<153);if(brk)continue;
  if(w%4===0&&c<NC){const m={},v={};for(const e of ex){m[e.id]=mx[e.id][c];if(mw[e.id])v[e.id]=mw[e.id][c]}put1(b,{type:'max',s:{},m,mw:v})}
  if(w<NW-16&&rnd()<.08)continue;
  for(const off of (w%5===3?[3]:[2,4,6])){const t=new Date(b);t.setDate(t.getDate()+off);if(t>=now)continue;const s={},W={};
   for(const e of ex){const last=mx[e.id][c],g=e.mk?e.start:Math.max(1,Math.round(last*.8)+(w%4>1?1:0));if(e.sec&&rnd()<.3)continue;s[e.id]=[0,1,2].map(i=>Math.max(1,g-(i===2&&rnd()<.4?Math.ceil(g*.15):0)));if(wt[e.id])W[e.id]=s[e.id].map(()=>wt[e.id][c])}
   put1(t,{type:'train',s,w:W,m:{}})}}
 D=docs;try{localStorage.setItem(KEY,JSON.stringify(D))}catch(e){}}const subs=new Set(),cp=x=>x===undefined?x:JSON.parse(JSON.stringify(x));
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(D))}catch(e){throw{code:'quota_exceeded'}}},fire=()=>subs.forEach(f=>f());
const merge=(a,b)=>{for(const k in b)a[k]=b[k]&&typeof b[k]==='object'&&!Array.isArray(b[k])&&a[k]&&typeof a[k]==='object'?merge(a[k],b[k]):cp(b[k]);return a};
const snap=(id,b)=>({id,exists:b!==undefined,data:()=>cp(b),metadata:{fromCache:false,hasPendingWrites:false}}),on=f=>{subs.add(f);setTimeout(f,0);return()=>subs.delete(f)};
const put=(p,v)=>{const old=D[p];D[p]=v;try{save()}catch(e){old===undefined?delete D[p]:D[p]=old;throw e}setTimeout(fire,0)};
const db={doc:p=>({async set(v){put(p,cp(v))},async update(v){if(!D[p])throw{code:'invalid_argument'};put(p,merge(cp(D[p]),v))},onSnapshot:f=>on(()=>f(snap(p.split('/').pop(),D[p])))}),
 collection:c=>({onSnapshot:f=>on(()=>f({docs:Object.keys(D).filter(k=>k.startsWith(c+'/')).map(k=>snap(k.slice(c.length+1),D[k])),metadata:{fromCache:false}}))})};
async function give(name,data,type){const f=new File([data],name,{type});if(navigator.canShare?.({files:[f]})){try{await navigator.share({files:[f]});return}catch(e){if(e.name==='AbortError')return}}const a=document.createElement('a');a.href=URL.createObjectURL(f);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),9e3)}
window.claude={use:async n=>n==='db'?db:n==='downloads'?{save:o=>give(o.filename,o.data,'text/csv')}:null};
window.LOCAL={demo:DEMO,setDemo(on){try{on?localStorage.setItem('workout-demo','1'):localStorage.removeItem('workout-demo')}catch(e){}location.replace(location.pathname)},backup:()=>give('workout-backup.json',JSON.stringify({app:'workout-tracker',v:1,docs:D}),'application/json'),
 check(t){try{const o=JSON.parse(t);if(o.app!=='workout-tracker'||!Array.isArray(o.docs?.['app/settings']?.ex))return null;const ds=[];for(const k in o.docs)if(/^log\/\d{4}-\d\d$/.test(k))for(const d in o.docs[k].days||{}){const r=o.docs[k].days[d];if(/^\d{4}-\d\d-\d\d$/.test(d)&&(Object.values(r.s||{}).some(a=>a.length)||Object.values(r.m||{}).some(Boolean)))ds.push(d)}ds.sort();return ds.length?{docs:o.docs,n:ds.length,last:ds[ds.length-1]}:null}catch(e){return null}},
 restore(o){const keep={};for(const k in o.docs)if(k==='app/settings'||/^log\/\d{4}-\d\d$/.test(k))keep[k]=o.docs[k];D=keep;save();location.reload()}};
addEventListener('storage',e=>{if(e.key===KEY){D=load();fire()}});navigator.storage?.persist?.().catch(()=>{});
if('serviceWorker'in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}))})();
