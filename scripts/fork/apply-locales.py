#!/usr/bin/env python3
"""Apply fork-only Japanese localization patches to the Xcode String Catalogs.

Japanese translations live in `fork/ja_overrides.json` (keys match the current
fork-localized catalog keys). This script adds/updates those `ja` entries and
the fork-only InfoPlist Japanese entries without reformatting the rest of the
upstream `.xcstrings` files.

Brand/name replacements are handled separately by `scripts/fork/apply-brand.py`
(run that first). Both scripts preserve LF line endings and are idempotent.

Usage:
  python3 scripts/fork/apply-locales.py          # apply patches
  python3 scripts/fork/apply-locales.py --check  # verify only, no writes
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRAND = json.loads((ROOT / "fork" / "brand.json").read_text(encoding="utf-8"))
DISPLAY = BRAND["displayName"]
UP_DISPLAY = BRAND["upstreamDisplayName"]
LOCALIZABLE = ROOT / "Rclone GUI" / "Localizable.xcstrings"
INFOPLIST_XC = ROOT / "Rclone GUI" / "InfoPlist.xcstrings"
OVERRIDES = ROOT / "fork" / "ja_overrides.json"
EXTRA_STRINGS = ROOT / "fork" / "extra_strings.json"

OLD_INFO_KEY = f"Sauvegarde chiffrée {UP_DISPLAY}"
NEW_INFO_KEY = f"Sauvegarde chiffrée {DISPLAY}"

# Localization order used by Xcode's String Catalog writer.
LANG_ORDER = ["de", "en", "es", "fr", "it", "ja", "ko", "nl", "pl", "pt-BR", "ru", "zh-Hans", "zh-Hant"]

INFO_EXTRA = {
    "NSCameraUsageDescription": {
        "en": "Used to scan a Handoff QR code. No image is captured or stored — the video stream is analyzed locally and discarded immediately.",
        "ja": "HandoffのQRコードをスキャンするためにカメラを使用します。画像は撮影・保存されず、映像はローカルで解析後すぐ破棄されます。",
    },
    NEW_INFO_KEY: {
        "en": f"{DISPLAY} encrypted backup",
        "fr": f"Sauvegarde chiffrée {DISPLAY}",
        "ja": f"{DISPLAY} 暗号化バックアップ",
    },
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


def line_start(text: str, idx: int) -> int:
    return text.rfind("\n", 0, idx) + 1


def find_key_block(text: str, key: str) -> tuple[int, int]:
    """Return (open_brace_idx, close_brace_idx) for a top-level string key."""
    needle = "    " + json.dumps(key, ensure_ascii=False) + " : {"
    pattern = re.compile(r"(?m)^" + re.escape(needle) + r"[ \t]*$")
    m = pattern.search(text)
    if not m:
        raise KeyError(key)
    open_idx = m.end() - 1
    close_idx = find_matching_brace(text, open_idx)
    return open_idx, close_idx


def make_lang_block(lang: str, value: str, indent: str = "        ") -> str:
    val = json.dumps(value, ensure_ascii=False)
    return (
        f"{indent}{json.dumps(lang, ensure_ascii=False)} : {{\n"
        f"{indent}  \"stringUnit\" : {{\n"
        f"{indent}    \"state\" : \"translated\",\n"
        f"{indent}    \"value\" : {val}\n"
        f"{indent}  }}\n"
        f"{indent}}}"
    )


def lang_rank(lang: str) -> tuple[int, str]:
    if lang in LANG_ORDER:
        return (LANG_ORDER.index(lang), lang)
    return (len(LANG_ORDER), lang)


def make_new_key_block(key: str, lang_values: dict[str, str]) -> str:
    ordered = sorted(lang_values.items(), key=lambda kv: lang_rank(kv[0]))
    lines = [
        f"    {json.dumps(key, ensure_ascii=False)} : {{",
        '      "extractionState" : "manual",',
        '      "localizations" : {',
    ]
    for i, (lang, value) in enumerate(ordered):
        comma = "," if i < len(ordered) - 1 else ""
        lines.extend([
            f'        {json.dumps(lang, ensure_ascii=False)} : {{',
            '          "stringUnit" : {',
            '            "state" : "translated",',
            f'            "value" : {json.dumps(value, ensure_ascii=False)}',
            "          }",
            f"        }}{comma}",
        ])
    lines.extend(["      }", "    }"])
    return "\n".join(lines)


def ensure_key_block(text: str, key: str, lang_values: dict[str, str]) -> str:
    try:
        find_key_block(text, key)
        return text
    except KeyError:
        pass
    m = re.search(r'(?m)^  "strings" : \{\n', text)
    if not m:
        raise ValueError('top-level "strings" object not found')
    strings_open = m.end() - 2
    assert text[strings_open] == "{"
    strings_close = find_matching_brace(text, strings_open)
    close_line = line_start(text, strings_close)
    prefix = text[:close_line]
    block = make_new_key_block(key, lang_values)
    stripped = prefix.rstrip()
    tail_ws = prefix[len(stripped):]
    if stripped.endswith("{"):
        return stripped + "\n" + block + "\n" + text[close_line:]
    return stripped + ",\n" + block + tail_ws + text[close_line:]


def set_language_value(text: str, key: str, lang: str, value: str) -> str:
    key_open, key_close = find_key_block(text, key)
    block = text[key_open:key_close + 1]
    loc_match = re.search(r'(?m)^      "localizations" : \{$', block)
    if not loc_match:
        new_inner = (
            "\n      \"localizations\" : {\n"
            + make_lang_block(lang, value)
            + "\n      }\n    "
        )
        return text[:key_open + 1] + new_inner + text[key_close:]

    loc_open = key_open + loc_match.end() - 1
    loc_close = find_matching_brace(text, loc_open)
    loc_body = text[loc_open:loc_close + 1]
    child_iter = list(re.finditer(r'(?m)^        "([^"]+)" : \{$', loc_body))
    children: list[tuple[str, int, int]] = []
    for m in child_iter:
        child_open = loc_open + m.end() - 1
        child_close = find_matching_brace(text, child_open)
        start = line_start(text, loc_open + m.start())
        children.append((m.group(1), start, child_close + 1))

    new_block = make_lang_block(lang, value)
    for c_lang, c_start, c_end in children:
        if c_lang == lang:
            return text[:c_start] + new_block + text[c_end:]
    if not children:
        return text[:loc_open + 1] + "\n" + new_block + "\n      " + text[loc_close:]

    before = [c for c in children if lang_rank(c[0]) < lang_rank(lang)]
    after = [c for c in children if lang_rank(c[0]) > lang_rank(lang)]
    if after:
        pos = after[0][1]
        return text[:pos] + new_block + ",\n" + text[pos:]
    pos = before[-1][2] if before else children[-1][2]
    return text[:pos] + ",\n" + new_block + text[pos:]


def validate(localizable_text: str, overrides: dict[str, str], extras: dict[str, dict[str, str]]) -> list[str]:
    errors: list[str] = []
    strings = json.loads(localizable_text)["strings"]
    for key, value in overrides.items():
        entry = strings.get(key)
        if entry is None:
            errors.append(f"override key not found in Localizable.xcstrings: {key!r}")
            continue
        ja = entry.get("localizations", {}).get("ja", {}).get("stringUnit", {}).get("value")
        if ja != value:
            errors.append(f"ja mismatch for {key!r}")
    for key, lang_values in extras.items():
        entry = strings.get(key)
        if entry is None:
            errors.append(f"extra key not found in Localizable.xcstrings: {key!r}")
            continue
        for lang, value in lang_values.items():
            actual = entry.get("localizations", {}).get(lang, {}).get("stringUnit", {}).get("value")
            if actual != value:
                errors.append(f"{lang} mismatch for extra key {key!r}")
    for key, entry in strings.items():
        if not key:
            continue
        locs = entry.get("localizations", {})
        ja = locs.get("ja", {}).get("stringUnit", {}).get("value", "")
        if not ja.strip():
            errors.append(f"untranslated ja key: {key!r}")
    return errors


def main() -> int:
    check_only = "--check" in sys.argv
    overrides = json.loads(OVERRIDES.read_text(encoding="utf-8"))
    extras = json.loads(EXTRA_STRINGS.read_text(encoding="utf-8")) if EXTRA_STRINGS.is_file() else {}
    original_localizable = LOCALIZABLE.read_bytes().decode("utf-8")
    original_infoplist = INFOPLIST_XC.read_bytes().decode("utf-8")
    localizable = original_localizable
    missing_override_keys = 0
    for key, value in overrides.items():
        try:
            localizable = set_language_value(localizable, key, "ja", value)
        except KeyError:
            missing_override_keys += 1
            print(f"WARN: override key not present (upstream changed it?): {key!r}")
    for key, lang_values in extras.items():
        localizable = ensure_key_block(localizable, key, lang_values)
        for lang, value in lang_values.items():
            localizable = set_language_value(localizable, key, lang, value)
    json.loads(localizable)

    infoplist = original_infoplist
    old_key_line = '    ' + json.dumps(OLD_INFO_KEY, ensure_ascii=False) + ' : {'
    new_key_line = '    ' + json.dumps(NEW_INFO_KEY, ensure_ascii=False) + ' : {'
    if old_key_line in infoplist:
        infoplist = infoplist.replace(old_key_line, new_key_line, 1)
    for key, lang_map in INFO_EXTRA.items():
        for lang, value in lang_map.items():
            infoplist = set_language_value(infoplist, key, lang, value)
    json.loads(infoplist)

    errors = validate(localizable, overrides, extras)
    if errors:
        for e in errors[:20]:
            print("ERROR:", e)
        print(f"FAILED: {len(errors)} locale issue(s)")
        return 1

    if check_only:
        pending = []
        if localizable != original_localizable:
            pending.append("Rclone GUI/Localizable.xcstrings")
        if infoplist != original_infoplist:
            pending.append("Rclone GUI/InfoPlist.xcstrings")
        if pending:
            for rel in pending:
                print(f"would update: {rel}")
            return 1
        print(f"OK: Japanese localization complete ({len(overrides)} overrides, {len(extras)} extra strings)")
        return 0

    if localizable != original_localizable:
        LOCALIZABLE.write_bytes(localizable.encode("utf-8"))
    if infoplist != original_infoplist:
        INFOPLIST_XC.write_bytes(infoplist.encode("utf-8"))
    print(
        f"Applied {len(overrides)} ja overrides and {len(extras)} extra strings "
        f"(missing keys: {missing_override_keys}); InfoPlist.xcstrings updated."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
