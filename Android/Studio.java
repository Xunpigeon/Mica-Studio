package top.xunpigeon.mica;
import android.app.*;import android.os.*;import android.webkit.*;import android.view.*;import android.net.*;import android.content.*;import android.widget.*;import java.io.*;
public class Studio extends Activity{
 WebView w; ValueCallback<Uri[]> pick; byte[] pending;
 public void onCreate(Bundle b){
 super.onCreate(b);w=new WebView(this);setContentView(w);
 w.setOnApplyWindowInsetsListener((v,i)->{v.setPadding(i.getSystemWindowInsetLeft(),i.getSystemWindowInsetTop(),i.getSystemWindowInsetRight(),i.getSystemWindowInsetBottom());return i;});
 WebSettings s=w.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(true);s.setAllowUniversalAccessFromFileURLs(false);
 w.setWebViewClient(new WebViewClient(){public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}
 public void onPageFinished(WebView v,String url){if(url.equals("file:///android_asset/index.html"))v.evaluateJavascript("(()=>{const a=HTMLAnchorElement.prototype.click;HTMLAnchorElement.prototype.click=function(){if(!this.download)return a.call(this);let f=this.download;fetch(this.href).then(r=>r.blob()).then(b=>{let r=new FileReader();r.onload=()=>MicaDisk.write(f,r.result.split(',')[1]);r.readAsDataURL(b)})}})()",null);}});
 w.setWebChromeClient(new WebChromeClient(){public boolean onShowFileChooser(WebView v,ValueCallback<Uri[]> cb,FileChooserParams p){if(pick!=null)pick.onReceiveValue(null);pick=cb;Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*").putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);startActivityForResult(i,1);return true;}});
 w.addJavascriptInterface(new Object(){@JavascriptInterface public void write(String n,String a){runOnUiThread(()->{if(pending!=null)return;try{pending=android.util.Base64.decode(a,0);startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/octet-stream").putExtra(Intent.EXTRA_TITLE,n),2);}catch(Exception e){pending=null;notice("导出失败");}});}},"MicaDisk");w.loadUrl("file:///android_asset/index.html");}
 void notice(String s){Toast.makeText(this,s,Toast.LENGTH_SHORT).show();}
 protected void onActivityResult(int c,int result,Intent i){super.onActivityResult(c,result,i);if(c==1&&pick!=null){Uri[] u=WebChromeClient.FileChooserParams.parseResult(result,i);if(i!=null&&i.getClipData()!=null){ClipData a=i.getClipData();u=new Uri[a.getItemCount()];for(int j=0;j<u.length;j++)u[j]=a.getItemAt(j).getUri();}pick.onReceiveValue(u);pick=null;}
 if(c==2){byte[] data=pending;pending=null;if(result==RESULT_OK&&i!=null&&data!=null){try(OutputStream out=getContentResolver().openOutputStream(i.getData())){out.write(data);notice("已保存");}catch(Exception e){notice("保存失败");}}}}
 protected void onPause(){w.evaluateJavascript("if(typeof ready!=='undefined'&&ready)save(false)",null);super.onPause();}
 public void onBackPressed(){w.evaluateJavascript("(()=>{if(document.querySelector('dialog[open]'))document.querySelector('dialog[open]').close();else if(!panel.hidden)closeMenu();else if(ready)document.querySelector('#back').click();else return false;return true})()",r->{if(!"true".equals(r))moveTaskToBack(true);});}
}