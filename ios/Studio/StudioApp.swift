import SwiftUI
import WebKit

@main
struct StudioApp: App {
    var body: some Scene {
        WindowGroup {
            StudioWebView()
                .background(Color(red: 0.07, green: 0.08, blue: 0.09).ignoresSafeArea())
        }
    }
}

/// Shows the habit tracker page. The page lives on GitHub Pages, so most updates
/// only need the page changed, not a new app. Progress is kept by the web view's
/// persistent storage, which survives app updates as long as the bundle ID stays the same.
struct StudioWebView: UIViewRepresentable {
    func makeCoordinator() -> Coordinator { Coordinator() }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.websiteDataStore = .default()          // persistent: keeps your progress
        config.allowsInlineMediaPlayback = true
        config.userContentController.add(context.coordinator, name: "saveFile")

        let web = WKWebView(frame: .zero, configuration: config)
        web.navigationDelegate = context.coordinator
        web.isOpaque = false
        web.backgroundColor = .clear
        web.scrollView.contentInsetAdjustmentBehavior = .automatic

        let refresh = UIRefreshControl()
        refresh.addTarget(context.coordinator, action: #selector(Coordinator.reload(_:)), for: .valueChanged)
        web.scrollView.refreshControl = refresh

        context.coordinator.web = web
        context.coordinator.load(cacheFirst: false)
        return web
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}

    final class Coordinator: NSObject, WKNavigationDelegate, WKScriptMessageHandler {
        weak var web: WKWebView?
        private var triedCache = false

        private var pageURL: URL {
            let s = Bundle.main.object(forInfoDictionaryKey: "StudioURL") as? String ?? ""
            return URL(string: s) ?? URL(string: "about:blank")!
        }

        func load(cacheFirst: Bool) {
            let policy: URLRequest.CachePolicy = cacheFirst ? .returnCacheDataDontLoad : .reloadRevalidatingCacheData
            web?.load(URLRequest(url: pageURL, cachePolicy: policy, timeoutInterval: 15))
        }

        @objc func reload(_ sender: UIRefreshControl) {
            triedCache = false
            load(cacheFirst: false)
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.8) { sender.endRefreshing() }
        }

        func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) { triedCache = false }

        func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
            offline()
        }
        func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {}

        private func offline() {
            if !triedCache { triedCache = true; load(cacheFirst: true); return }
            web?.loadHTMLString("""
            <meta name="viewport" content="width=device-width,initial-scale=1">
            <body style="font:17px system-ui;background:#121418;color:#eef0f3;display:grid;place-items:center;height:90vh;text-align:center;padding:24px">
            <div><h2>No internet yet</h2><p>Connect once so the app can load your studio. After that it can open offline.</p>
            <p>Pull down to try again.</p></div></body>
            """, baseURL: nil)
        }

        // Links to other sites open in Safari instead of inside the app.
        func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction,
                     decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            if let url = action.request.url, action.navigationType == .linkActivated,
               url.host != pageURL.host {
                UIApplication.shared.open(url); decisionHandler(.cancel); return
            }
            decisionHandler(.allow)
        }

        // The page's "Save as file" button sends {filename, data} here; we show the iPhone share sheet.
        func userContentController(_ ucc: WKUserContentController, didReceive message: WKScriptMessage) {
            guard let body = message.body as? [String: Any],
                  let text = body["data"] as? String else { return }
            let raw = (body["filename"] as? String) ?? "studio-backup.json"
            let name = raw.replacingOccurrences(of: "/", with: "-")
            let url = FileManager.default.temporaryDirectory.appendingPathComponent(name)
            do { try text.write(to: url, atomically: true, encoding: .utf8) } catch { return }
            let sheet = UIActivityViewController(activityItems: [url], applicationActivities: nil)
            guard let web = web, let top = web.window?.rootViewController else { return }
            sheet.popoverPresentationController?.sourceView = web
            var vc = top; while let p = vc.presentedViewController { vc = p }
            vc.present(sheet, animated: true)
        }
    }
}
