# Mica Studio · iPad 0.4.1

1. 在 Mac 上完整解压，保留 app.html 和 iPad 文件夹的相对位置。安装 Xcode，打开 iPad/Mica.xcodeproj。
2. 在 Xcode 设置的 Accounts 中登录 Apple 账号。选中 Mica target，进入 Signing & Capabilities，启用自动签名，选择自己的 Personal Team。如果标识已被占用，改成唯一的 Bundle Identifier，之后保持不变。
3. 接入运行 iPadOS 16 或以上系统的 iPad，信任电脑，在设置的隐私与安全性中按提示启用开发者模式。选中设备，按 ⌘R。若要求信任开发者，在设置的通用、VPN 与设备管理中完成。
4. 免费个人团队的签名通常七天有效。到期后连接 Mac 再运行一次。请先导出 .mica 工程备份，避免删除 App 导致个人画廊丢失。

首屏可以离线使用。茶绘需要网络。双击画布切换橡皮，支持笔身双击的 Apple Pencil 跟随系统的双击偏好。石墨铅笔竖写细线，倾斜铺色。

仅检查编译时，在 iPad 文件夹打开终端，运行以下命令。模拟器构建不能直接装到真机。

    xcodebuild -project Mica.xcodeproj -scheme Mica -configuration Debug -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' CODE_SIGNING_ALLOWED=NO build

支持悬停的 iPad 和 Apple Pencil 可在接触前预览笔尖。设置中可切换悬停笔尖预览，倾角需要系统提供相应数据。
