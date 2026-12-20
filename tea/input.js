(()=>{
 if(location.hostname==='mica.xunpigeon.top'){
 let logo=$('#logo');logo.setAttribute('role','link');logo.title='返回官网';logo.tabIndex=0;logo.onclick=()=>location.assign('/');logo.onkeydown=e=>{if(e.key==='Enter')logo.click()}
 }
 let down,last;
 stage.addEventListener('pointerdown',e=>{
 if(!e.isPrimary||stroke||drag||menu||!['画笔','橡皮'].includes(tool)||e.button){last=down=null;return}
 if(last&&last.type===e.pointerType&&last.tool===tool&&performance.now()-last.t<290&&Math.hypot(last.x-e.clientX,last.y-e.clientY)<16&&last.it===historyList.at(-1)){
 e.stopImmediatePropagation();e.preventDefault();dismissShape();historyList.pop().fn();future=last.future;last=down=null;schedule();render();selectTool(tool==='橡皮'?'画笔':'橡皮');toast(tool);return}
 down={x:e.clientX,y:e.clientY,t:performance.now(),type:e.pointerType,tool,prev:historyList.at(-1),future}
 },true)
 stage.addEventListener('pointermove',e=>{if(down&&Math.hypot(down.x-e.clientX,down.y-e.clientY)>6)down=null},true)
 stage.addEventListener('pointerup',e=>{if(down&&performance.now()-down.t<200&&historyList.at(-1)&&historyList.at(-1)!==down.prev)last={...down,it:historyList.at(-1),t:performance.now()};else last=null;down=null})
 stage.addEventListener('pointercancel',()=>{last=down=null})
})();