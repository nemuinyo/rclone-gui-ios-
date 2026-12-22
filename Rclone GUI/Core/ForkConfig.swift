//
//  ForkConfig.swift
//  Tsubame Cloud — Core
//
//  Fork-only switches, isolated in their own file so upstream syncs stay
//  conflict-free. `freeUnlocked` disables the subscription/paywall gate.
//

import Foundation

public nonisolated enum ForkConfig {
    /// Fork build is free/unlocked: never gate the UI or FileProvider behind
    /// an App Store subscription, and skip StoreKit bootstrap work.
    public static let freeUnlocked = true

    /// Fork-owned display name. Keep in sync with Info.plist / String Catalogs.
    public static let appName = "Tsubame Cloud"

    /// Fork source repository, used instead of upstream support/branding links.
    public static let repositoryURL = URL(string: "https://github.com/nemuinyo/rclone-gui-ios-")!

    /// Public issue tracker used for fork bug reports and feature requests.
    public static let issuesURL = repositoryURL.appendingPathComponent("issues")
}
