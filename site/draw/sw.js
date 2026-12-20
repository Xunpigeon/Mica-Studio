const prefix='mica-studio-offline-',cacheName=prefix+'9a73942b015a39e9',home=self.registration.scope;
self.addEventListener('install',event=>event.waitUntil((async()=>{
 const cache=await caches.open(cacheName);
 const r=await fetch(home,{cache:self.registration.active?'reload':'force-cache'});
 if(!r.ok||!r.headers.get('content-type')?.includes('text/html'))throw Error('offline installation failed');
 await cache.put(home,r);await self.skipWaiting()
})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
 for(const k of await caches.keys())if(k.startsWith(prefix)&&k!==cacheName)await caches.delete(k);
 await self.clients.claim()
})()));
self.addEventListener('fetch',event=>{
 let url=new URL(event.request.url);
 if(event.request.mode==='navigate'&&[home,home+'index.html'].includes(url.origin+url.pathname))
 event.respondWith(caches.open(cacheName).then(async c=>(await c.match(home))||fetch(event.request)))
});
