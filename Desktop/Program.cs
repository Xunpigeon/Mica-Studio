using Microsoft.Web.WebView2.WinForms;
using Microsoft.Web.WebView2.Core;
using System.Text.Json;
using System.Reflection;
class Studio:Form {
 readonly WebView2 web=new(){Dock=DockStyle.Fill,DefaultBackgroundColor=Color.FromArgb(25,26,29)};
#if MICA_PORTABLE
 readonly string dir=Path.Combine(AppContext.BaseDirectory,"Data");
 const string Edition="Mica Studio Portable";
#else
 readonly string dir=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"MicaStudio");
 const string Edition="Mica Studio";
#endif
 const string origin="https://mica.localhost/";
 CoreWebView2 engine=>web.CoreWebView2;
 string recovery=>Path.Combine(dir,"Recovery.mica");
 bool closing;
 [STAThread] static void Main(){ApplicationConfiguration.Initialize(); Application.Run(new Studio());}
 Studio(){
 Icon=System.Drawing.Icon.ExtractAssociatedIcon(Application.ExecutablePath);Text=Edition;MinimumSize=new Size(840,580);WindowState=FormWindowState.Maximized;AllowDrop=true;
 var bar=new MenuStrip{BackColor=Color.FromArgb(35,36,40),ForeColor=Color.White,RenderMode=ToolStripRenderMode.System};
 void item(string label,string cmd,Keys keys=Keys.None){var b=new ToolStripMenuItem(label,null,(_,_)=>Command(cmd)){ShortcutKeys=keys};bar.Items.Add(b);}
 item("打开工程   Ctrl+O","open",Keys.Control|Keys.O);item("另存工程   Ctrl+Shift+S","save",Keys.Control|Keys.Shift|Keys.S);item("恢复快照","restore");item("全屏   F11","full",Keys.F11);
 Controls.Add(web);Controls.Add(bar); MainMenuStrip=bar;
 Shown+=async(_,_)=>{try{
 try{Directory.CreateDirectory(dir);}catch(Exception ex){MessageBox.Show("请将程序放在可写的文件夹内。\n"+ex.Message,Edition);Close();return;}
 await web.EnsureCoreWebView2Async(await CoreWebView2Environment.CreateAsync(null,Path.Combine(dir,"Profile")));
 engine.Settings.AreBrowserAcceleratorKeysEnabled=false;
 engine.Settings.AreDevToolsEnabled=false;
 engine.Settings.IsStatusBarEnabled=false;
 engine.NavigationStarting+=(_,e)=>e.Cancel=e.Uri!=origin;
 engine.NewWindowRequested+=(_,e)=>e.Handled=true;
 engine.AddWebResourceRequestedFilter(origin+"*",CoreWebView2WebResourceContext.All);
 engine.WebResourceRequested+=(_,e)=>{if(e.Request.Uri==origin)e.Response=engine.Environment.CreateWebResourceResponse(Assembly.GetExecutingAssembly().GetManifestResourceStream("editor"),200,"OK","Content-Type: text/html; charset=utf-8");};
 engine.WebMessageReceived+=(_,e)=>{if(e.Source!=origin)return;try{var a=e.TryGetWebMessageAsString();if(a.StartsWith("snapshot:")){Atomic(recovery,a[9..]);}else if(a=="save"||a=="open"||a=="full")BeginInvoke(()=>Command(a));else if(a=="ready"){Text=Edition+"   /   0.4.0";if(Environment.GetCommandLineArgs().Contains("--smoke")){BeginInvoke(async ()=>{await Task.Delay(1800);File.WriteAllText(Path.Combine(dir,"startup.log"),await engine.ExecuteScriptAsync("typeof place24 + document.querySelectorAll('.art').length + ':' + unlocked + ':' + typeof window.toy"));Close();});return;}var f=Environment.GetCommandLineArgs().Skip(1).FirstOrDefault();if(f!=null&&f.EndsWith(".mica",StringComparison.OrdinalIgnoreCase))LoadFile(f);}}catch(Exception ex){Text="恢复快照未写入 "+ex.Message;}};
 await engine.AddScriptToExecuteOnDocumentCreatedAsync("window.micaFonts="+JsonSerializer.Serialize(FontFamily.Families.Select(f=>f.Name).ToArray()));engine.Navigate(origin);
 }catch(Exception e){MessageBox.Show(e.Message,"Mica · 请检查 WebView2 运行库");}};
 FormClosing+=async(_,e)=>{if(closing||engine==null)return;e.Cancel=true;closing=true;try{var s=await CaptureProject();if(s!="null")Atomic(recovery,s);}catch(Exception ex){if(MessageBox.Show(ex.Message+"\n仍然退出？","未能备份",MessageBoxButtons.YesNo)!=DialogResult.Yes){closing=false;return;}}Close();};
 }
 void Atomic(string path,string data){var tmp=path+"."+Guid.NewGuid()+".tmp";File.WriteAllText(tmp,data);File.Move(tmp,path,true);}
 Task<string> CaptureProject()=>engine.ExecuteScriptAsync("ready?snapshot():null");
 void LoadFile(string path){if(new FileInfo(path).Length>300000000)throw new IOException("工程过大");engine.PostWebMessageAsString(File.ReadAllText(path));}
 async void Command(string cmd){if(engine==null)return;try{
 if(cmd=="full"){bool full=FormBorderStyle==FormBorderStyle.None;WindowState=FormWindowState.Normal;FormBorderStyle=full?FormBorderStyle.Sizable:FormBorderStyle.None;MainMenuStrip.Visible=full;WindowState=FormWindowState.Maximized;return;}
 if(cmd=="save"){var data=await CaptureProject();if(data=="null")return;using var s=new SaveFileDialog{Filter="Mica 工程|*.mica",FileName="作品.mica"};if(s.ShowDialog()==DialogResult.OK)Atomic(s.FileName,data);return;}
 if(cmd=="restore"){if(File.Exists(recovery))LoadFile(recovery);else MessageBox.Show("暂无快照");return;}
 using var o=new OpenFileDialog{Filter="Mica 工程|*.mica"};if(o.ShowDialog()==DialogResult.OK)LoadFile(o.FileName);
 }catch(Exception e){MessageBox.Show(e.Message,"Mica");}}
}