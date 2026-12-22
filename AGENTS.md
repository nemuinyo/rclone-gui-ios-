# AGENTS.md — 上流(rclone-gui-ios)追従の手順書

このリポジトリは本家 `VitalysRDT/rclone-gui-ios` のフォーク
（`nemuinyo/rclone-gui-ios-`）です。
AI エージェントは、ユーザーから「本家に追いついて」「upstream と同期して」
「rclone を更新して」などと言われたら、この手順に従って **自分で判断して作業** してください。

## 前提・守ること（最優先）

- `origin` = `nemuinyo/rclone-gui-ios-`（フォーク、push 先）
- `upstream` = `VitalysRDT/rclone-gui-ios`（本家）
- フォーク独自の変更（CI 修正、日本語化、課金無効化など）は **絶対に勝手に消さない**。
- **禁止コマンド（ユーザーが明示的に指示した場合のみ実行）**
  - `git reset --hard` / `git clean -fdx`
  - `git push --force` / `git push --force-with-lease`
  - 未コミットの変更を勝手に `git stash` したり破棄したりする
  - コンフリクトを `--ours` / `--theirs` で一括解決する
- **`git fetch` は何も変更しない**（作業ツリーもローカルブランチも safe）。
- push は自動でしない。作業完了後、ユーザーに「push してよければ」確認する。
- 秘密鍵（`fastlane/*.p8` 等）を絶対にコミット・出力しない。
- ライセンス: コードは MPL-2.0。名称・アイコン・App Store 掲載・バンドル ID は
  `TRADEMARKS.md` により対象外。

## 手順

### 0. 事前チェック

```bash
git status --short
git branch --show-current
git remote -v
```

- 現在のブランチが `main` でなければ、ユーザーに確認してから `main` に切り替える。
- 未コミットの変更がある場合は、そのまま同期しない。ユーザーに commit / stash の
  どちらにするか聞く（勝手に stash しない）。
- `upstream` remote が未設定なら追加する:
  `git remote add upstream https://github.com/VitalysRDT/rclone-gui-ios.git`

### 1. 本家の最新を取得して差分を確認

```bash
git fetch upstream --prune
git log --oneline main..upstream/main          # 本家にだけある新コミット
git log --oneline upstream/main..main          # 自分にだけある独自コミット
git log --oneline upstream/main..HEAD          # HEAD 基準でも確認
git diff --stat main...upstream/main           # 本家側の変更概要
git diff --stat upstream/main...HEAD           # 自分の独自変更概要
```

- `main..upstream/main` が空なら「既に最新です」と報告して終了。
- 独自変更の現物は毎回この diff で確認する（下の「独自変更の一覧」は目安であり、
  変わっている可能性があるため鵜呑みにしない）。

### 2. 取り込み方法の判断

- **デフォルトは merge**（履歴を書き換えないので共有フォークでも安全）:
  ```bash
  git merge --no-edit upstream/main
  ```
- **rebase を選ぶのは以下をすべて満たす場合のみ**:
  - 独自コミットがまだ push されていない（または自分だけのフォーク）
  - ユーザーが「履歴を一直線にしたい」と希望している
  - 実行: `git rebase upstream/main`（push が必要なら force 系はユーザー確認後）
- 迷ったら merge を選ぶ。

### 3. コンフリクト解決のルール

`git status` で衝突ファイルを列挙し、ファイルごとに判断する。

- **基本方針**: 本家（upstream）のバグ修正・新機能・翻訳更新は取り込む。
  フォーク独自の意図だけを保持する。
- **独自変更カテゴリ別の扱い**
  - **CI（`.github/workflows/ios.yml` / `build-ipa.yml`）**
    フォーク側のランナー調整・未署名 IPA ビルド・rclone タグ指定を維持しつつ、
    本家の改善も取り込む。両立できない場合は独自側を優先し、内容をユーザーに報告。
  - **rclone エンジンのバージョンピン**（3 箇所を必ず一致させる）
    1. `scripts/build-rclone.sh` の `RCLONE_TAG="${1:-vX.Y.Z}"`
    2. `.github/workflows/build-ipa.yml` の `rclone_tag` default と
       フォールバック `'vX.Y.Z'`
    3. `scripts/rclone-bridge/go.mod` の `github.com/rclone/rclone vX.Y.Z`
    - `.github/workflows/ios.yml` はスクリプトのデフォルトに追従する（指定なし）。
    - `go.sum` の更新は macOS + Go 環境での `go mod tidy` が必要。
      環境がなければ「未更新」と明記してユーザーに委ねる。
    - `scripts/rclone-bridge/bridge.go` は rclone の内部 API
      (`fs`, `fs/config`, `fs/operations`, `librclone`) を直接 import している。
      メジャー更新時はコンパイル互換を確認し、差分が必要なら修正内容を提示。
  - **日本語化（`Rclone GUI/Localizable.xcstrings` など）**
    約 9 万行の巨大 JSON。編集・マージ後は必ず JSON として妥当か検証する。
    独自の日本語訳は保持し、本家の新規/更新キーは取り込む。
    判断に迷うキーはユーザーに確認。
  - **課金要素の無効化（Subscription / Paywall）**
    フォーク側の無効化差分（ゲート bypass 等）を維持する。
    本家が `SubscriptionGate.swift` / `PaywallView.swift` /
    `SubscriptionService.swift` / `SubscriptionStatus.swift` / `TrialStore.swift` /
    `RcloneFileProvider` の `ensureSubscriptionActive()` 周辺を変更した場合は、
    無効化ポイントがまだ有効か確認し、必要なら修正案を提示する。
- コンフリクトは解決後に `git add <file>`。全ファイル解決後:
  - merge なら `git commit --no-edit`
  - rebase なら `git rebase --continue`
- どうしても判断できない場合は `git merge --abort`（または `git rebase --abort`）で
  元に戻し、衝突ファイルと理由をユーザーに報告する。

### 4. 検証と報告

```bash
git status --short
git log --oneline -5
git log --oneline upstream/main..HEAD          # 独自コミットが残っていること
git diff --stat upstream/main...HEAD           # 独自差分の確認
```

- macOS/Xcode がある環境なら可能な範囲でビルド・テストを実行する
  （Swift の変更がなければ JSON 検証や YAML 検証だけでもよい）。
- Windows 等でビルド不可なら、その旨を明記する。
- 最後に日本語で以下を報告する:
  - 取り込んだ本家コミットの要約
  - コンフリクトしたファイルと解決内容
  - 独自変更が保持されていること
  - 次のアクション（push してよいか、go.sum 更新待ちなど）

## 独自変更の一覧（2026-12 時点の目安）

- `.github/workflows/build-ipa.yml`（新規：未署名 IPA ビルド）
- `.github/workflows/ios.yml`（修正：ランナー・ビルド調整）
- 今後追加予定：日本語化、課金要素の無効化

## よく使うコマンド早見表

```bash
git fetch upstream --prune              # 本家の情報取得だけ（安全）
git log --oneline main..upstream/main   # 本家に追加されたコミット
git merge --no-edit upstream/main       # 本家を取り込む（推奨）
git rebase upstream/main                # 履歴を一直線に載せ替える（要確認）
git merge --abort                       # コンフリクト時に元へ戻す
```
