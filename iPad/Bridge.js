(() => {
  const send = msg => window.webkit.messageHandlers.mica.postMessage(msg);
  const original = HTMLAnchorElement.prototype.click;
  let running = false, previous = '橡皮';
  window.micaTool = mode => {
    if (!ready || stroke || drag || document.querySelector('dialog[open]')) return;
    if (mode === 'palette') return openMenu('颜色');
    let old = tool;
    selectTool(mode === 'previous' ? previous : tool === '橡皮' ? '画笔' : '橡皮');
    previous = old;
  };
  HTMLAnchorElement.prototype.click = async function() {
    if (!this.download || !/^(data|blob):/.test(this.href)) return original.call(this);
    if (running) return;
    running = true;
    let started = false;
    try {
      const response = await fetch(this.href);
      const blob = await response.blob();
      const name = this.download.replace(/[\\/:\x00-\x1f]/g, '_');
      await send({op:'begin',name});
      started = true;
      for (let i=0;i<blob.size;i+=393216) {
        const data = await new Promise((resolve,reject) => {
          const reader = new FileReader();
          reader.onload = () => resolve(reader.result.split(',')[1]);
          reader.onerror = reject;
          reader.readAsDataURL(blob.slice(i,i+393216));
        });
        await send({op:'append',data});
      }
      await send({op:'finish'});
    } catch (error) {
      if (started) await send({op:'cancel'}).catch(()=>{});
      toast('导出未完成，请重试');
    } finally { running = false; }
  };
})();