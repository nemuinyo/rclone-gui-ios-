//
//  AboutView.swift
//  Rclone GUI — Views/Settings
//

import SwiftUI

struct AboutView: View {
    @State private var rcloneVersion: String = "—"

    private var appVersion: String {
        let v = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "—"
        let b = Bundle.main.infoDictionary?["CFBundleVersion"] as? String ?? "—"
        return "\(v) (\(b))"
    }

    var body: some View {
        Form {
            Section("Versions") {
                LabeledContent("Tsubame Cloud", value: appVersion)
                LabeledContent("rclone (librclone)", value: rcloneVersion)
            }

            Section("Liens") {
                Link(destination: URL(string: "https://github.com/nemuinyo/rclone-gui-ios-")!) {
                    Label("github.com/nemuinyo/rclone-gui-ios-", systemImage: "globe")
                }
                Link(destination: URL(string: "https://github.com/nemuinyo/rclone-gui-ios-/blob/main/TRANSPARENCY.md")!) {
                    Label("Transparence & vie privée", systemImage: "lock.shield")
                }
                Link(destination: URL(string: "https://github.com/nemuinyo/rclone-gui-ios-")!) {
                    Label("GitHub", systemImage: "chevron.left.forwardslash.chevron.right")
                }
                Link(destination: URL(string: "https://rclone.org")!) {
                    Label("rclone.org", systemImage: "globe")
                }
                Link(destination: URL(string: "https://forum.rclone.org")!) {
                    Label("Forum communauté rclone", systemImage: "person.3")
                }
                Link(destination: URL(string: "https://github.com/rclone/rclone")!) {
                    Label("Code source rclone", systemImage: "chevron.left.forwardslash.chevron.right")
                }
                Link(destination: URL(string: "https://code.videolan.org/videolan/VLCKit")!) {
                    Label("Code source VLCKit (libVLC)", systemImage: "chevron.left.forwardslash.chevron.right")
                }
                Link(destination: ForkConfig.licenseURL) {
                    Label("Licence MPL-2.0", systemImage: "doc.text")
                }
                Link(destination: ForkConfig.upstreamRepositoryURL) {
                    Label("Dépôt amont (VitalysRDT/rclone-gui-ios)", systemImage: "arrow.triangle.branch")
                }
            }

            Section("Crédits") {
                Text("Construit avec rclone et SwiftUI.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                Text("Lecture multi-format propulsée par VLCKit / libVLC (VideoLAN), sous licence LGPL v2.1. Le code source de VLCKit est disponible via le lien ci-dessus.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                Text("Fork non officiel de VitalysRDT/rclone-gui-ios (code d’origine © Vitalys Rougetet—De Troyane et contributeurs ; modifications du fork © 2026 nemuinyo), sous licence MPL-2.0. Non affilié à l’auteur d’origine ni au projet rclone (« rclone » est une marque de Nick Craig-Wood). Le code source et la licence sont disponibles via les liens ci-dessus.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
        }
        .navigationTitle("À propos")
        #if os(iOS)
        .rgInlineNavTitle()
        #endif
        .task {
            do {
                rcloneVersion = try await RcloneCore.shared.version()
            } catch {
                rcloneVersion = "ERR : \(error.localizedDescription)"
            }
        }
    }
}
