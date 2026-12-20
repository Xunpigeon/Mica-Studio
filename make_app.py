"""Build the standalone editor without the Toy SDK or account dependency."""
from pathlib import Path
import re
root=Path(__file__).resolve().parent
src=(root/'index.html').read_text(encoding='utf8')
s=src[:src.index("<script>if(location.protocol===")]+src[src.rindex('<script>'):]
def section(a,b,text):
 global s
 i=s.index(a);j=s.index(b,i+len(a));s=s[:i]+text+s[j:]
section('let unlocked=false,','async function loadTips()',"""const unlocked=true;
let fanTips=[],tip=null,tipBuffer=null,tint='',tipDbLoaded=false;
function fanMenu(){}
""")
section('studio24.init();selectTool(tool);boot().then(', '</script>',"""studio24.init();selectTool(tool);
boot().then(async()=>{
 await loadTips();
 if(tool==='画笔'&&!stroke&&studio24.baseID()!=='b0')await studio24.use(studio24.get(studio24.baseID()),false);
 if(menu==='画笔')openMenu('画笔',true)
})
""")
s=s.replace("if(!unlocked&&k==='动画辅助')k='关注解锁';","")
s=s.replace("if(!unlocked){if(which==='木偶'){close();return openMenu('关注解锁',true)}if(cfg.tab==='木偶')cfg.tab='图片'}","")
s=re.sub(r"if\([^()]*\)return openMenu\('关注解锁'\);","",s)
s=s.replace("unlocked?'＋ 导入本地笔刷':'关注解锁',()=>unlocked?chooseBrush():openMenu('关注解锁')","'＋ 导入本地笔刷',chooseBrush")
s=s.replace("locked?openMenu('关注解锁'):reveal()","reveal()")
s=re.sub(r"if\(!unlocked\)\{btn\('动态色彩与笔尖参数.*?;return\}","",s)
s=re.sub(r"panel.dataset.page=k;if\(k==='关注解锁'.*?;","panel.dataset.page=k;",s)
s=s.replace('保存与解锁','保存与导入').replace('关注当前 Toy 发布者后重新验证，可用笔刷库、导入、动态笔尖、木偶和动画辅助。','在笔刷库中导入本地笔尖，或左滑复制已有笔刷。').replace('当前浏览器','当前设备').replace("'高级功能'","'导入笔刷'")
assert not any(x in s for x in ('关注','getAuthorRelation','validateFan','needCheck'))
from tea.integrate import integrate
s=integrate(s)
(root/'app.html').write_text(s,encoding='utf8')
