在 macOS 13 或更新版本上解压整个文件夹，保持上级目录的 index.html 与 Mac 文件夹相邻。
打开终端，输入 cd 加空格，将 Mac 文件夹拖进终端，按回车。运行 bash build.command。
需要 Apple Command Line Tools。若提示安装，完成后重新运行命令。输出 dist/Mica-macOS.zip，支持 Apple Silicon 及 Intel。
本地临时签名，正式分发需用自己的 Developer ID 签名及 Apple 公证。此版本未在 Mac 实机验证。