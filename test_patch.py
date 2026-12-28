#!/usr/bin/env python3
"""Automated tests for the King Exit Enhancement Patch."""

import hashlib
import os
from pathlib import Path
import shutil
import tempfile
import unittest
import zlib

import apply_patch
import rgss3a
import rvdata2

PATCH_DIR = Path(__file__).resolve().parent
LIVE_GAME_DIR = Path(os.environ["KING_EXIT_DIR"]) if os.environ.get("KING_EXIT_DIR") else None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


class TestKingExitPatch(unittest.TestCase):
    def test_options_rb_exists_and_ruby19_safe(self):
        src = (PATCH_DIR / "options.rb").read_text(encoding="utf-8")
        self.assertIn("module KEOptions", src)
        self.assertIn("ke_scaler.dll", src)
        self.assertIn("ke_scaler_present", src)
        self.assertNotIn("RHWOptions", src)
        self.assertNotIn("rhw_scaler", src)
        # Ensure Ruby 1.9.2 compatibility (no safe-navigation or clamp method calls on Numeric)
        self.assertNotIn("&.", src)
        self.assertNotIn("%i[", src)

    def test_scaler_dll_built(self):
        dll = PATCH_DIR / "ke_scaler.dll"
        self.assertTrue(dll.is_file())
        self.assertGreater(dll.stat().st_size, 4096)

    def test_rgss3a_roundtrip_and_apply_restore(self):
        if LIVE_GAME_DIR is None or not (LIVE_GAME_DIR / "Game.rgss3a").is_file():
            self.skipTest("Set KING_EXIT_DIR to run live archive round-trip test")

        with tempfile.TemporaryDirectory(prefix="ke-patch-test-") as td:
            work = Path(td) / "kingexit"
            work.mkdir()
            src_archive = LIVE_GAME_DIR / "Game.rgss3a"
            dst_archive = work / "Game.rgss3a"
            shutil.copy2(src_archive, dst_archive)

            # If the live install is already patched, restore our temp copy to
            # the original unpatched archive first so we test the full cycle.
            live_backup = LIVE_GAME_DIR / apply_patch.BACKUP_DIR_NAME
            if live_backup.is_dir():
                shutil.copytree(live_backup, work / apply_patch.BACKUP_DIR_NAME)
                apply_patch.restore_patch(work)

            # Create a dummy save file to verify saves are never modified
            save_file = work / "Save01.rvdata2"
            save_bytes = b"dummy-save-data-untouched"
            save_file.write_bytes(save_bytes)

            orig_sha = sha256_file(dst_archive)
            orig_idx = rgss3a.read_index(dst_archive)
            self.assertEqual(len(orig_idx.entries), 1998)

            # 1. Apply patch
            res1 = apply_patch.apply_patch(work)
            self.assertEqual(res1["original_archive_sha256"], orig_sha)
            self.assertNotEqual(res1["archive_sha256"], orig_sha)
            self.assertTrue((work / "ke_scaler.dll").is_file())

            # 2. Verify injected script is right before Main and valid zlib UTF-8
            scripts_raw = rgss3a.read_entry(dst_archive, "Data/Scripts.rvdata2")
            root = rvdata2.loads(scripts_raw)
            titles = [list(rvdata2.iter_strings(e))[1].data.decode("utf-8", "replace") for e in root.children]
            ke_idx = titles.index("KEOptions")
            main_idx = titles.index("Main")
            self.assertEqual(ke_idx + 1, main_idx)
            ke_comp = list(rvdata2.iter_strings(root.children[ke_idx]))[2].data
            ke_text = zlib.decompress(ke_comp).decode("utf-8")
            self.assertEqual(ke_text, (PATCH_DIR / "options.rb").read_text(encoding="utf-8"))

            # 3. Verify untouched entry (Data/System.rvdata2) is byte-identical
            self.assertEqual(
                rgss3a.read_entry(dst_archive, "Data/System.rvdata2"),
                rgss3a.read_entry(src_archive, "Data/System.rvdata2"),
            )

            # 4. Idempotent re-apply produces identical archive SHA-256
            res2 = apply_patch.apply_patch(work)
            self.assertEqual(res2["archive_sha256"], res1["archive_sha256"])

            # 5. Verify helper passes
            v = apply_patch.verify_patch(work)
            self.assertTrue(v["ke_options_present"])
            self.assertTrue(v["scaler_matches_build"])

            # 6. Restore reproduces EXACT original Game.rgss3a SHA-256 byte for byte
            res_restore = apply_patch.restore_patch(work)
            self.assertTrue(res_restore["exact_match"])
            self.assertEqual(res_restore["restored_archive_sha256"], orig_sha)
            self.assertFalse((work / "ke_scaler.dll").exists())
            self.assertFalse((work / apply_patch.BACKUP_DIR_NAME).exists())

            # 7. Save file untouched throughout
            self.assertEqual(save_file.read_bytes(), save_bytes)


if __name__ == "__main__":
    unittest.main()
