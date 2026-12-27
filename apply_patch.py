#!/usr/bin/env python3
"""Apply or restore the King Exit Enhancement Patch.

Patches Data\\Scripts.rvdata2 inside Game.rgss3a deterministically (preserving
every other archive entry verbatim) and installs ke_scaler.dll beside Game.exe.
Saves the original Data\\Scripts.rvdata2 (~541 KB) + original Game.rgss3a SHA-256
in ke_patch_backup/ so --restore reproduces the exact original Game.rgss3a byte
for byte. Never touches save files or Game.ini.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

import rgss3a
import rvdata2

PATCH_DIR = Path(__file__).resolve().parent
OPTIONS_RB = PATCH_DIR / "options.rb"
SCALER_DLL = PATCH_DIR / "ke_scaler.dll"

SCRIPT_TITLE = "KEOptions"
SCRIPT_ID = "99900001"
BACKUP_DIR_NAME = ".ke_patch_backup"
BACKUP_SCRIPTS_NAME = "Scripts.original.rvdata2"
BACKUP_META_NAME = "backup.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def find_game_dir(raw_path: str) -> Path:
    p = Path(raw_path).expanduser().resolve()
    if (p / "Game.rgss3a").is_file():
        return p
    if (p / "kingexit" / "Game.rgss3a").is_file():
        return p / "kingexit"
    raise FileNotFoundError(f"Could not find Game.rgss3a in {p}")


def strip_existing_ke_options(scripts_data: bytes) -> bytes:
    """Remove any previously injected KEOptions script entry (for idempotent re-apply)."""
    root = rvdata2.loads(scripts_data)
    filtered = []
    for entry in root.children:
        strings = list(rvdata2.iter_strings(entry))
        if len(strings) >= 3 and strings[1].data == SCRIPT_TITLE.encode("utf-8"):
            continue
        filtered.append(entry)
    if len(filtered) == len(root.children):
        return scripts_data
    root.children = filtered
    return rvdata2.dumps(root)


def build_patched_scripts(original_scripts: bytes, options_code: str) -> bytes:
    base = strip_existing_ke_options(original_scripts)
    return rvdata2.insert_script(
        base,
        before_title="Main",
        title=SCRIPT_TITLE,
        code=options_code,
        script_id=SCRIPT_ID,
    )


def apply_patch(game_dir: Path) -> dict:
    archive = game_dir / "Game.rgss3a"
    if not archive.is_file():
        raise FileNotFoundError(f"Missing {archive}")
    if not OPTIONS_RB.is_file():
        raise FileNotFoundError(f"Missing {OPTIONS_RB}")
    if not SCALER_DLL.is_file():
        raise FileNotFoundError(f"Missing {SCALER_DLL} (run make first)")

    backup_dir = game_dir / BACKUP_DIR_NAME
    backup_scripts_path = backup_dir / BACKUP_SCRIPTS_NAME
    backup_meta_path = backup_dir / BACKUP_META_NAME

    current_scripts = rgss3a.read_entry(archive, "Data/Scripts.rvdata2")
    if backup_scripts_path.is_file() and backup_meta_path.is_file():
        original_scripts = backup_scripts_path.read_bytes()
        meta = json.loads(backup_meta_path.read_text(encoding="utf-8"))
        if sha256_bytes(original_scripts) != meta["original_scripts_sha256"]:
            raise ValueError("Backup Scripts.original.rvdata2 checksum mismatch; refusing to overwrite")
    else:
        # Ensure we are backing up an unpatched Scripts.rvdata2
        original_scripts = strip_existing_ke_options(current_scripts)
        orig_archive_sha = sha256_file(archive) if original_scripts == current_scripts else None
        backup_dir.mkdir(exist_ok=True)
        backup_scripts_path.write_bytes(original_scripts)
        meta = {
            "original_archive_sha256": orig_archive_sha,
            "original_scripts_sha256": sha256_bytes(original_scripts),
            "original_scripts_size": len(original_scripts),
        }
        backup_meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    options_code = OPTIONS_RB.read_text(encoding="utf-8")
    patched_scripts = build_patched_scripts(original_scripts, options_code)

    rgss3a.replace_entries(archive, archive, {"Data/Scripts.rvdata2": patched_scripts})
    shutil.copy2(SCALER_DLL, game_dir / "ke_scaler.dll")

    # Verify the written archive contains the exact patched Scripts.rvdata2
    verify_scripts = rgss3a.read_entry(archive, "Data/Scripts.rvdata2")
    if verify_scripts != patched_scripts:
        raise RuntimeError("Post-write verification of Data/Scripts.rvdata2 failed")

    return {
        "game_dir": str(game_dir),
        "archive_sha256": sha256_file(archive),
        "scripts_sha256": sha256_bytes(patched_scripts),
        "scaler_sha256": sha256_file(game_dir / "ke_scaler.dll"),
        "original_archive_sha256": meta.get("original_archive_sha256"),
    }


def restore_patch(game_dir: Path) -> dict:
    archive = game_dir / "Game.rgss3a"
    backup_dir = game_dir / BACKUP_DIR_NAME
    backup_scripts_path = backup_dir / BACKUP_SCRIPTS_NAME
    backup_meta_path = backup_dir / BACKUP_META_NAME

    if not backup_scripts_path.is_file() or not backup_meta_path.is_file():
        raise FileNotFoundError(f"No patch backup found in {backup_dir}")

    meta = json.loads(backup_meta_path.read_text(encoding="utf-8"))
    original_scripts = backup_scripts_path.read_bytes()
    if sha256_bytes(original_scripts) != meta["original_scripts_sha256"]:
        raise ValueError("Backup Scripts.original.rvdata2 checksum mismatch")

    rgss3a.replace_entries(archive, archive, {"Data/Scripts.rvdata2": original_scripts})
    restored_sha = sha256_file(archive)
    expected_sha = meta.get("original_archive_sha256")
    if expected_sha and restored_sha != expected_sha:
        raise RuntimeError(
            f"Restored Game.rgss3a SHA-256 mismatch: got {restored_sha}, expected {expected_sha}"
        )

    scaler_dst = game_dir / "ke_scaler.dll"
    if scaler_dst.is_file():
        scaler_dst.unlink()
    backup_scripts_path.unlink()
    backup_meta_path.unlink()
    try:
        backup_dir.rmdir()
    except OSError:
        pass

    return {
        "game_dir": str(game_dir),
        "restored_archive_sha256": restored_sha,
        "exact_match": expected_sha is not None and restored_sha == expected_sha,
    }


def verify_patch(game_dir: Path) -> dict:
    archive = game_dir / "Game.rgss3a"
    scaler_dst = game_dir / "ke_scaler.dll"
    if not archive.is_file():
        raise FileNotFoundError(f"Missing {archive}")
    if not scaler_dst.is_file():
        raise FileNotFoundError(f"Missing {scaler_dst}")

    scripts_raw = rgss3a.read_entry(archive, "Data/Scripts.rvdata2")
    root = rvdata2.loads(scripts_raw)
    found = False
    for entry in root.children:
        strings = list(rvdata2.iter_strings(entry))
        if len(strings) >= 3 and strings[1].data == SCRIPT_TITLE.encode("utf-8"):
            found = True
            break
    if not found:
        raise RuntimeError(f"Script {SCRIPT_TITLE!r} not found in {archive}")

    scaler_match = sha256_file(scaler_dst) == sha256_file(SCALER_DLL)
    return {
        "game_dir": str(game_dir),
        "ke_options_present": found,
        "scaler_matches_build": scaler_match,
        "archive_sha256": sha256_file(archive),
        "scaler_sha256": sha256_file(scaler_dst),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="King Exit Enhancement Patch installer")
    parser.add_argument("game_dir", help="Path to King Exit folder (containing Game.rgss3a or kingexit/)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--restore", action="store_true", help="Restore the exact original Game.rgss3a and remove ke_scaler.dll")
    group.add_argument("--verify", action="store_true", help="Verify patch installation without modifying files")
    args = parser.parse_args(argv)

    game_dir = find_game_dir(args.game_dir)
    if args.restore:
        res = restore_patch(game_dir)
    elif args.verify:
        res = verify_patch(game_dir)
    else:
        res = apply_patch(game_dir)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
