import asyncio,base64,collections,hashlib,hmac,json,os,re,secrets,sqlite3,time,zlib
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed
db=sqlite3.connect(os.environ.get("TEA_DB","tea.db"),isolation_level=None)
db.row_factory=sqlite3.Row
db.executescript("""
PRAGMA journal_mode=WAL;
PRAGMA max_page_count=524288;
CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY,salt BLOB,pw BLOB);
CREATE TABLE IF NOT EXISTS sessions(k TEXT PRIMARY KEY,name TEXT,until INTEGER);
CREATE TABLE IF NOT EXISTS friends(a TEXT,b TEXT,PRIMARY KEY(a,b));
CREATE TABLE IF NOT EXISTS rooms(id TEXT PRIMARY KEY,title TEXT,owner TEXT,mode TEXT,link TEXT,cover TEXT,updated INTEGER);
CREATE TABLE IF NOT EXISTS invites(room TEXT,name TEXT,PRIMARY KEY(room,name));
CREATE TABLE IF NOT EXISTS frames(id INTEGER PRIMARY KEY,room TEXT,seat INTEGER,body BLOB);
CREATE TABLE IF NOT EXISTS visits(room TEXT,name TEXT,seat INTEGER,PRIMARY KEY(room,name));
CREATE INDEX IF NOT EXISTS history ON frames(room,seat,id);
""")
def q(s,*a):return db.execute(s,a)
def one(*args):return q(*args).fetchone()
def token():return secrets.token_urlsafe(20)
def now():return int(time.time())
def require(ok,msg="无权操作"):
 if not ok:raise ValueError(msg)
peers=set()
traffic=[0,0]
async def metrics():
 while True:
  with open('usage.tmp','w') as f:
   json.dump(dict(connections=len(peers),activeRooms=len({p.room for p in peers if p.room}),received=traffic[0],sent=traffic[1],rssKiB=int(open('/proc/self/statm').read().split()[1])*4,storage=sum(os.path.getsize(s) for s in ['tea.db','tea.db-wal'] if os.path.exists(s))),f)
  os.replace('usage.tmp','usage.json')
  q('delete from sessions where until<?',now())
  await asyncio.sleep(30)
def roomers(id):return [p for p in peers if p.room==id]
def friends(a,b):return one("select 1 from friends where a=? and b=?",a,b) and one("select 1 from friends where a=? and b=?",b,a)
def access(p,r):
 return bool(r["mode"]=="公开" or p.name==r["owner"] or (r["mode"]=="好友" and friends(p.name,r["owner"])) or one("select 1 from invites where room=? and name=?",r["id"],p.name))
queued=0
def enqueue(p,msg,n):
 global queued
 if p.blocked:return
 if p.out.full() or p.queued+n>56000000 or queued+n>88000000:
  p.blocked=True;asyncio.create_task(p.close(1013));return
 p.queued+=n;queued+=n;p.out.put_nowait((msg,n))
def emit(p,kind,**v):
 msg=json.dumps(dict(type=kind,**v),ensure_ascii=False,separators=(',',':'))
 enqueue(p,msg,len(msg.encode()))
def notify(id):
 members=[dict(seat=x.seat,name=x.name or '访客') for x in roomers(id)]
 for x in roomers(id):emit(x,'members',members=members)
def leave(p):
 id=p.room;p.room=None
 if id:notify(id)
def lobby(p):
 online={x.name for x in peers};roster=[];rooms=[]
 if p.name:
  for a in q("select a,b from friends where a=? or b=?",p.name,p.name):
   n=a[1] if a[0]==p.name else a[0];state='好友' if friends(n,p.name) else '请求' if a[1]==p.name else '已申请'
   if not any(x['name']==n for x in roster):roster.append(dict(name=n,state=state,online=state=='好友' and n in online))
 for r in q("select id,title,owner,mode,updated from rooms order by updated desc"):
  if not access(p,r):continue
  invited=bool(one("select 1 from invites where room=? and name=?",r['id'],p.name))
  visited=bool(one("select 1 from visits where name=? and room=?",p.name,r['id']))
  rooms.append(dict(visited=visited,id=r['id'],title=r['title'],owner=r['owner'],mode=r['mode'],count=len(roomers(r['id'])),invite=invited,rev=r['updated']))
 emit(p,'lobby',name=p.name,rooms=rooms,friends=roster)
def validate(body):
 require(isinstance(body,list) and 1<=len(body)<=8,'每个画位最多 8 层')
 for l in body:
  require(set(l)<=set('name visible a mode alphaLock clipped lock maskHidden hasMask pixels mask v'.split()) and all(type(l[k])==bool for k in ['visible','alphaLock','clipped','lock','maskHidden','hasMask']))
  require(isinstance(l['name'],str) and len(l['name'])<=128 and l['mode'] in 'source-over multiply screen overlay darken lighten color-dodge color-burn hard-light soft-light difference exclusion hue saturation color luminosity'.split() and 0<=l['a']<=1)
  v=l.get('v')
  if v:
   require(set(v)<=set('p c d min h rot a flow erase lock nibs seed'.split()))
   pts=v['p'];require(isinstance(pts,list) and len(pts)<=8192 and len(pts)%4==0 and all(type(i)==int and abs(i)<=65536 for i in pts) and all(n>0 for n in pts[3::4]) and sum(pts[3::4])<=12000 and all(0<=i<=255 for i in pts[2::4]))
   if 'nibs' in v:require(isinstance(v['nibs'],list) and len(v['nibs'])==len(pts)//2 and type(v['seed'])==int and sum(pts[3::4])*v['d']<=60000 and all(type(i)==int and (abs(i)<5000 if j%2 else 0<=i<=255) for j,i in enumerate(v['nibs'])))
   require(all(0<=v[k]<=1 for k in ['a','min','flow','h']) and 0<v['d']<=300 and abs(v['rot'])<10 and re.fullmatch('#[0-9a-fA-F]{6}',v['c']))
  for key in ['pixels','mask']:
   if not l.get(key):continue
   b=base64.b64decode(l[key],validate=True);i=0;end=0
   while i<len(b):
    x=int.from_bytes(b[i:i+4],'little');n=int.from_bytes(b[i+4:i+6],'little')
    require(x>=end and 0<n and x+n<=1024*768);end=x+n;i+=6+4*n
   require(i==len(b))
async def handle(p,m):
 op=m['op'];name=p.name;rid=m.get('id','')
 if op=='hello':
  row=one('select name from sessions where k=? and until>?',m.get('key',''),now());p.name=row[0] if row else '';lobby(p);return
 if op in ('login','register'):
  user=m['name'].strip();pw=m['pw'];require(re.fullmatch('[a-zA-Z0-9_一-龥]{2,20}',user) and 8<=len(pw)<=128,'用户名 2–20 个字，密码至少 8 位')
  r=one('select * from users where name=?',user);salt=r['salt'] if r else os.urandom(16)
  async with semaphore:
   val=await asyncio.to_thread(hashlib.scrypt,pw.encode(),salt=salt,n=16384,r=8,p=1,dklen=32)
  if op=='register':
   require(not one('select 1 from users where name=?',user),'名字已使用');q('insert into users values(?,?,?)',user,salt,val)
  else:require(r and hmac.compare_digest(r['pw'],val),'账号或密码错误')
  k=token();q('insert into sessions values(?,?,?)',k,user,now()+2592000);p.name=user;emit(p,'key',key=k);lobby(p);return
 if op=='logout':
  q('delete from sessions where k=?',m.get('key',''));p.name='';emit(p,'key',key='');lobby(p);return
 if op=='list':lobby(p);return
 if op=='leave':leave(p);emit(p,'left');lobby(p);return
 if op in ('ink','frame','cover'):
  require(p.room);id=p.room
  if op=='ink':
   pts=m['points'];require(0<len(pts)<=128 and all(len(a)==3 and all(type(x) in (int,float) and abs(x)<8192 for x in a) for a in pts))
   for x in roomers(id):
    if x!=p:emit(x,'ink',seat=p.seat,points=pts,c=str(m['c'])[:8],size=min(250,int(m['size'])))
  if op=='frame':
   body=m['body'];full=bool(m.get('full'));validate(body)
   rawbody=json.dumps(body,separators=(',',':')).encode()
   data=zlib.compress(rawbody,2)
   if not full:
    totals=one('select count(*),coalesce(sum(length(body)),0) from frames where room=? and seat=?',id,p.seat)
    require(totals[0]<165 and totals[1]+len(data)<=12000000,'请先保存副本，当前画位已满')
   require(len(data)<5000000,'图层数据过大，请复制到个人画廊')
   q('BEGIN')
   try:
    if full:q('delete from frames where room=? and seat=?',id,p.seat)
    q('insert into frames(room,seat,body) values(?,?,?)',id,p.seat,data)
    q('update rooms set updated=? where id=?',time.time_ns()//1000000,id);q('COMMIT')
   except:q('ROLLBACK');raise
   for x in roomers(id):
    if x!=p:emit(x,'frame',seat=p.seat,body=body,full=full)
   emit(p,'saved')
  if op=='cover':
   v=m['data'];require(len(v)<45000 and v.startswith('data:image/jpeg;base64,'));q('update rooms set cover=?,updated=? where id=?',v,time.time_ns()//1000000,id)
  return
 if op=='join' or op=='thumb':
  r=one('select * from rooms where id=?',rid)
  require(r and (access(p,r) or (r['link'] and m.get('link')==r['link'])),'邀请已失效或房间不可见')
  if op=='thumb':emit(p,'thumb',id=rid,data=r['cover']);return
  seats=roomers(rid);require(len(seats)<4,'房间已满')
  prior=one("select seat from visits where room=? and name=?",rid,name)
  available=[i for i in range(4) if i not in [x.seat for x in seats]]
  p.seat=prior[0] if prior and prior[0] in available else available[0];p.room=rid
  if name:q("insert or replace into visits values(?,?,?)",rid,name,p.seat)
  emit(p,'start',id=rid,title=r['title'],seat=p.seat,owner=r['owner'],mode=r['mode'])
  for f in q('select seat,body from frames where room=? order by id',rid):
   enqueue(p,(f[0],f[1]),len(f[1]))

  emit(p,'ready');notify(rid);return
 require(name,'请先登录')
 if op=='friend':
  n=m['name'];require(n!=name and one('select 1 from users where name=?',n),'请填写其他用户的准确名称')
  q('insert or ignore into friends values(?,?)',name,n)
  for x in peers:
   if x.name==n and not x.room:lobby(x)
 elif op=='create':
  title=m['title'].strip();require(0<len(title)<=28,'填写房间名称')
  require(one('select count(*) from rooms where owner=?',name)[0]<20,'每个账号最多创建 20 个房间')
  rid=token();q('insert into rooms values(?,?,?,?,?,?,?)',rid,title,name,'私有','','',time.time_ns()//1000000);emit(p,'created',id=rid)
 else:
  r=one('select * from rooms where id=? and owner=?',rid,name);require(r)
  if op=='delete':
   require(not roomers(rid),'有人正在绘画，暂时无法删除')
   q('begin')
   try:
    for table in ['frames','visits','invites']:q('delete from '+table+' where room=?',rid)
    q('delete from rooms where id=?',rid);q('commit')
   except:q('rollback');raise
  elif op=='mode':
   require(m['mode'] in ('公开','好友','私有'));q('update rooms set mode=? where id=?',m['mode'],rid)
  elif op=='invite':
   require(friends(name,m['name']));q('insert or ignore into invites values(?,?)',rid,m['name'])
   for x in peers:
    if x.name==m['name']:emit(x,'notice',text='收到房间邀请 · '+r['title'])
  elif op=='link':
   k=r['link'] or token();q('update rooms set link=? where id=?',k,rid);emit(p,'link',url='https://mica.xunpigeon.top/draw/#tea='+rid+'.'+k)
  elif op=='revoke':
   q("update rooms set link='' where id=?",rid);q('delete from invites where room=?',rid);emit(p,'notice',text='邀请已撤销')
  else:raise ValueError('无效操作')
 if not p.room:lobby(p)
async def writer(p):
 while True:
  global queued
  msg,n=await p.out.get();queued-=n;p.queued-=n
  if isinstance(msg,tuple):
   seat,blob=msg
   msg='{"type":"frame","seat":%d,"full":false,"body":'%seat+zlib.decompress(blob).decode()+'}'
  await p.send(msg);traffic[1]+=len(msg.encode())
  if not p.out.empty():await asyncio.sleep(0)
semaphore=asyncio.Semaphore(2)
async def connect(p):
 if len(peers)>=128:await p.close(1013);return
 global queued
 p.queued=0;p.blocked=False;p.room=None;p.name='';p.out=asyncio.Queue(800);peers.add(p);task=asyncio.create_task(writer(p))
 try:
  allowance=16000000;budget=120;last=time.monotonic()
  async for raw in p:
   try:
    traffic[0]+=len(raw) if isinstance(raw,bytes) else len(raw.encode())
    t=time.monotonic();allowance=min(16000000,allowance+(t-last)*128000)-len(raw)
    if allowance<0:await p.close(1008);break
    budget=min(120,budget+30*(t-last));last=t
    if isinstance(raw,bytes):
     require(p.room and len(raw)==13)
     x=int.from_bytes(raw[4:6],'little',signed=True);y=int.from_bytes(raw[6:8],'little',signed=True)
     pts=[[x,y,raw[8]]]
     for i in (9,11):
      a=int.from_bytes(raw[i:i+2],'little');x+=(a&31)-16;y+=((a>>5)&31)-16;pts.append([x,y,(a>>10)*4])
     m=dict(op='ink',points=pts,size=raw[0],c='#'+raw[1:4].hex())
    else:m=json.loads(raw)
    op=m['op'];budget-=25 if op in ('register','login','join') else 1
    if budget<0:await p.close(1008);break
    if p.room and op not in ('ink','frame','cover','leave','invite','mode','link','revoke'):continue
    await handle(p,m)
   except (ValueError,KeyError,TypeError,AttributeError,sqlite3.Error,OverflowError) as ex:
    emit(p,'error',text=str(ex) if type(ex)==ValueError and len(str(ex))<65 else '请求失败')
 except ConnectionClosed:pass
 finally:
  leave(p);peers.discard(p);task.cancel();queued-=p.queued;await asyncio.gather(task,return_exceptions=True)
async def main():
 stats=asyncio.create_task(metrics())
 async with serve(connect,'127.0.0.1',18761,max_queue=2,max_size=8*1024*1024,ping_interval=25,origins=['https://mica.xunpigeon.top','https://mica.localhost','null','file://',None]):await asyncio.Future()
asyncio.run(main())
