// swift-tools-version: 5.9
import PackageDescription
let package = Package(name: "DeltaXTranslator", platforms: [.macOS(.v14), .iOS(.v17)], products: [.executable(name: "DeltaXTranslator", targets: ["DeltaXTranslator"])], targets: [.executableTarget(name: "DeltaXTranslator")])
