# フォーク元アップデート追従用 AI プロンプト

フォーク元（`VitalysRDT/rclone-gui-ios`）にアップデートが来たら、**下の枠内をそのままコピーして AI エージェントに送信**してください（このファイル自体を添付して「この手順に従って同期してください」と送っても使えます）。

---

```markdown
このリポジトリ（`nemuinyo/rclone-gui-ios-` / アプリ名 **Tsubame Cloud**）を、フォーク元 `upstream`（`VitalysRDT/rclone-gui-ios`）の最新 `main` に追いつかせてください。
作業は必ず `AGENTS.md` のルールに従い、安全に進めてください。

## 必須ルール（最優先）
- `origin` = `nemuinyo/rclone-gui-ios-`（フォーク）、`upstream` = `VitalysRDT/rclone-gui-ios`（本家）。
- 次のコマンドは禁止（明示的な指示がない限り使わない）：
  - `git reset --hard` / `git clean -fdx`
  - `git push --force` / `git push --force-with-lease`
  - 未コミット変更の勝手な `git stash`・破棄
  - コンフリクトの `--ours` / `--theirs` 一括解決
- **自動 push はしない**。作業完了・検証後に報告して、push してよいか確認する。
- 秘密鍵（`fastlane/*.p8` 等）はコミット・出力しない。
- 改行コードは **LF**、文字コードは **UTF-8（BOM なし）** を維持する。

## 実行手順
1. **事前確認**
   - `git status --short`、`git branch --show-current`、`git remote -v` を確認する。
   - `main` ブランチ以外、または未コミット変更がある場合はそこで停止して確認を求める。
   - `upstream` remote が無ければ `https://github.com/VitalysRDT/rclone-gui-ios.git` を追加する。

2. **同期スクリプトを実行（デフォルトは merge）**
   - `scripts/fork/sync-upstream.sh` を実行する（`fetch upstream --prune` → 最新判定 → `git merge --no-edit upstream/main` → フォーク変更の再適用 → 検証）。
   - `main` がすでに `upstream/main` を含んでいれば「既に最新です」と報告して終了する。
   - コンフリクトで停止した場合は **自動で abort せず**、ファイルごとに以下の方針で解決する。

3. **コンフリクト解決ルール（衝突時のみ）**
   - **上流のマーケティング/削除済みファイル（modify/delete）**
     - `docs/` 配下の `fork/docs/` にないファイル（`app.js`, `app.src.jsx`, `forum.*`, `lib/*`, `CNAME` 等）、`web/`、`scripts/build-site.mjs`、`linkedin-*.md` は `git rm` で削除を維持する。
   - **CI（`.github/workflows/ios.yml` / `build-ipa.yml`）**
     - フォーク側のランナー設定（`macos-26` / `xcode-27`）、未署名 IPA ビルド、rclone タグ指定を維持しつつ、本家の改善を取り込む。
   - **rclone バージョンピン（3 箇所を必ず一致させる）**
     1. `scripts/build-rclone.sh` の `RCLONE_TAG="${1:-vX.Y.Z}"`
     2. `.github/workflows/build-ipa.yml` の `rclone_tag` default とフォールバック
     3. `scripts/rclone-bridge/go.mod` の `github.com/rclone/rclone vX.Y.Z`
     - `go.sum` の更新に macOS + Go 環境が必要で実行できない場合は「未更新」と明記する。
     - `scripts/rclone-bridge/bridge.go` で rclone 内部 API の非互換変更が来ていないか確認する。
   - **課金無効化（無料・全機能解放）**
     - `Rclone GUI/Core/ForkConfig.swift` と `RcloneFileProvider/ForkConfig.swift` の `freeUnlocked = true`、および `SubscriptionService.swift` / `SubscriptionGate.swift` / `PaywallView.swift` / `SettingsView.swift` / `AppGroupBridge.swift` のゲート無効化が上流変更後も有効か確認する。
   - **サポート画面・ブランド**
     - `ContactSupportView.swift` は上流の個人メールではなく `ForkConfig.issuesURL` を使う状態を維持する。
     - `fork/brand.json` の独自名・独自 Bundle ID・独自 URL を維持する。
   - **日本語化（`Localizable.xcstrings`）**
     - 上流の新規/更新キーは取り込み、フォークの訳は `fork/ja_overrides.json` / `fork/extra_strings.json` で管理する。
     - 上流がキーを変更して `WARN: override key not present` が出たら、新しいキーに追従して `apply-locales.py --check` を通す。
   - 全ファイルの解決後、`git add` して `git commit --no-edit` し、`scripts/fork/sync-upstream.sh --reapply-only` を実行する。
   - 判断できない衝突があれば `git merge --abort` して理由と該当ファイルを報告する。

4. **最終検証**
   - `scripts/fork/sync-upstream.sh --reapply-only` の全チェック（ブランド・ロケール・メタデータ・サイト・rclone 3 箇所ピン・JSON 妥当性・CRLF）が通ることを確認する。
   - `scripts/fork/apply-locales.py --check` が未翻訳キー 0 件で通ること、アイコン生成が Pillow 未導入でスキップされた場合はその旨を明記する。
   - macOS / Xcode がある環境なら可能な範囲でビルド・テストし、Windows 等で不可なら明記する。

5. **完了報告（日本語）**
   以下の 5 点を簡潔に報告してください：
   1. 取り込んだ `upstream/main` のコミット要約
   2. コンフリクトしたファイルと解決内容（なければ「なし」）
   3. 独自変更（無料化・日本語化・ブランド・CI）が保持されていることの確認結果
   4. 未対応事項（`go.sum` 更新待ち、アイコン未再生成、ビルド未確認など）
   5. 「この内容で `origin/main` へ push してよいか」の確認
```

---

## 補足（使い分け）

- **手動で先に確認だけしたいとき**：`git fetch upstream --prune && git log --oneline main..upstream/main`
- **コンフリクト解消後に再適用と検証だけやり直したいとき**：`scripts/fork/sync-upstream.sh --reapply-only`
- **詳細ルール**：[AGENTS.md](AGENTS.md)
