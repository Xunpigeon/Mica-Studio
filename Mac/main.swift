import Cocoa
import WebKit
final class Studio: NSObject, NSApplicationDelegate, WKScriptMessageHandler, WKNavigationDelegate, WKUIDelegate {
 var window:NSWindow!
 var page:WKWebView!
 func applicationDidFinishLaunching(_ notification: Notification) {
 let config=WKWebViewConfiguration()
 let controller=config.userContentController
 controller.add(self,name:"disk")
 let js="""
 const originalClick=HTMLAnchorElement.prototype.click;
 HTMLAnchorElement.prototype.click=function(){
 if(!this.download)return originalClick.call(this);
 let name=this.download;
 fetch(this.href).then(r=>r.blob()).then(b=>{let r=new FileReader();r.onload=()=>window.webkit.messageHandlers.disk.postMessage([name,r.result.split(',')[1]]);r.readAsDataURL(b)})
 }
 """
 controller.addUserScript(WKUserScript(source:js,injectionTime:.atDocumentEnd,forMainFrameOnly:true))
 page=WKWebView(frame:.zero,configuration:config)
 page.uiDelegate=self
 page.navigationDelegate=self
 window=NSWindow(contentRect:NSRect(x:0,y:0,width:1200,height:770),styleMask:[.titled,.closable,.miniaturizable,.resizable],backing:.buffered,defer:false)
 window.title="Mica Studio"
 window.minSize=NSSize(width:800,height:560)
 window.contentView=page
 window.center()
 window.makeKeyAndOrderFront(nil)
 window.isReleasedWhenClosed=false
 let menu=NSMenu()
 let app=NSMenuItem()
 menu.addItem(app)
 let m=NSMenu()
 app.submenu=m
 m.addItem(withTitle:"退出 Mica Studio",action:#selector(NSApplication.terminate(_:)),keyEquivalent:"q")
 let edit=NSMenuItem()
 menu.addItem(edit)
 let em=NSMenu(title:"编辑")
 edit.submenu=em
 for (title,action,key) in [("剪切","cut:","x"),("复制","copy:","c"),("粘贴","paste:","v"),("全选","selectAll:","a")] {em.addItem(withTitle:title,action:Selector(action),keyEquivalent:key)}
 NSApp.mainMenu=menu
 let url=Bundle.main.url(forResource:"index",withExtension:"html")!
 page.loadFileURL(url,allowingReadAccessTo:url)
 NSApp.activate(ignoringOtherApps:true)
 }
 func applicationShouldTerminateAfterLastWindowClosed(_ sender:NSApplication)->Bool {true}
 func webView(_ webView:WKWebView,decidePolicyFor navigationAction:WKNavigationAction,decisionHandler:@escaping(WKNavigationActionPolicy)->Void){
 decisionHandler(navigationAction.request.url?.isFileURL == true ? .allow : .cancel)
 }
 func webView(_ webView:WKWebView,runOpenPanelWith parameters:WKOpenPanelParameters,initiatedByFrame frame:WKFrameInfo,completionHandler:@escaping([URL]?)->Void){
 let o=NSOpenPanel()
 o.allowsMultipleSelection=parameters.allowsMultipleSelection
 o.beginSheetModal(for:window){response in completionHandler(response == .OK ? o.urls : nil)}
 }
 func userContentController(_ userContentController:WKUserContentController,didReceive message:WKScriptMessage){
 guard message.frameInfo.isMainFrame,let a=message.body as? [String],a.count==2,let bytes=Data(base64Encoded:a[1]) else{return}
 let panel=NSSavePanel()
 panel.nameFieldStringValue=(a[0] as NSString).lastPathComponent
 panel.beginSheetModal(for:window){ result in
 if result == .OK,let url=panel.url {do {try bytes.write(to:url,options:.atomic)} catch {NSApp.presentError(error)}}
 }
 }
}
let app=NSApplication.shared
let delegate=Studio()
app.setActivationPolicy(.regular)
app.delegate=delegate
app.run()