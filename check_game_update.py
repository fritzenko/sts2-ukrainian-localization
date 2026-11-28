import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
GAME_DIR = os.path.dirname(ROOT)
PCK_PATH = os.path.join(GAME_DIR, "SlayTheSpire2.pck")
REF_DIR = os.path.join(ROOT, "reference", "eng")
UKR_DIR = os.path.join(ROOT, "localization", "ukr")


def extract_eng_from_pck(pck_path: str) -> dict[str, dict[str, str]]:
    tables: dict[str, dict[str, str]] = {}
    with open(pck_path, "rb") as f:
        magic = f.read(4)
        if magic != b"GDPC":
            raise RuntimeError(f"Unexpected PCK magic: {magic!r}")
        fmt_ver, _maj, _min, _pat, flags, file_base, dir_base = struct.unpack("<IIIIIQQ", f.read(36))
        if fmt_ver != 3:
            raise RuntimeError(f"Unsupported PCK format version: {fmt_ver}")
        f.seek(dir_base)
        (count,) = struct.unpack("<I", f.read(4))
        entries = []
        for _ in range(count):
            (plen,) = struct.unpack("<I", f.read(4))
            rel_path = f.read(plen).rstrip(b"\x00").decode("utf-8", errors="replace")
            offset, size = struct.unpack("<QQ", f.read(16))
            _md5 = f.read(16)
            _eflags = struct.unpack("<I", f.read(4))
            if rel_path.startswith("localization/eng/") and rel_path.endswith(".json"):
                entries.append((os.path.basename(rel_path), offset, size))

        for fname, offset, size in entries:
            abs_off = (file_base + offset) if (flags & 2) else offset
            f.seek(abs_off)
            raw = f.read(size).decode("utf-8")
            tables[fname] = json.loads(raw)
    return tables


def get_vars(text: str) -> set[str]:
    return set(re.findall(r"\{([A-Za-z_#][A-Za-z0-9_.]*)", text))


def main() -> None:
    update_ref = "--update-ref" in sys.argv
    if not os.path.exists(PCK_PATH):
        print(f"ERROR: Game PCK not found at {PCK_PATH}")
        sys.exit(1)

    print(f"Scanning {PCK_PATH} ...")
    live_eng = extract_eng_from_pck(PCK_PATH)

    added_tables = []
    removed_tables = []
    new_keys = []
    removed_keys = []
    changed_eng_text = []
    broken_placeholders = []

    ref_files = set(f for f in os.listdir(REF_DIR) if f.endswith(".json")) if os.path.isdir(REF_DIR) else set()
    live_files = set(live_eng.keys())

    for fname in sorted(live_files - ref_files):
        added_tables.append(fname)
    for fname in sorted(ref_files - live_files):
        removed_tables.append(fname)

    for fname in sorted(live_files):
        live_tbl = live_eng[fname]
        ref_path = os.path.join(REF_DIR, fname)
        ukr_path = os.path.join(UKR_DIR, fname)
        old_ref = json.load(open(ref_path, encoding="utf-8")) if os.path.exists(ref_path) else {}
        ukr_tbl = json.load(open(ukr_path, encoding="utf-8")) if os.path.exists(ukr_path) else {}

        for k, live_val in live_tbl.items():
            if k not in ukr_tbl:
                new_keys.append((fname, k, live_val))
            else:
                if k in old_ref and old_ref[k] != live_val:
                    changed_eng_text.append((fname, k, old_ref[k], live_val))
                live_vars = get_vars(live_val)
                ukr_vars = get_vars(ukr_tbl[k])
                if live_vars != ukr_vars:
                    broken_placeholders.append((fname, k, live_vars - ukr_vars, ukr_vars - live_vars))

        for k in ukr_tbl:
            if k not in live_tbl and not (fname == "settings_ui.json" and k == "LANGUAGE_UKR"):
                removed_keys.append((fname, k))

    print("\n=== Game Update Localization Diff ===")
    print(f"Tables in game PCK: {len(live_files)}")
    print(f"New tables: {len(added_tables)} {added_tables}")
    print(f"Removed tables: {len(removed_tables)} {removed_tables}")
    print(f"New untranslated keys: {len(new_keys)}")
    print(f"Removed/obsolete keys: {len(removed_keys)}")
    print(f"Changed English texts: {len(changed_eng_text)}")
    print(f"Placeholder mismatches (URGENT): {len(broken_placeholders)}")

    if broken_placeholders:
        print("\n--- URGENT: Placeholder Mismatches ---")
        for fname, k, miss, extra in broken_placeholders[:30]:
            print(f"  {fname} :: {k} | missing={sorted(miss)} extra={sorted(extra)}")

    if new_keys:
        print("\n--- New Keys (first 30) ---")
        for fname, k, val in new_keys[:30]:
            preview = val.replace("\n", "\\n")[:90]
            print(f"  {fname} :: {k} = {preview}")

    if changed_eng_text:
        print("\n--- Changed English Texts (first 30) ---")
        for fname, k, old_v, new_v in changed_eng_text[:30]:
            print(f"  {fname} :: {k}")
            print(f"    OLD: {old_v.replace(chr(10), ' ')[:100]}")
            print(f"    NEW: {new_v.replace(chr(10), ' ')[:100]}")

    if update_ref:
        os.makedirs(REF_DIR, exist_ok=True)
        for fname, data in live_eng.items():
            out_path = os.path.join(REF_DIR, fname)
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.write("\n")
        print(f"\nUpdated reference/eng/ with {len(live_eng)} fresh tables from SlayTheSpire2.pck.")
    else:
        print("\nTip: run 'python check_game_update.py --update-ref' after updating translations to refresh reference/eng/.")


if __name__ == "__main__":
    main()
