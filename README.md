# Mica Studio
Windows x64 绘画客户端、单文件 Web 编辑器与官网。0.4.2 预览版。[插件、MCP 和快捷键使用说明](plugins/README.md)。构建官网需在 make_app.py 后运行 python build_online.py。iPad 编译见 [iPad/README.md](iPad/README.md)，协作部署和测试见 [tea/README.md](tea/README.md)。

## 同步开发
直接编辑根目录 index.html。浏览器可直接打开该文件。运行 python make_app.py 生成独立端 app.html，然后重新编译 Windows、Android 或 Mac 应用。site/ 只存放官网和界面截图。不要把用户草稿、服务器配置或凭据加入仓库。

Windows 上安装 Python 3、.NET 10 SDK、NSIS 3 和 WebView2 Runtime（可用环境变量 MAKENSIS 指定 makensis.exe），在仓库目录运行 build.cmd，输出见 dist。便携版数据在程序旁的 Data，安装版用户数据位于 %LOCALAPPDATA%/MicaStudio，Recovery.mica 是共用的一份最新恢复快照，重要作品请另存。支持 Ctrl+O、Ctrl+Shift+S、F11。命令行可传入一个 .mica 文件路径。
  
## 范围
画笔栅格化仍使用 Canvas 2D。PSD 读取普通像素层，Procreate 读取内嵌预览。Toy 关注关系由宿主验证，独立客户端不含 Toy SDK，单人功能可离线使用，茶绘需要网络。发布前在 Toy 里检查真实关注状态和触控笔。官网部署 site 目录，在 site/index.html 的 devices 区域维护四个百度网盘链接。

## 其他平台
Mac 构建见 Mac/README.txt。Windows 构建 Android 需 Python 3、JDK 17+ 和 Android SDK 35。运行 python Android/build.py <build-tools目录> <android.jar路径> <构建目录> <仓库外签名目录>，签名目录必须安全备份并在后续版本沿用。

## 发布检查
- 图片基准为 site/mica-512.png，Windows 使用 Desktop/Mica.ico。当前官网导航、分享卡片、标签和 Web 画廊已切换新 M 图标。
- Android 已替换 Android/res/drawable/mica.png，检查启动图标、最近任务、圆形及自适应图标裁切，沿用签名并递增 versionCode。
- Mac 已替换 Mac/mica.png 后运行 Mac/build.command，检查 App、Dock、Finder 及应用切换器。现有发布包不回溯替换。
- 下期视频更新片头、片尾、画廊录屏、下载卡片与双比例封面。Toy 发布时另传 4:3 海报与新方形图标。
- 编辑根目录 index.html 后运行 python make_app.py，再构建原生包。Toy ZIP 根目录只放 index.html。
