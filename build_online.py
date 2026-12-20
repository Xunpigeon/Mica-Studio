from pathlib import Path
import gzip, hashlib, re
base=Path(__file__).parent
site=base/'site'
dest=site/'draw'
dest.mkdir(exist_ok=True)
app=(base/'app.html').read_text(encoding='utf-8')
app=re.sub(r"^(?:const authorUid=|async function saveAlbum\().*$","",app,flags=re.M)
app=app.replace("if(window.toy?.saveImageToAlbum)btn('保存到 B 站客户端相册',saveAlbum);","")
assert not re.search('关注|哔哩|bilibili|window.toy|B 站',app,re.I)
app=app.replace('</html>',"""<script>
if('serviceWorker' in navigator)navigator.serviceWorker.register('./sw.js').catch(()=>{});
</script></html>""")
assert "serviceWorker.register" in app
data=app.encode()
(dest/'index.html').write_bytes(data)
version=hashlib.sha256(data).hexdigest()[:16]
sw="""const prefix='mica-studio-offline-',cacheName=prefix+'VERSION',home=self.registration.scope;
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
"""
(dest/'sw.js').write_text(sw.replace('VERSION',version),encoding='utf-8')
for f in [site/'index.html',dest/'index.html',dest/'sw.js']:
 (f.parent/(f.name+'.gz')).write_bytes(gzip.compress(f.read_bytes(),compresslevel=9,mtime=0))
print(len(data),len((dest/'index.html.gz').read_bytes()))