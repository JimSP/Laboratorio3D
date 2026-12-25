import AppKit

// Consulta por padrão. A troca de aplicativo é uma decisão explícita do usuário.
let scheme = "bambustudioopen"
let ws = NSWorkspace.shared
let probe = URL(string: scheme + "://example")!
func atual() -> String {
    ws.urlForApplication(toOpen: probe)?.standardizedFileURL.path ?? ""
}
let args = CommandLine.arguments
if args.count == 1 {
    print(atual())
} else {
    guard args.count == 4, args[1] == "--associar", args[2] == atual(),
          args[3].hasPrefix("/"), let bundle = Bundle(path: args[3]),
          let tipos = bundle.infoDictionary?["CFBundleURLTypes"] as? [[String:Any]],
          tipos.contains(where: {($0["CFBundleURLSchemes"] as? [String])?.contains(scheme) == true})
    else { print("Confira associação anterior e suporte ao esquema."); exit(2) }
    ws.setDefaultApplication(at: bundle.bundleURL, toOpenURLsWithScheme: scheme) { erro in
        if erro != nil || atual() != bundle.bundleURL.standardizedFileURL.path { exit(1) }
        print(atual())
        exit(0)
    }
    RunLoop.main.run()
}
