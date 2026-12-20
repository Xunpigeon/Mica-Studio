import UIKit
import WebKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    func application(_ application: UIApplication, configurationForConnecting session: UISceneSession, options: UIScene.ConnectionOptions) -> UISceneConfiguration {
        let config = UISceneConfiguration(name: "Mica", sessionRole: session.role)
        config.delegateClass = StudioScene.self
        return config
    }
}

final class StudioScene: UIResponder, UIWindowSceneDelegate {
    var window: UIWindow?
    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options: UIScene.ConnectionOptions) {
        guard let ws = scene as? UIWindowScene else { return }
        let w = UIWindow(windowScene: ws)
        window = w
        w.rootViewController = Studio()
        w.makeKeyAndVisible()
    }
    func sceneWillResignActive(_ scene: UIScene) {
        (window?.rootViewController as? Studio)?.checkpoint()
    }
}

final class Studio: UIViewController, WKNavigationDelegate, UIPencilInteractionDelegate, UIDocumentPickerDelegate {
    private var page: WKWebView!
    private let disk = ExportBridge()
    private let editor = Bundle.main.url(forResource: "app", withExtension: "html")!
    override var prefersStatusBarHidden: Bool { true }
    override var prefersHomeIndicatorAutoHidden: Bool { true }
    override func viewDidLoad() {
        super.viewDidLoad()
        overrideUserInterfaceStyle = .dark
        view.backgroundColor = UIColor(white: 0.09, alpha: 1)
        let cfg = WKWebViewConfiguration()
        cfg.websiteDataStore = .default()
        cfg.allowsInlineMediaPlayback = true
        let bridge = Bundle.main.url(forResource: "Bridge", withExtension: "js")!
        let script = try! String(contentsOf: bridge, encoding: .utf8)
        let controller = cfg.userContentController
        disk.host = self
        controller.addScriptMessageHandler(disk, contentWorld: .page, name: "mica")
        controller.addUserScript(WKUserScript(source: script, injectionTime: .atDocumentEnd, forMainFrameOnly: true))
        page = WKWebView(frame: .zero, configuration: cfg)
        page.navigationDelegate = self
        page.isOpaque = false
        page.backgroundColor = view.backgroundColor
        page.allowsBackForwardNavigationGestures = false
        page.scrollView.contentInsetAdjustmentBehavior = .never
        page.scrollView.bounces = false
        page.scrollView.pinchGestureRecognizer?.isEnabled = false
        page.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(page)
        let safe = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([
            page.leadingAnchor.constraint(equalTo: safe.leadingAnchor),
            page.trailingAnchor.constraint(equalTo: safe.trailingAnchor),
            page.topAnchor.constraint(equalTo: safe.topAnchor),
            page.bottomAnchor.constraint(equalTo: safe.bottomAnchor)
        ])
        let hover = UIHoverGestureRecognizer(target: self, action: #selector(pencilHover(_:)))
        hover.allowedTouchTypes = [NSNumber(value: UITouch.TouchType.pencil.rawValue)]
        hover.cancelsTouchesInView = false
        page.addGestureRecognizer(hover)
        let pencil = UIPencilInteraction()
        pencil.delegate = self
        view.addInteraction(pencil)
        page.loadFileURL(editor, allowingReadAccessTo: editor)
    }
    @objc private func pencilHover(_ sender: UIHoverGestureRecognizer) {
        let active = sender.state == .began || sender.state == .changed
        let pt = active ? sender.location(in: page) : CGPoint(x: -1, y: -1)
        var altitude: CGFloat = 0, azimuth: CGFloat = 0
        if #available(iOS 16.4, *), active {
            altitude = sender.altitudeAngle
            azimuth = sender.azimuthAngle(in: page)
        }
        page.evaluateJavaScript("window.micaPencilHover?.(\(pt.x),\(pt.y),\(altitude),\(azimuth))")
    }
    func pencilInteractionDidTap(_ interaction: UIPencilInteraction) {
        switch UIPencilInteraction.preferredTapAction {
        case .switchEraser: page.evaluateJavaScript("window.micaTool('eraser')")
        case .switchPrevious: page.evaluateJavaScript("window.micaTool('previous')")
        case .showColorPalette: page.evaluateJavaScript("window.micaTool('palette')")
        default: break
        }
    }
    func checkpoint() {
        page?.evaluateJavaScript("if(typeof ready !== 'undefined' && ready && !stroke && !drag) void save(false)")
    }
    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        decisionHandler(action.request.url?.standardizedFileURL == editor.standardizedFileURL ? .allow : .cancel)
    }
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        disk.reset()
        webView.loadFileURL(editor, allowingReadAccessTo: editor)
    }
    func documentPickerWasCancelled(_ controller: UIDocumentPickerViewController) { disk.reset() }
    func documentPicker(_ controller: UIDocumentPickerViewController, didPickDocumentsAt urls: [URL]) {
        disk.reset()
        page.evaluateJavaScript("toast('已导出')")
    }
}

// Copy one chunk per acknowledged message, keeping the native transfer buffer bounded.
final class ExportBridge: NSObject, WKScriptMessageHandlerWithReply {
    weak var host: Studio?
    private var folder: URL?
    private var target: URL?
    private var handle: FileHandle?
    func reset() {
        try? handle?.close()
        handle = nil
        if let folder = folder { try? FileManager.default.removeItem(at: folder) }
        folder = nil
        target = nil
    }
    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage, replyHandler: @escaping (Any?, String?) -> Void) {
        guard message.frameInfo.isMainFrame, let host = host,
              let item = message.body as? [String:String], let cmd = item["op"] else {
            replyHandler(nil, "无效请求"); return
        }
        do {
            switch cmd {
            case "begin":
                guard folder == nil, host.presentedViewController == nil else {
                    replyHandler(nil,"请先完成上次导出"); return
                }
                let name = item["name"] ?? ""
                guard !name.isEmpty, ![".",".."].contains(name), !name.contains("/"), !name.contains("\\") else {
                    replyHandler(nil,"文件名无效"); return
                }
                let fm = FileManager.default
                let dir = fm.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
                try fm.createDirectory(at: dir, withIntermediateDirectories: true)
                folder = dir
                let url = dir.appendingPathComponent(name)
                try Data().write(to: url)
                target = url
                handle = try FileHandle(forWritingTo: url)
            case "append":
                guard let file = handle, let text = item["data"], text.count <= 524288,
                      let chunk = Data(base64Encoded: text) else { throw CocoaError(.fileWriteUnknown) }
                try file.write(contentsOf: chunk)
            case "finish":
                guard let url = target, let file = handle, host.presentedViewController == nil else {
                    throw CocoaError(.fileWriteUnknown)
                }
                try file.close()
                handle = nil
                let picker = UIDocumentPickerViewController(forExporting: [url], asCopy: true)
                picker.delegate = host
                host.present(picker, animated: true)
            case "cancel": reset()
            default: replyHandler(nil,"未知操作"); return
            }
            replyHandler(true,nil)
        } catch {
            reset()
            replyHandler(nil,error.localizedDescription)
        }
    }
}