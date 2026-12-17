const C='workout-__VERSION__',F=['./','index.html','local.js','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(F)))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('workout-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
// newest version when online, the saved copy when there is no signal
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;const old=()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('./'));
e.respondWith(new Promise(done=>{const t=setTimeout(()=>old().then(r=>r&&done(r)),2500);fetch(e.request,{cache:'no-cache'}).then(r=>{clearTimeout(t);if(r.ok){const k=r.clone();caches.open(C).then(c=>c.put(e.request,k))}done(r)}).catch(()=>{clearTimeout(t);old().then(done)})}))});
