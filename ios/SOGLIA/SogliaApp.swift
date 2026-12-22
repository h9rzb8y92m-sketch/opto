import SwiftUI
import WebKit
import AVFoundation

@main
struct SogliaApp: App {
    @StateObject private var look = Look()

    init() {
        // I suoni convivono con altra musica e rispettano il tasto silenzioso.
        try? AVAudioSession.sharedInstance().setCategory(.ambient, options: [.mixWithOthers])
    }

    var body: some Scene {
        WindowGroup {
            WebScreen(look: look)
                .ignoresSafeArea()
                .background(Color.black.ignoresSafeArea())
                .preferredColorScheme(look.scheme)
        }
    }
}

final class Look: ObservableObject {
    @Published var scheme: ColorScheme?
}

struct WebScreen: UIViewRepresentable {
    let look: Look

    func makeCoordinator() -> Bridge { Bridge(look: look) }

    func makeUIView(context: Context) -> WKWebView {
        let config = WKWebViewConfiguration()
        config.mediaTypesRequiringUserActionForPlayback = []
        config.allowsInlineMediaPlayback = true

        for name in Bridge.names {
            config.userContentController.add(context.coordinator, name: name)
        }
        if let script = Bridge.savedScript() {
            config.userContentController.addUserScript(
                WKUserScript(source: script, injectionTime: .atDocumentStart, forMainFrameOnly: true)
            )
        }

        let web = WKWebView(frame: .zero, configuration: config)
        web.isOpaque = false
        web.backgroundColor = .black
        web.scrollView.backgroundColor = .black
        web.scrollView.bounces = false
        web.scrollView.isScrollEnabled = false
        web.scrollView.contentInsetAdjustmentBehavior = .never
        web.allowsLinkPreview = false

        if let page = Bundle.main.url(forResource: "index", withExtension: "html") {
            web.loadFileURL(page, allowingReadAccessTo: page.deletingLastPathComponent())
        }
        return web
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}
}

/// Ponte fra la pagina e il telefono: progressi, vibrazione, appunti, aspetto.
@MainActor
final class Bridge: NSObject, WKScriptMessageHandler {
    static let names = ["save", "haptic", "copy", "theme"]

    private let look: Look
    private let soft = UIImpactFeedbackGenerator(style: .soft)
    private let result = UINotificationFeedbackGenerator()

    init(look: Look) {
        self.look = look
        super.init()
        soft.prepare()
    }

    private static var file: URL {
        let dir = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        return dir.appendingPathComponent("soglia-progressi.json")
    }

    /// I progressi salvati vengono consegnati alla pagina prima che parta.
    static func savedScript() -> String? {
        guard let text = try? String(contentsOf: file, encoding: .utf8),
              let data = try? JSONSerialization.data(withJSONObject: [text]),
              let list = String(data: data, encoding: .utf8) else { return nil }
        return "window.__SAVED=" + list + "[0];"
    }

    func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
        guard let value = message.body as? String else { return }
        switch message.name {
        case "save":
            try? value.write(to: Bridge.file, atomically: true, encoding: .utf8)
        case "haptic":
            if value == "good" {
                result.notificationOccurred(.success)
            } else if value == "bad" {
                result.notificationOccurred(.warning)
            } else {
                soft.impactOccurred(intensity: 0.7)
                soft.prepare()
            }
        case "copy":
            UIPasteboard.general.string = value
        case "theme":
            if value == "dark" {
                look.scheme = .dark
            } else if value == "light" {
                look.scheme = .light
            } else {
                look.scheme = nil
            }
        default:
            break
        }
    }
}
