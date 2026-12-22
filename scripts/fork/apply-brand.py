#!/usr/bin/env python3
"""Idempotently re-apply the fork's name/identifier/brand replacements.

Fork customizations live in `fork/brand.json` and are re-applied after every
upstream merge so new upstream code does not reintroduce upstream identifiers
or branding. The script only rewrites the exact known tokens; upstream code
logic is never touched.

Usage:
  python3 scripts/fork/apply-brand.py           # apply
  python3 scripts/fork/apply-brand.py --check   # report files that would change
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRAND = json.loads((ROOT / "fork" / "brand.json").read_text(encoding="utf-8"))

DISPLAY = BRAND["displayName"]
DISPLAY_COMPACT = BRAND["displayNameCompact"]
UP_DISPLAY = BRAND["upstreamDisplayName"]
UP_DISPLAY_COMPACT = BRAND["upstreamDisplayNameCompact"]
BUNDLE_PREFIX = BRAND["bundleIDPrefix"]
UP_BUNDLE_PREFIX = BRAND["upstreamBundleIDPrefix"]
STOREKIT_PREFIX = BRAND["storeKitPrefix"]
UP_STOREKIT_PREFIX = BRAND["upstreamStoreKitPrefix"]
REPO = BRAND["repositoryURL"]
UP_REPO = BRAND["upstreamRepositoryURL"]
UP_SITE = BRAND["upstreamWebsiteURL"]
UP_HOST = BRAND["upstreamWebsiteHost"]
UP_PRIVACY = BRAND["upstreamPrivacyURL"]
UP_EMAIL = BRAND["upstreamSupportEmail"]
UP_PLACEHOLDER = BRAND["upstreamPlaceholder"]
FORK_PLACEHOLDER = BRAND["forkPlaceholder"]
TEAM = BRAND["developmentTeam"]

ID_REPLACEMENTS = [
    (UP_BUNDLE_PREFIX, BUNDLE_PREFIX),
    (UP_STOREKIT_PREFIX, STOREKIT_PREFIX),
]

# Files where plain textual identifier/brand replacement is safe.
PLAIN_ID_FILES = [
    "Rclone GUI.xcodeproj/project.pbxproj",
    "Rclone GUI.xcodeproj/xcshareddata/xcschemes/Rclone GUI.xcscheme",
    "Rclone GUI/Info.plist",
    "Rclone GUI/Rclone GUI.entitlements",
    "Rclone GUI/Rclone GUI-macOS.entitlements",
    "RcloneFileProvider/Info.plist",
    "RcloneFileProvider/RcloneFileProvider.entitlements",
    "RcloneFileProvider/RcloneFileProvider-macOS.entitlements",
    "RcloneFileProviderUI/Info.plist",
    "RclonePhotoSyncActivity/Info.plist",
    "Rclone GUI/StoreKit/Configuration.storekit",
    "fastlane/Appfile",
    "scripts/screenshots/capture.sh",
    "scripts/ExportOptions-AppStore.plist",
    "scripts/ExportOptions-AdHoc.plist",
]

PLAIN_BRAND_FILES = [
    "Rclone GUI/Info.plist",
    "RcloneFileProvider/Info.plist",
    "RcloneFileProviderUI/Info.plist",
    "RclonePhotoSyncActivity/Info.plist",
    "Rclone GUI/StoreKit/Configuration.storekit",
    "Rclone GUI/InfoPlist.xcstrings",
    "Rclone GUI/Localizable.xcstrings",
    "Rclone GUI/AppShortcuts.xcstrings",
    "RcloneFileProvider/InfoPlist.xcstrings",
]

# Orphan upstream-only catalog keys that are no longer referenced by code but
# still advertise upstream domains; they are dropped from the fork catalog.
ORPHAN_LOCALE_KEYS = [
    "rclone.rougetet.com",
    "https://share.rclone.rougetet.com/#…",
]

XCSTRINGS_FILES = {
    "Rclone GUI/InfoPlist.xcstrings",
    "Rclone GUI/Localizable.xcstrings",
    "Rclone GUI/AppShortcuts.xcstrings",
}

# Swift string-literal URL/e-mail replacements (boilerplate upstream links).
SWIFT_STRING_REPLACEMENTS = [
    (f"{UP_SITE}/transparency.html", BRAND["transparencyURL"]),
    (f"{UP_SITE}/#roadmap", BRAND["issuesURL"]),
    (UP_SITE, REPO),
    (UP_HOST, REPO.removeprefix("https://").removeprefix("http://")),
    (UP_PRIVACY, BRAND["privacyURL"]),
    (UP_REPO, REPO),
    (UP_EMAIL, ""),
    (UP_PLACEHOLDER, FORK_PLACEHOLDER),
    (UP_BUNDLE_PREFIX, BUNDLE_PREFIX),
    (UP_STOREKIT_PREFIX, STOREKIT_PREFIX),
    (UP_DISPLAY, DISPLAY),
    (UP_DISPLAY_COMPACT, DISPLAY_COMPACT),
]

SOURCE_GLOBS = [
    "Rclone GUI/**/*.swift",
    "RcloneFileProvider/**/*.swift",
    "RcloneFileProviderUI/**/*.swift",
    "RclonePhotoSyncActivity/**/*.swift",
]

# Do not rewrite these files' intentional upstream references/identifiers.
SWIFT_SKIP = {
    "Rclone GUI/Core/GlassEngine.swift",  # denylist host is tested explicitly
    "Rclone GUI/Core/ForkConfig.swift",   # retains upstream attribution URL
}


def find_matching_brace(text: str, open_idx: int) -> int:
    assert text[open_idx] == "{"
    depth = 0
    i = open_idx
    in_string = False
    escaped = False
    while i < len(text):
        c = text[i]
        if in_string:
            if escaped:
                escaped = False
            elif c == "\\":
                escaped = True
            elif c == '"':
                in_string = False
        else:
            if c == '"':
                in_string = True
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    raise ValueError("unbalanced braces")


def remove_top_level_string_key(text: str, key: str) -> str:
    needle = "    " + json.dumps(key, ensure_ascii=False) + " : {"
    idx = text.find(needle)
    if idx == -1:
        return text
    line_start = text.rfind("\n", 0, idx) + 1
    if text[line_start:idx].strip():
        return text
    open_idx = idx + len(needle) - 1
    close_idx = find_matching_brace(text, open_idx)
    end = close_idx + 1
    after = end
    while after < len(text) and text[after] in " \t":
        after += 1
    if after < len(text) and text[after] == ",":
        end = after + 1
        while end < len(text) and text[end] in " \t":
            end += 1
        if end < len(text) and text[end] == "\n":
            end += 1
        return text[:line_start] + text[end:]
    # No trailing comma: remove the previous separator comma instead.
    before = text[:line_start].rstrip()
    if before.endswith(","):
        cut = len(before) - 1
        return text[:cut] + text[line_start + (close_idx + 1 - line_start):]
    return text[:line_start] + text[end:]


def replace_plain(rel: str, text: str) -> str:
    for old, new in ID_REPLACEMENTS:
        text = text.replace(old, new)
    if UP_EMAIL and UP_EMAIL in text:
        text = text.replace(UP_EMAIL, "")
    if rel in PLAIN_BRAND_FILES:
        text = text.replace(UP_DISPLAY, DISPLAY)
        if rel in XCSTRINGS_FILES:
            text = text.replace(UP_DISPLAY_COMPACT, DISPLAY_COMPACT)
            text = text.replace(UP_PLACEHOLDER, FORK_PLACEHOLDER)
    if rel == "Rclone GUI/Localizable.xcstrings":
        for orphan in ORPHAN_LOCALE_KEYS:
            text = remove_top_level_string_key(text, orphan)
    if rel == "Rclone GUI.xcodeproj/project.pbxproj":
        # Keep target/scheme (`Rclone GUI`) and Swift module (`Rclone_GUI`)
        # names stable for Xcode/tests; update display metadata and built product
        # names (`.app` / executable / `TEST_HOST`).
        text = text.replace(
            f"/* {UP_DISPLAY_COMPACT}.app */",
            f"/* {DISPLAY_COMPACT}.app */",
        )
        text = text.replace(
            f"path = {UP_DISPLAY_COMPACT}.app;",
            f"path = {DISPLAY_COMPACT}.app;",
        )
        text = text.replace(
            f"PRODUCT_NAME = {UP_DISPLAY_COMPACT};",
            f"PRODUCT_NAME = {DISPLAY_COMPACT};",
        )
        text = text.replace(
            f"/{UP_DISPLAY_COMPACT}.app/$(BUNDLE_EXECUTABLE_FOLDER_PATH)/{UP_DISPLAY_COMPACT}\"",
            f"/{DISPLAY_COMPACT}.app/$(BUNDLE_EXECUTABLE_FOLDER_PATH)/{DISPLAY_COMPACT}\"",
        )
        text = text.replace(
            'INFOPLIST_KEY_CFBundleDisplayName = "Rclone GUI";',
            f'INFOPLIST_KEY_CFBundleDisplayName = "{DISPLAY}";',
        )
        text = text.replace(
            'INFOPLIST_KEY_CFBundleDisplayName = RcloneFileProvider;',
            f'INFOPLIST_KEY_CFBundleDisplayName = "{DISPLAY}";',
        )
        text = text.replace(
            'INFOPLIST_KEY_CFBundleDisplayName = RcloneFileProviderUI;',
            f'INFOPLIST_KEY_CFBundleDisplayName = "{DISPLAY}";',
        )
        text = text.replace(
            'INFOPLIST_KEY_CFBundleDisplayName = RclonePhotoSyncActivity;',
            f'INFOPLIST_KEY_CFBundleDisplayName = "{DISPLAY}";',
        )
        text = text.replace(
            'INFOPLIST_KEY_CFBundleName = "Rclone GUI";',
            f'INFOPLIST_KEY_CFBundleName = "{DISPLAY}";',
        )
    if rel in (
        "Rclone GUI.xcodeproj/xcshareddata/xcschemes/Rclone GUI.xcscheme",
        "scripts/screenshots/capture.sh",
    ):
        text = text.replace(f"{UP_DISPLAY_COMPACT}.app", f"{DISPLAY_COMPACT}.app")
    if rel == "fastlane/Appfile":
        text = text.replace(
            'apple_id(ENV["APPLE_ID"] || "")',
            'apple_id(ENV.fetch("APPLE_ID"))',
        )
    # Upstream Apple Developer team must not be baked into a fork build.
    text = re.sub(r"DEVELOPMENT_TEAM = [^;]*;", f'DEVELOPMENT_TEAM = "{TEAM}";', text)
    text = re.sub(r'"_developerTeamID" : "[^"]*"', f'"_developerTeamID" : "{TEAM}"', text)
    text = text.replace("<string>B897YNXQ77</string>", f"<string>{TEAM}</string>")
    return text


def replace_swift_strings(text: str) -> str:
    """Replace brand tokens only inside Swift string literals."""
    out: list[str] = []
    i = 0
    n = len(text)

    def emit_literal(lit: str) -> str:
        for old, new in SWIFT_STRING_REPLACEMENTS:
            lit = lit.replace(old, new)
        return lit

    while i < n:
        # Line comment
        if text.startswith("//", i):
            j = text.find("\n", i)
            if j == -1:
                j = n
            out.append(text[i:j])
            i = j
            continue
        # Block comment (supports nesting minimally)
        if text.startswith("/*", i):
            depth = 1
            j = i + 2
            while j < n and depth:
                if text.startswith("/*", j):
                    depth += 1
                    j += 2
                elif text.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            out.append(text[i:j])
            i = j
            continue
        # Multi-line string literal
        if text.startswith('"""', i):
            j = i + 3
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text.startswith('"""', j):
                    j += 3
                    break
                j += 1
            out.append(emit_literal(text[i:j]))
            i = j
            continue
        # Normal string literal
        if text[i] == '"':
            j = i + 1
            while j < n:
                c = text[j]
                if c == "\\":
                    j += 2
                    continue
                if c == '"':
                    j += 1
                    break
                if c == "\n":
                    j += 1
                    break
                j += 1
            out.append(emit_literal(text[i:j]))
            i = j
            continue
        out.append(text[i])
        i += 1
    return "".join(out)


def process_file(rel: str, check_only: bool) -> bool:
    path = ROOT / rel
    if not path.is_file():
        print(f"SKIP (missing): {rel}")
        return False
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    if rel.endswith(".swift"):
        new_text = replace_swift_strings(text)
    else:
        new_text = replace_plain(rel, text)
    if new_text == text:
        return False
    print(f"{'would update' if check_only else 'updated'}: {rel}")
    if not check_only:
        path.write_bytes(new_text.encode("utf-8"))
    return True


def main() -> int:
    check_only = "--check" in sys.argv
    changed = 0
    seen: set[str] = set()
    for rel in PLAIN_ID_FILES + PLAIN_BRAND_FILES:
        if rel in seen:
            continue
        seen.add(rel)
        changed += int(process_file(rel, check_only))
    for pattern in SOURCE_GLOBS:
        for path in sorted(ROOT.glob(pattern)):
            rel = path.relative_to(ROOT).as_posix()
            if rel in seen or rel in SWIFT_SKIP:
                continue
            seen.add(rel)
            changed += int(process_file(rel, check_only))
    print(f"{'Would change' if check_only else 'Changed'} {changed} file(s).")
    return 1 if check_only and changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
