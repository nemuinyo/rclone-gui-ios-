//
//  ForkConfigTests.swift
//  Rclone GUITests
//
//  Guards the fork-only free/unlocked switch and public fork URLs.
//

import Foundation
import Testing
@testable import Rclone_GUI

@Suite("ForkConfig free mode")
struct ForkConfigTests {
    @Test("Fork build is free and unlocked")
    func freeUnlocked() {
        #expect(ForkConfig.freeUnlocked)
    }

    @Test("Fork links point to the fork repository")
    func forkURLs() {
        #expect(ForkConfig.appName == "Tsubame Cloud")
        #expect(ForkConfig.repositoryURL.absoluteString == "https://github.com/nemuinyo/rclone-gui-ios-")
        #expect(ForkConfig.issuesURL.absoluteString == "https://github.com/nemuinyo/rclone-gui-ios-/issues")
        #expect(ForkConfig.licenseURL.path.hasSuffix("/blob/main/LICENSE"))
        #expect(ForkConfig.upstreamRepositoryURL.absoluteString == "https://github.com/VitalysRDT/rclone-gui-ios")
    }
}
