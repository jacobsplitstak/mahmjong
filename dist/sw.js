// Keeps MahmJong working with no internet. The build fills in VERSION from the app's contents,
// so every new version of the app makes a new cache and the old one is removed.
// Only './' is cached for the page: the host answers './index.html' with a redirect to './',
// and browsers refuse to show a saved redirect, so that address must never be in the cache.
const VERSION='mahmjong-8a2af03c2c1d';
const FILES=['./','./manifest.webmanifest','./icons/icon-192.png','./icons/icon-512.png','./icons/icon-maskable-512.png','./icons/apple-touch-icon.png','./icons/icon.svg'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(VERSION).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('mahmjong-')&&k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const q=e.request;if(q.method!=='GET'||new URL(q.url).origin!==location.origin)return;
  e.respondWith((async()=>{
    const c=await caches.open(VERSION);
    // any page address (./index.html, an old bookmark, a typo) opens the app
    const hit=q.mode==='navigate'?await c.match('./'):await c.match(q,{ignoreSearch:true});
    return hit||fetch(q);
  })());
});
