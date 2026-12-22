# NOTICE / Fork attribution

Tsubame Cloud is an unofficial fork of
[rclone-gui-ios](https://github.com/VitalysRDT/rclone-gui-ios)
(upstream repository `VitalysRDT/rclone-gui-ios`).

## Copyright and license

- Original code and documentation: © Vitalys Rougetet—De Troyane and
  contributors, licensed under the Mozilla Public License 2.0 (see `LICENSE`).
- Fork modifications: © 2026 nemuinyo, also licensed under the MPL-2.0.
- The fork keeps the upstream license notices and does not claim authorship of
  the original code.

## Trademarks and non-licensed assets

Per `TRADEMARKS.md`, the upstream app name “Rclone GUI”, its icon/logo,
screenshots, App Store listing texts, and bundle/StoreKit identifiers are not
covered by the code license. This fork does **not** use them:

- App display name: **Tsubame Cloud**
- App icon: generated independently by `scripts/fork/generate-appicon.py`
  (swallow silhouette, not the upstream cloud/ring mark)
- Bundle / App Group / Keychain / StoreKit identifiers: `com.nemuinyo.tsubame-cloud*`
- App Store metadata: fork-owned copy in `fork/metadata.json`
- Public web pages: fork-owned copy in `fork/docs/`

Upstream marketing assets (`docs/` site sources, `web/` deployment files,
`linkedin-*.md` drafts, upstream `fastlane/metadata/` texts) are removed or
replaced by the fork scripts and are not redistributed as fork branding.

## “rclone” name

“rclone” is a trademark of Nick Craig-Wood. Tsubame Cloud is an independent
client built on top of rclone and is **not affiliated with nor endorsed by**
the rclone project.

## Third-party components

The project embeds or links against rclone (MIT), VLCKit / libVLC (LGPL-2.1+)
and other open-source dependencies; their own licenses continue to apply.
