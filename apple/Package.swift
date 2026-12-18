// swift-tools-version: 5.9
import PackageDescription
let package = Package(name: "DeltaXTranslator", platforms: [.macOS(.v14), .iOS(.v17)], products: [.executable(name: "DeltaXTranslator", targets: ["DeltaXTranslator"])], dependencies: [.package(url: "https://github.com/argmaxinc/WhisperKit.git", from: "0.9.0")], targets: [.executableTarget(name: "DeltaXTranslator", dependencies: [.product(name: "WhisperKit", package: "WhisperKit")])])
