//
//  ForkConfig.swift
//  Tsubame Cloud — FileProvider Extension
//
//  Mirror of the main app's fork switches. Kept local to the extension target
//  because the two targets do not share Swift sources.
//

import Foundation

public nonisolated enum ForkConfig {
    /// Fork build is free/unlocked: the FileProvider extension must not gate
    /// file access behind an App Store subscription snapshot.
    public static let freeUnlocked = true
}
