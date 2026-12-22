# Contributing to Tsubame Cloud

Merci de votre intérêt ! / Thanks for your interest!

Tsubame Cloud est un fork non officiel de
[`VitalysRDT/rclone-gui-ios`](https://github.com/VitalysRDT/rclone-gui-ios).
Merci d’ouvrir les rapports de bugs et propositions via les
[issues GitHub du fork](https://github.com/nemuinyo/rclone-gui-ios-/issues).

## Ground rules

- The code is licensed under **MPL-2.0**. By contributing, you agree that
  your contributions are licensed under the same terms.
- Every commit must be **signed off** (Developer Certificate of Origin):

  ```
  git commit -s -m "fix: ..."
  ```

  The `Signed-off-by:` trailer certifies that you wrote the change or have
  the right to submit it under the project license
  (see <https://developercertificate.org>).

## Building

1. Xcode 26+ (or the pinned Xcode in `.xcode-version`), Go 1.25+ (CI uses Go 1.26).
2. Build the librclone xcframework once:

   ```bash
   ./scripts/build-rclone.sh
   ```

   This produces `Frameworks/RcloneKit.xcframework` (iOS arm64 + macOS arm64).
3. Open `Rclone GUI.xcodeproj` and build the `Rclone GUI` scheme. The internal
   target/scheme names remain upstream-compatible; the user-visible app name
   is **Tsubame Cloud**.

## Tests

- Swift unit tests: `Rclone GUITests` (Swift Testing).
- Go bridge tests: `cd scripts/rclone-bridge && go test ./...`

Please run both before opening a PR, and add tests for any bug fix.

## Localization and fork customizations

- User-facing strings are French-first (`sourceLanguage: fr`) in
  `Rclone GUI/Localizable.xcstrings`.
- Fork Japanese overrides live in `fork/ja_overrides.json` and fork-only
  strings in `fork/extra_strings.json`. Apply/verify with:

  ```bash
  python3 scripts/fork/apply-locales.py
  python3 scripts/fork/apply-locales.py --check
  ```

- Brand/identifier replacements, metadata and docs are re-applied from
  `fork/` by the scripts in `scripts/fork/` (see `AGENTS.md`).

## Scope notes

- StoreKit products, App Store metadata, the app icon and brand assets are
  fork-owned and **not** open to contribution in the same way as upstream
  (see [TRADEMARKS.md](TRADEMARKS.md) and [NOTICE.md](NOTICE.md)).
- Keep the fork free/unlocked: do not reintroduce subscription/paywall gates
  in core flows (`ForkConfig.freeUnlocked` must remain supported).
- Do not add backend services, analytics or tracking: the app’s core promise
  is that configs and keys never leave the device.
