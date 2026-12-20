const tea=(()=>{
const el=(tag,parent,cl='',t='')=>{let e=document.createElement(tag);e.className=cl;e.textContent=t;parent.append(e);return e}
function btn(parent,t,fn,cl=''){let b=el('button',parent,cl,t);b.onclick=fn;return b}
const root=el('section',gallery,'tea'),bar=el('div',root,'teaRow'),rooms=el('div',root,'teaRooms'),hdr=$('#shelf h1'),tab=btn($('#bar'),'茶绘',toggle,'teaTab'),box=el('dialog',document.body,'teaBox'),chip=btn(document.body,'茶绘',control,'teaChip');
root.hidden=chip.hidden=true;$('#logo').after(tab);
let ws,token='',me='',roster=[],room=null,prev=[],interval,timer,link='',serial=0,sent=0,trail=[],last=0,pending=0,joining=false,invite=null;
try{token=localStorage.getItem('mica.tea.session')||''}catch{}
let data=[],start=false,accessKey='',recent=false,retry=0;
function send(op,args={}){
 if(ws?.readyState!==1){toast('连接已断开，请重新进入茶绘');return false}
 let m=JSON.stringify({op,...args});ws.send(m);sent+=m.length;return true
}
function toggle(){
 if(room)return;
 root.hidden=!root.hidden;$('#shelf').hidden=actions.hidden=!root.hidden;tab.textContent=root.hidden?'茶绘':'画廊';
 if(root.hidden){clearInterval(interval);ws?.close();return}
 bar.replaceChildren();rooms.replaceChildren();el('h1',bar,'','茶绘');connect()
}
function connect(){
 clearInterval(interval);bar.replaceChildren();el('span',bar,'','连接中…')
 const c=ws=new WebSocket('wss://mica.xunpigeon.top/tea/socket');
 c.onopen=()=>{if(ws!==c)return c.close();send('hello',{key:token});interval=setInterval(()=>{if(!room&&!root.hidden&&!joining)send('list')},20000)}
 c.onmessage=e=>{if(ws!==c)return;try{receive(JSON.parse(e.data))}catch(err){console.error(err);toast('房间数据异常，请重新进入');c.close()}}
 c.onclose=()=>{if(ws!==c)return;clearInterval(interval);joining=false;if(room&&start){chip.textContent='已断线 · 保存副本';toast('同步已暂停');setTimeout(()=>{if(ws===c&&room&&!stroke&&!drag&&!pending&&!dirty&&!box.open&&retry++<3){invite=[room.id,accessKey];exit()}},2400)}else{room=null;bar.replaceChildren();btn(bar,'重新连接',connect)}}
}
function dialog(t){box.replaceChildren();let r=el('div',box,'teaRow');el('h3',r,'',t);btn(r,'×',()=>box.close());if(!box.open)box.showModal()}
function input(ph,pw=false){let a=el('input',box);a.placeholder=ph;a.type=pw?'password':'text';a.autocomplete=pw?'current-password':'off';return a}
function auth(){
 dialog('茶绘账号');let u=input('用户名 · 2 至 20 字'),p=input('密码 · 至少 8 位',true),r=el('div',box,'teaRow')
 for(let [t,k] of [['登录','login'],['注册','register']])btn(r,t,()=>{send(k,{name:u.value.trim(),pw:p.value});p.value='';box.close()})
 el('small',box,'','仅用于茶绘。请使用独立密码，暂不支持找回。')
}
function friends(){
 dialog('好友');let a=input('输入好友的完整用户名');btn(box,'发送请求',()=>{send('friend',{name:a.value.trim()});box.close()})
 for(let f of roster){let r=el('div',box,'teaRow');el('span',r,'',f.name);if(f.state==='请求')btn(r,'接受',()=>{send('friend',{name:f.name});box.close()});else el('small',r,'',f.state==='好友'?(f.online?'在线':'离线'):f.state)}
}
function manage(id,mode){
 dialog('房间管理');let r=el('div',box,'teaRow')
 for(let m of ['私有','好友','公开'])btn(r,m==='好友'?'仅好友':m,()=>{send('mode',{id,mode:m});if(room)room.mode=m;box.close()},m===mode?'on':'')
 if(!room)btn(box,'删除房间',()=>{if(confirm('永久删除这间画室及全部画稿？')){send('delete',{id});box.close()}})
 btn(box,'生成邀请链接',()=>send('link',{id}));btn(box,'撤销全部邀请',()=>{send('revoke',{id});box.close()})
 el('small',box,'','新权限适用于之后的加入。有效邀请可跨越可见范围，已进房的画友不受影响。')
 for(let f of roster.filter(f=>f.state==='好友'))btn(box,'邀请 '+f.name,()=>{send('invite',{id,name:f.name});box.close()})
}
function lobby(m){
 me=m.name;roster=m.friends;if(room)return
 bar.replaceChildren();el('h1',bar,'','茶绘');btn(bar,'刷新',()=>send('list'))
 if(me){btn(bar,'好友'+(roster.some(f=>f.state==='请求')?' •':''),friends);btn(bar,me,()=>{dialog(me);btn(box,'退出账号',()=>{send('logout',{key:token});box.close()})})}
 else btn(bar,'登录 / 注册',auth)
 btn(bar,'＋ 新房间',()=>{if(!me)return auth();dialog('新建私有房间');let a=input('给房间起个名字');btn(box,'创建',()=>{send('create',{title:a.value});box.close()})},'on')
 btn(bar,recent?'显示全部':'我的房间',()=>{recent=!recent;lobby(m)})
 btn(bar,'邀请码',()=>{dialog('加入房间');let a=input('粘贴链接或邀请码');btn(box,'加入',()=>{let v=a.value.trim().split('#tea=').pop().split('.');if(v.length!==2)return toast('邀请码格式不正确');box.close();join(...v)})})
 btn(bar,'恢复画位',async()=>{let d=conn&&await fetchDoc('teaRecovery');if(!d)return toast('暂无本机备份');let id=uid();d={...d,id,title:d.title+' · 恢复'};list.unshift({id,W:d.W,H:d.H,title:d.title,thumb:d.thumb,sample:0});if(await persist(d))toast('上次的个人画位已恢复到画廊')})
 let old=new Map([...rooms.children].map(c=>[c.dataset.room,c]));rooms.replaceChildren()
 if(!m.rooms.length)el('p',rooms,'','还没有可见房间。登录后，邀请朋友一起画。')
 for(let r of m.rooms){if(recent&&!(r.visited||me===r.owner||r.invite))continue;
 let c=old.get(r.id)||document.createElement('article');rooms.append(c);c.dataset.room=r.id
 let img=c.querySelector('img');c.replaceChildren();let go=btn(c,'',()=>join(r.id),'teaGo')
 if(!img){img=el('img',go);img.alt=''}else go.append(img)
 if(img.dataset.rev!=r.rev){let observer=new IntersectionObserver(entries=>{if(entries[0].isIntersecting){observer.disconnect();if(!room&&img.isConnected){img.dataset.rev=r.rev;send('thumb',{id:r.id})}}});img.obs?.disconnect();img.obs=observer;observer.observe(img)}
 let row=el('div',c,'teaRow');btn(row,r.title,()=>join(r.id));if(me===r.owner)btn(row,'•••',()=>manage(r.id,r.mode))
 el('small',c,'',r.owner+'  ·  '+r.mode+'  ·  '+r.count+'/4 在线'+(r.invite?'  ·  已邀请':'')+' · '+new Date(r.rev).toLocaleString())
 }
 if(invite){let v=invite;invite=null;join(...v)}
}
function join(id,link=''){if(!joining&&!room){accessKey=link;joining=send('join',{id,link})}}
function receive(m){
 switch(m.type){
 case 'lobby':lobby(m);break;
 case 'key':token=m.key;try{localStorage.setItem('mica.tea.session',token)}catch{}break;
 case 'thumb':{let i=rooms.querySelector('[data-room="'+m.id+'"] img');if(i&&m.data)i.src=m.data;break}
 case 'created':join(m.id);break;
 case 'link':{dialog('邀请画友');let a=input('链接');a.value=m.url;a.readOnly=true;btn(box,'显示邀请码',()=>{a.value=m.url.split('#tea=')[1];a.select()});btn(box,'复制链接',async()=>{a.select();try{await navigator.clipboard.writeText(a.value);box.close();toast('链接已复制')}catch{document.execCommand('copy')}});break}
 case 'notice':toast(m.text);break;
 case 'error':joining=false;if(room&&pending){room.failed=true;dirty=true;}toast(m.text);if(room&&pending)chip.textContent='未保存 · 请存副本';break;
 case 'start':room=m;start=false;pending=serial=0;data=[[],[],[],[]];prev=[];trail=[];init(1024,768);break
 case 'frame':applyFrame(m);break
 case 'ready':
 joining=false;start=true;L=data[room.seat].length?data[room.seat]:[layer('画位 '+(room.seat+1))];idx=L.length-1;
 prev=L.map(l=>({a:new Uint32Array(l.g.getImageData(0,0,W,H).data.buffer),b:l.mask?new Uint32Array(l.mask.g.getImageData(0,0,W,H).data.buffer):null}));last=Date.now();active({id:uid(),title:room.title},false);chip.hidden=false;toast('画位 '+(room.seat+1)+' · 每人独立图层组');break;
 case 'members':if(room){room.members=m.members;status()}break;
 case 'ink':if(room)preview(m);break;
 case 'saved':retry=0;pending=Math.max(0,pending-1);status();if(!pending&&room?.waiting){room.waiting=false;leave()}break;
 case 'left':exit();break
 }
}
function status(){if(room)chip.textContent='茶绘 '+(room.members?.length||1)+'/4 · '+(pending?'保存中':'画位 '+(room.seat+1))}
function control(){
 if(!room)return;dialog(room.title);el('p',box,'',(room.members||[]).map(x=>(x.seat+1)+' · '+x.name).join('　'))
 el('small',box,'','每人编辑自己的图层组。画位编号大的显示在上方。离开后下一位画友可接手此组。')
 if(me&&room.owner===me)btn(box,'房间管理',()=>manage(room.id,room.mode))
 btn(box,'复制到个人画廊',copy);btn(box,'离开房间',()=>{box.close();leave()})
}
async function copy(){
 if(!room||stroke)return;let id=uid(),d=snapshot();d.id=id;d.title=room.title+' 副本';d.layers=[]
 for(let group of groups()){if(!group.length)continue;let c=canvas(),g=c.getContext('2d');for(let l of group)if(l.visible){g.globalAlpha=l.a;g.globalCompositeOperation=l.mode;g.drawImage(maskedCanvas(l),0,0)}d.layers.push({name:'画位 '+(d.layers.length+1),url:c.toDataURL(),visible:true,a:1,mode:'source-over'})}
 d.idx=d.layers.length-1;list.unshift({id,W,H,title:d.title,thumb:tiny(paper),sample:0});if(await persist(d))toast('已复制，每个画位保留一层');box.close()
}
function exit(){for(let line of Object.values(room?.lines||{})){line.tag?.remove();line.remove()}
 clearTimeout(timer);clearTimeout(autosave);room=null;prev=[];data=[];start=joining=dirty=false;chip.hidden=true;box.close();$('#back').click();if(ws.readyState!==1)connect()
}
function leave(){
 if(stroke||drag)return
 if(ws.readyState!==1){if(pending||dirty){if(!confirm('有未同步的绘画，确定离开？建议先复制到个人画廊。'))return}exit();return}
 if(room.failed){if(confirm('同步失败，建议先复制到个人画廊。仍要离开吗？')){ws.close();exit()}return}
 flush();if(pending){room.waiting=true;return}cover();send('leave')
}
function groups(){return data.map((a,i)=>i===room.seat?L:a)}
function pack(g,old){
 const a=new Uint32Array(g.getImageData(0,0,W,H).data.buffer),b=new Uint8Array(a.length*7+16),v=new DataView(b.buffer);let j=0;
 for(let i=0;i<a.length;){if(a[i]===(old?old[i]:0)){i++;continue}
 let k=i;while(i<a.length&&i-k<65535&&a[i]!== (old?old[i]:0))i++;
 v.setUint32(j,k,true);v.setUint16(j+4,i-k,true);j+=6;b.set(new Uint8Array(a.buffer,k*4,(i-k)*4),j);j+=(i-k)*4}
 let str='';for(let k=0;k<j;k+=16384)str+=String.fromCharCode(...b.subarray(k,Math.min(j,k+16384)))
 return [a,btoa(str)]
}
function unpack(l,str){
 let raw=atob(str),b=Uint8Array.from(raw,x=>x.charCodeAt(0)),v=new DataView(b.buffer),im=l.g.getImageData(0,0,W,H)
 for(let i=0;i<b.length;){let k=v.getUint32(i,true),n=v.getUint16(i+4,true);i+=6;im.data.set(b.subarray(i,i+4*n),k*4);i+=n*4}
 l.g.putImageData(im,0,0);cachedPixels.delete(l.c)
}
function applyFrame(m){
 if(!start&&room.seat===m.seat)serial++;let old=m.full?[]:data[m.seat];data[m.seat]=m.body.map((a,i)=>{
 let l=old[i]||layer();l.name=a.name;l.visible=!!a.visible;l.mode=a.mode;l.a=a.a;l.lock=!!a.lock;l.alphaLock=!!a.alphaLock;l.clipped=!!a.clipped;l.maskHidden=!!a.maskHidden;if(a.v)drawVector(l,a.v)
 if(a.pixels)unpack(l,a.pixels);if(a.hasMask){l.mask=l.mask||layer('图层蒙版');if(a.mask)unpack(l.mask,a.mask)}else l.mask=null;return l})
 if(start){render();room.lines?.[m.seat]?.tag?.remove();room.lines?.[m.seat]?.remove();if(room.lines)delete room.lines[m.seat]}
}
function rand(s){s.rng=(Math.imul(1664525,s.rng??s.seed)+1013904223)>>>0;return s.rng/4294967296}
let scratch
function drawVector(l,v){
 const random={seed:v.seed},pts=v.p;let c=scratch||(scratch=canvas(1024,768)),g=c.getContext('2d')
 g.clearRect(0,0,W,H);g.fillStyle=v.c
 let x=0,y=0,p=0
 for(let i=0;i<pts.length;i+=4){
 let X=pts[i]/8,Y=pts[i+1]/8,P=pts[i+2]/255,n=pts[i+3]
 for(let j=1;j<=n;j++){
 let t=j/n,a=p+(P-p)*t,r=v.d*(v.min+(1-v.min)*a)/2
 g.globalAlpha=v.flow?1-Math.pow(1-a,v.flow):1
 if(v.nibs){
 let side=v.nibs[i/2]/255,long=r*(1+side*5),short=r*(1+side*.65),d=r*2,dust=Math.max(.85,Math.min(2,d*.105))
 g.save();g.translate(x+(X-x)*t,y+(Y-y)*t);g.rotate(v.nibs[i/2+1]/100);g.globalAlpha*=.35-.22*side
 for(let k=0,count=Math.min(1700,Math.ceil(d*(1.8+6*side)));k<count;k++){
 let theta=rand(random)*6.283,rho=Math.pow(rand(random),.74)
 g.fillRect(long*rho*Math.cos(theta),short*rho*Math.sin(theta),dust*(1+side),dust)}
 g.restore();continue
 }
 g.beginPath();g.ellipse(x+(X-x)*t,y+(Y-y)*t,r,r*v.h,v.rot,0,7);g.fill()
 }
 x=X;y=Y;p=P
 }
 let d=l.g;d.save();d.globalAlpha=v.a;d.globalCompositeOperation=v.erase?'destination-out':v.lock?'source-atop':'source-over';d.drawImage(c,0,0);d.restore();cachedPixels.delete(l.c)
}
function endStroke(s){
 trail=[]
 if(!room||room.failed||!s.net||!s.net.length||s.net.length>8192||s.net.reduce((a,b,i)=>i%4===3?a+b:a,0)>12000||s.shape||s.isMask||selection||sym!=='无'||(brush!==0&&brush!==1)||tip||grain||scatter||!['画笔','橡皮'].includes(tool)||s.l!==L[idx]||ws.readyState!==1||s.firstDirty||serial>=160)return
 let profile=studio24.get(studio24.baseID())
 if(tool==='画笔'&&(profile.mode!=='单色'||profile.jitter))return
 let v={p:s.net,c:color,d:+size.value,min:pressure?(tool==='橡皮'?.07:profile.min):1,h:roundness,rot:tilt-.65,a:alpha.value/100,flow:flow&&s.pen?Math.max(.04,Math.min(1,spacing)):0,erase:tool==='橡皮',lock:!!s.l.alphaLock}
 if(brush===1){if(!s.nibs||s.nibs.length<v.p.length/2||v.d*v.p.reduce((a,x,i)=>i%4===3?a+x:a,0)>60000)return;v.nibs=s.nibs.slice(0,v.p.length/2);v.seed=s.seed}
 let l=s.l;l.g.clearRect(0,0,W,H);l.g.drawImage(s.before,0,0);drawVector(l,v);render();
 let body=L.map((l,i)=>({name:l.name.slice(0,100),visible:l.visible,a:l.a,mode:l.mode,alphaLock:!!l.alphaLock,clipped:!!l.clipped,lock:!!l.lock,maskHidden:!!l.maskHidden,hasMask:!!l.mask,v:i===idx?v:null}))
 if(send('frame',{body})){
   dirty=false;serial++;pending++;status();prev[idx]={...prev[idx],a:new Uint32Array(l.g.getImageData(0,0,W,H).data.buffer)}
   if(Date.now()-last>60000)cover();localCopy()
 }
}
let localTimer
function localCopy(){
 clearTimeout(localTimer)
 localTimer=setTimeout(()=>{if(!room||!conn||!ready||stroke)return
 let c=conn.transaction('works','readwrite');c.objectStore('works').put({...snapshot(),thumb:tiny(paper),room:room.id,seat:room.seat},'teaRecovery')},1800)
}

function flush(){
 clearTimeout(timer);if(!room||!start||room.failed||!dirty||ws.readyState!==1)return;
 if(stroke||drag){schedule();return}
 let full=serial>=160,next=[],body=L.map((l,i)=>{
 let o=full?null:prev[i],a=pack(l.g,o?.a),b=l.mask?pack(l.mask.g,o?.b):[];next.push({a:a[0],b:b[0]})
 return {name:l.name.slice(0,100),visible:l.visible,a:l.a,mode:l.mode,alphaLock:!!l.alphaLock,clipped:!!l.clipped,lock:!!l.lock,maskHidden:!!l.maskHidden,hasMask:!!l.mask,pixels:a[1],mask:b[1]||''}})
 if(send('frame',{body,full})){prev=next;dirty=false;pending++;serial=full?0:serial+1;status();localCopy();if(Date.now()-last>60000)cover()}
}
function cover(){if(!room)return;last=Date.now();let c=canvas(240,180);c.getContext('2d').drawImage(paper,0,0,240,180);send('cover',{data:c.toDataURL('image/jpeg',.62)})}
function schedule(){if(ws?.readyState!==1)localCopy();clearTimeout(timer);timer=setTimeout(flush,95)}
let previousTime=0;function track(e){
 if(!room||!stroke||ws.readyState!==1)return;
 if(performance.now()-previousTime<28)return;previousTime=performance.now();let p=world(local(e));trail.push([Math.round(p.x),Math.round(p.y),Math.round(255*(e.pressure||.5))])
 if(trail.length>=3){
 let points=trail.splice(0),b=new Uint8Array(13),v=new DataView(b.buffer),[x,y,p]=points[0]
 b[0]=Math.min(250,+size.value);b.set(color.slice(1).match(/../g).map(h=>parseInt(h,16)),1);v.setInt16(4,x,true);v.setInt16(6,y,true);b[8]=p
 for(let i=1;i<3;i++){let [X,Y,P]=points[i],dx=X-x+16,dy=Y-y+16
 if(dx<0||dy<0||dx>31||dy>31)return send('ink',{points,size:+size.value,c:color})
 v.setUint16(7+i*2,dx|(dy<<5)|((P>>2)<<10),true);x=X;y=Y}
 ws.send(b);sent+=13
 }
}
function preview(m){
 room.lines??={};let c=room.lines[m.seat]
 if(!c){c=room.lines[m.seat]=el('canvas',stage,'teaInk');c.width=W;c.height=H}
 c.style.transform=paper.style.transform;let g=c.getContext('2d');g.strokeStyle=m.c;g.lineCap='round';
 for(let [x,y,p] of m.points){g.beginPath();g.moveTo(...(c.pt||[x,y]));g.lineWidth=Math.max(1,m.size*p/255);g.lineTo(x,y);g.stroke();c.pt=[x,y]}
 if(c.tag)c.tag.remove();let g2=c.getContext('2d');g2.save();g2.fillStyle='#493486';g2.font='15px sans-serif';c.tag=el('span',stage,'teaPointer',room.members?.find(x=>x.seat===m.seat)?.name||'访客');let pt=new DOMPoint(...c.pt).matrixTransform(new DOMMatrix(getComputedStyle(paper).transform));c.tag.style.left=pt.x+'px';c.tag.style.top=pt.y+'px';g2.restore()
 clearTimeout(c.timer);c.timer=setTimeout(()=>{c.tag?.remove();c.remove();if(room?.lines?.[m.seat]===c)delete room.lines[m.seat]},1500)
}
function fromURL(){let m=location.hash.match(/^#tea=([\w-]+)\.([\w-]+)$/);if(m&&!ready){invite=m.slice(1);history.replaceState(null,'',location.pathname);if(root.hidden)toggle();else send('list')}}
window.addEventListener('hashchange',fromURL)
return {rand,get active(){return !!room},groups,leave,schedule,flush,track,endStroke,fromURL,get stats(){return [sent,pending]}}
})();
