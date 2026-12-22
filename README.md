# Tsubame Cloud

[rclone](https://rclone.org) のネイティブ iOS / macOS クライアント [rclone-gui-ios](https://github.com/VitalysRDT/rclone-gui-ios) の**非公式・無料・全機能解放フォーク**です。S3 / R2 / Google Drive / Dropbox / OneDrive / WebDAV / SFTP など 70 以上のクラウドストレージを、端末内で暗号化した設定のまま扱えます。

> **Tsubame Cloud は上流プロジェクトおよび rclone プロジェクトとは提携しておらず、承認も受けていません。**
> 「Rclone GUI」の名称・アイコン・App Store 掲載・バンドル ID は上流の独占物であり、本フォークでは使用していません。「rclone」は Nick Craig-Wood の商標です。詳細は [TRADEMARKS.md](TRADEMARKS.md) と [NOTICE.md](NOTICE.md) を参照してください。

## このフォークの特徴

- **無料・全機能解放**: サブスクリプション、ペイウォール、アプリ内課金はありません。
- **日本語ローカライズ**: `fork/ja_overrides.json` の 366 件で不足翻訳を補完し、`fork/extra_strings.json` にフォーク専用文字列 3 件を追加しています。
- **独立したブランド**: アプリ名「Tsubame Cloud」、独自アイコン、独自 Bundle ID / App Group / Keychain / StoreKit ID を使用します。
- **プライバシー重視**: バックエンドなし、分析 SDK なし、トラッキングなし、アカウント不要。
- **ファイル App 連携 / PhotoSync / ストリーミング**: 上流の機能をそのまま利用できます。
- **上流追従の仕組み**: フォーク独自の変更を `fork/` と `scripts/fork/` に集約しており、上流マージ後にスクリプトで再適用と検証ができます（ただし、削除した上流サイト系ファイルや Swift・`Localizable.xcstrings`・`project.pbxproj` の更新時はコンフリクト解決が必要です）。

## 上流からの主な差分

| 項目 | 内容 |
|---|---|
| 名称・識別子 | `fork/brand.json` と `scripts/fork/apply-brand.py` で置換 |
| 日本語訳・専用文言 | `fork/ja_overrides.json`（366 件）+ `fork/extra_strings.json`（3 件）と `scripts/fork/apply-locales.py` |
| 課金ゲート無効化 | `Rclone GUI/Core/ForkConfig.swift` / `RcloneFileProvider/ForkConfig.swift` の `freeUnlocked = true` |
| アイコン | `scripts/fork/generate-appicon.py`（ツバメのシルエット） |
| App Store メタデータ | `fork/metadata.json` + `scripts/fork/apply-metadata.py` |
| 公開ドキュメント | `fork/docs/` + `scripts/fork/apply-site.py` |

## フォーク元のアップデート追従

上流（`VitalysRDT/rclone-gui-ios`）に更新が来た場合は、次のいずれかで取り込みます。

- **AI エージェントに任せる**: [UPDATE_PROMPT.md](UPDATE_PROMPT.md) のプロンプトをそのまま送信してください。
- **スクリプトで実行する**: `scripts/fork/sync-upstream.sh` を実行すると、`fetch` → `merge` → フォーク変更の再適用 → 検証（ブランド・ロケール・メタデータ・サイト・rclone ピン 3 箇所・JSON 妥当性・LF 改行）まで一括で行います。コンフリクトを手動解決・コミットした後は `scripts/fork/sync-upstream.sh --reapply-only` を実行してください。
- **詳細ルール**: [AGENTS.md](AGENTS.md) を参照してください。

## ビルド

```bash
./scripts/build-rclone.sh        # Frameworks/RcloneKit.xcframework を生成（Go 1.25+、CI は Go 1.26）
open "Rclone GUI.xcodeproj"      # 内部スキーム名は互換性のため "Rclone GUI" のまま
```

- 署名なし IPA は GitHub Actions の `Build Unsigned IPA`（`.github/workflows/build-ipa.yml`）から作成できます。
- 署名付きリリースは `scripts/release-archive.sh` を使用します（Apple Developer Program と独自 App ID の設定が必要です）。
- アプリのデプロイターゲットは iOS 26.4 / 26.5（macOS 26.4）のため、ビルドには最低 iOS SDK 26.5 が必要です。
- Xcode プロジェクトの内部ターゲット名・スキーム名は上流追従のため変更していません。表示名は `Tsubame Cloud` です。

## ライセンス・商標・プライバシー

- コード: [MPL-2.0](LICENSE)（上流コード © Vitalys Rougetet—De Troyane および貢献者、フォーク変更 © 2026 nemuinyo）
- 帰属・フォーク告知: [NOTICE.md](NOTICE.md)
- 上流の商標方針: [TRADEMARKS.md](TRADEMARKS.md)
- プライバシーポリシー: [docs/privacy.html](docs/privacy.html)（<https://github.com/nemuinyo/rclone-gui-ios-/blob/main/docs/privacy.html>）
- ネットワーク透明性: [TRANSPARENCY.md](TRANSPARENCY.md)（<https://github.com/nemuinyo/rclone-gui-ios-/blob/main/TRANSPARENCY.md>）
- 不具合・要望: [GitHub Issues](https://github.com/nemuinyo/rclone-gui-ios-/issues)

## English summary

Tsubame Cloud is an unofficial, free, unlocked fork of [rclone-gui-ios](https://github.com/VitalysRDT/rclone-gui-ios) for iOS and macOS. It uses its own app name, icon, bundle identifiers, and App Store metadata, adds 366 Japanese localization overrides plus 3 fork-only strings, and removes subscription gating. Fork customizations live in `fork/` and `scripts/fork/` and are re-applied and verified with `scripts/fork/sync-upstream.sh` (see [UPDATE_PROMPT.md](UPDATE_PROMPT.md) and [AGENTS.md](AGENTS.md) for upstream syncing). It is not affiliated with or endorsed by the original author or the rclone project. Source code is licensed under MPL-2.0; see [NOTICE.md](NOTICE.md) for details.
