from pathlib import Path
def integrate(s):
 root=Path(__file__).parent
 def replace(a,b):
  nonlocal s
  assert a in s,a
  s=s.replace(a,b)
 replace('</style>',(root/'style.css').read_text(encoding='utf8')+'</style>')
 replace('studio24.init();selectTool(tool);',(root/'client.js').read_text(encoding='utf8').replace('const tea=','var tea=')+'\n'+(root/'input.js').read_text(encoding='utf8')+'\nstudio24.init();selectTool(tool);')
 replace('await loadTips();','await loadTips();tea.fromURL();')
 replace('function schedule(){if(!ready)return;dirty=true;', 'function schedule(){if(!ready)return;dirty=true;if(tea?.active)return tea.schedule();')
 replace('async function save(show=true){','async function save(show=true){if(tea?.active)return tea.flush();')
 replace("$('#back').onclick=()=>{","$('#back').onclick=()=>{if(tea?.active)return tea.leave();")
 replace('function resizeCanvas(w,h,m){',"function resizeCanvas(w,h,m){if(tea?.active)return toast('茶绘固定为 1024 × 768');")
 replace('limit=()=>Math.min(24,','limit=()=>tea?.active?8:Math.min(24,')
 replace('\ncomposite()\n','\nif(tea?.active){for(let stack of tea.groups())composite(stack)}else composite()\n')
 replace('function composite(){\n let base;\n for(let l of L)','function composite(stack=L){\n let base;\n for(let l of stack)')
 replace('function line(e,end=false){let s=stroke,',"""function line(e,end=false){
 if(tea?.active)tea.track(e);
 let tx=e.tiltX||0,ty=e.tiltY||0;
 if(e.pointerType==='pen'&&brush===1){
 let altitude=Number.isFinite(e.altitudeAngle)&&e.altitudeAngle>0&&(!tx&&!ty||e.altitudeAngle<1.56)?e.altitudeAngle:Math.PI/2-Math.atan(Math.hypot(Math.tan(tx*Math.PI/180),Math.tan(ty*Math.PI/180)));
 let q=Math.max(0,Math.min(1,(1.25-altitude)/.98));
 stroke.side=stroke.side==null?q:stroke.side*.55+q*.45;
 stroke.nib=(tx||ty?Math.atan2(ty,tx):e.azimuthAngle||0)-angle+Math.PI/2
 }
 if(tea?.active&&brush===1)(stroke.nibs??=[]).push(Math.round((stroke.side||0)*255),Math.round((stroke.nib||0)*100));
 let s=stroke,""")
 replace("else if(brush===1){g.globalAlpha*=.35;for(let i=0;i<d*1.8;i++){let t=Math.random()*6.283,a=Math.random()*r;g.fillRect(x+a*Math.cos(t),y+a*Math.sin(t),1.3,1.3)}}","""else if(brush===1){
 let side=s.side||0,long=r*(1+side*5),short=r*(1+side*.65),dust=Math.max(.85,Math.min(2,d*.105));
 g.save();g.translate(x,y);g.rotate(s.nib||0);g.globalAlpha*=.35-.22*side;
 for(let i=0,n=Math.min(1700,Math.ceil(d*(1.8+6*side)));i<n;i++){
 let t=(tea?.active?tea.rand(s):Math.random())*6.283,a=Math.pow(tea?.active?tea.rand(s):Math.random(),.74);
 g.fillRect(long*a*Math.cos(t),short*a*Math.sin(t),dust*(1+side),dust)
 }g.restore();r=long+3}""")
 replace('单指绘制，双指缩放、平移或旋转。','双击画布切换画笔与橡皮。石墨铅笔支持倾角，竖笔写线，侧锋铺色。单指绘制，双指缩放、平移或旋转。')
 replace("['绘制与视角','撤销与重做','复位','快速形状']","['双击','侧锋','绘制与视角','撤销与重做','复位','快速形状']")
 replace('stroke={before,l,isMask:', 'stroke={seed:(Math.random()*2147483647)|0,firstDirty:dirty,before,l,isMask:')
 replace('for(let i=1;i<=n;i++)stamp(a.x+', 'if(tea?.active)(s.net??=[]).push(Math.round(b.x*8),Math.round(b.y*8),Math.round(p*255),n);for(let i=1;i<=n;i++)stamp(a.x+')
 replace('else stamp(b.x,b.y,p);s.last=', 'else{if(tea?.active)s.net=[Math.round(b.x*8),Math.round(b.y*8),Math.round(p*255),1];stamp(b.x,b.y,p)}s.last=')
 replace('compose(cancel);stroke=null;', 'compose(cancel);stroke=null;if(!cancel&&tea?.active)tea.endStroke(s);')
 return s