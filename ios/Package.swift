// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "TypingCore",
    products: [.library(name: "TypingCore", targets: ["TypingCore"])],
    targets: [
        .target(name: "TypingCore", path: "Core"),
        .testTarget(name: "TypingCoreTests", dependencies: ["TypingCore"], path: "Tests")
    ]
)
