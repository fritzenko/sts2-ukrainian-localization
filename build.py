import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
GAME_DIR = os.path.dirname(ROOT)
ENG_DIR = os.path.join(ROOT, "reference", "eng")
UKR_DIR = os.path.join(ROOT, "localization", "ukr")
SRC_PROJ = os.path.join(ROOT, "src", "UkrainianLocalization.csproj")
VAL_PROJ = os.path.join(ROOT, "tools", "Validator", "Validator.csproj")
MOD_ID = "UkrainianLocalization"
DEPLOY_DIR = os.path.join(GAME_DIR, "mods", MOD_ID)
WORKSHOP_CONTENT_DIR = os.path.join(ROOT, "workshop", MOD_ID, "content")

MANIFEST = {
    "id": MOD_ID,
    "name": "Українська локалізація (Ukrainian)",
    "author": "Fritzenko",
    "description": "Повний український переклад Slay the Spire 2 (усі 46 таблиць: карти, ефекти, реліквії, зілля, монстри, події, Древні, епохи, інтерфейс та налаштування).",
    "version": "1.0.0",
    "has_pck": True,
    "has_dll": True,
    "affects_gameplay": False,
    "min_game_version": "0.114.0",
}


def align(n: int, boundary: int = 16) -> int:
    return (n + boundary - 1) // boundary * boundary


def build_pck_v3(files: list[tuple[str, bytes]], out_path: str) -> None:
    """Write a Godot 4.5.1 PCK v3 archive (flags=2 PACK_REL_FILEBASE)."""
    # Header: 4 (GDPC) + 36 (fmt_ver, 4, 5, 1, flags, file_base, dir_base) + 64 (reserved) = 104 bytes
    file_base = 112  # 104 aligned to 16 bytes
    data_chunks = []
    index_entries = []
    rel_offset = 0

    for rel_path, content in sorted(files, key=lambda x: x[0]):
        md5 = hashlib.md5(content).digest()
        index_entries.append((rel_path, rel_offset, len(content), md5))
        data_chunks.append(content)
        padded_len = align(len(content), 16)
        if padded_len > len(content):
            data_chunks.append(b"\x00" * (padded_len - len(content)))
        rel_offset += padded_len

    dir_base = file_base + rel_offset

    with open(out_path, "wb") as f:
        f.write(b"GDPC")
        f.write(struct.pack("<IIIIIQQ", 3, 4, 5, 1, 2, file_base, dir_base))
        f.write(b"\x00" * 64)
        f.write(b"\x00" * (file_base - 104))
        for chunk in data_chunks:
            f.write(chunk)
        assert f.tell() == dir_base, f"dir_base mismatch: {f.tell()} != {dir_base}"
        f.write(struct.pack("<I", len(index_entries)))
        for rel_path, offset, size, md5 in index_entries:
            path_bytes = rel_path.encode("utf-8")
            plen = align(len(path_bytes), 4)
            f.write(struct.pack("<I", plen))
            f.write(path_bytes + b"\x00" * (plen - len(path_bytes)))
            f.write(struct.pack("<QQ", offset, size))
            f.write(md5)
            f.write(struct.pack("<I", 0))


def run_cmd(cmd: list[str]) -> None:
    print(">>", " ".join(cmd))
    res = subprocess.run(cmd, cwd=ROOT)
    if res.returncode != 0:
        sys.exit(res.returncode)


def main() -> None:
    os.makedirs(UKR_DIR, exist_ok=True)
    os.makedirs(DEPLOY_DIR, exist_ok=True)

    # 1. Build C# mod DLL
    run_cmd(["dotnet", "build", SRC_PROJ, "-c", "Release"])

    # 2. Validate all Ukrainian JSON files using SmartFormat
    run_cmd(["dotnet", "run", "--project", VAL_PROJ, "--", ENG_DIR, UKR_DIR])

    # 3. Collect all 46 tables: use translated JSON if present, else '{}' so LocTable falls back to eng
    eng_files = sorted(f for f in os.listdir(ENG_DIR) if f.endswith(".json"))
    pck_files: list[tuple[str, bytes]] = []
    translated_keys = 0
    total_eng_keys = 0

    for fname in eng_files:
        eng_data = json.load(open(os.path.join(ENG_DIR, fname), encoding="utf-8"))
        total_eng_keys += len(eng_data)
        ukr_path = os.path.join(UKR_DIR, fname)
        if os.path.exists(ukr_path):
            ukr_data = json.load(open(ukr_path, encoding="utf-8"))
            translated_keys += len(ukr_data)
            payload = json.dumps(ukr_data, ensure_ascii=False, indent=2).encode("utf-8")
        else:
            payload = b"{}\n"
        pck_files.append((f"localization/ukr/{fname}", payload))

    pck_out = os.path.join(DEPLOY_DIR, f"{MOD_ID}.pck")
    build_pck_v3(pck_files, pck_out)

    # 4. Copy DLL and write manifest
    dll_src = os.path.join(ROOT, "src", "bin", "Release", "net9.0", f"{MOD_ID}.dll")
    dll_dst = os.path.join(DEPLOY_DIR, f"{MOD_ID}.dll")
    shutil.copy2(dll_src, dll_dst)

    manifest_dst = os.path.join(DEPLOY_DIR, f"{MOD_ID}.json")
    with open(manifest_dst, "w", encoding="utf-8") as f:
        json.dump(MANIFEST, f, ensure_ascii=False, indent=2)

    # 5. Sync release files to Steam Workshop workspace content/ if workspace exists
    ws_dir = os.path.dirname(WORKSHOP_CONTENT_DIR)
    if os.path.isdir(ws_dir):
        os.makedirs(WORKSHOP_CONTENT_DIR, exist_ok=True)
        for fname in (f"{MOD_ID}.json", f"{MOD_ID}.dll", f"{MOD_ID}.pck"):
            shutil.copy2(os.path.join(DEPLOY_DIR, fname), os.path.join(WORKSHOP_CONTENT_DIR, fname))

    pct = (translated_keys / total_eng_keys * 100.0) if total_eng_keys else 0.0
    print(f"\nBuild complete!")
    print(f"  Deployed to: {DEPLOY_DIR}")
    print(f"  Packed {len(pck_files)} tables into {os.path.basename(pck_out)} ({os.path.getsize(pck_out):,} bytes)")
    print(f"  Translated keys: {translated_keys}/{total_eng_keys} ({pct:.1f}%)")


if __name__ == "__main__":
    main()
