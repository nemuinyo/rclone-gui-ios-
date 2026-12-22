//
//  ContactSupportView.swift
//  Tsubame Cloud — Views/Settings
//
//  Fork support page: upstream's personal e-mail is replaced by the fork's
//  public GitHub issue tracker (ForkConfig.issuesURL).
//

import SwiftUI

struct ContactSupportView: View {
    @Environment(\.openURL) private var openURL

    private var issuesDisplayURL: String {
        ForkConfig.issuesURL.absoluteString
            .replacingOccurrences(of: "https://", with: "")
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 22) {
                header

                VStack(alignment: .leading, spacing: 8) {
                    Button {
                        openURL(ForkConfig.issuesURL)
                    } label: {
                        HStack(spacing: 12) {
                            RoundedRectangle(cornerRadius: 6, style: .continuous)
                                .fill(.blue)
                                .frame(width: 28, height: 28)
                                .overlay {
                                    Image(systemName: "chevron.left.forwardslash.chevron.right")
                                        .font(.system(size: 12, weight: .semibold))
                                        .foregroundStyle(.white)
                                }
                            VStack(alignment: .leading, spacing: 2) {
                                Text("Ouvrir une issue GitHub")
                                    .font(.system(size: 16))
                                    .foregroundStyle(.primary)
                                Text(verbatim: issuesDisplayURL)
                                    .font(.system(size: 13))
                                    .foregroundStyle(.secondary)
                            }
                            Spacer(minLength: 0)
                            Image(systemName: "arrow.up.right")
                                .font(.system(size: 13, weight: .semibold))
                                .foregroundStyle(.tertiary)
                        }
                        .padding(12)
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .background(Color.rgGroupedRowBackground, in: RoundedRectangle(cornerRadius: 12, style: .continuous))

                    Text("Les rapports de bugs et demandes passent par les issues GitHub du dépôt (fork non officiel).")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
            }
            .padding(20)
            .frame(maxWidth: 600, alignment: .leading)
            .frame(maxWidth: .infinity)
        }
        .background(Color.rgGroupedBackground)
        .navigationTitle("Contact")
        #if os(iOS)
        .rgInlineNavTitle()
        #endif
    }

    private var header: some View {
        HStack(spacing: 14) {
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .fill(RG.accent.opacity(0.16))
                .frame(width: 64, height: 64)
                .overlay {
                    Image(systemName: "bubble.left.and.text.bubble.right.fill")
                        .font(.system(size: 26))
                        .foregroundStyle(RG.accent)
                }
            VStack(alignment: .leading, spacing: 4) {
                Text("Contacter le développeur")
                    .font(.system(size: 20, weight: .bold))
                Text("Bug, idée de fonctionnalité ou question — chaque message est lu.")
                    .font(.system(size: 13))
                    .foregroundStyle(.secondary)
            }
            Spacer(minLength: 0)
        }
    }
}

#Preview {
    NavigationStack { ContactSupportView() }
}
