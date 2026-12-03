"""只用无可执行内容的合成资产测试本机归档。"""
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "archive-ios8-windows.py"
SPEC = importlib.util.spec_from_file_location("archive_ios8_windows", SCRIPT)
archive = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(archive)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve() / "项目 盘"
        self.project = self.root / archive.PROJECT
        self.project.mkdir(parents=True)
        self.asset = self.root / "IOS8-VPN-Windows-x64-Preview-Unsigned.exe"
        self.payload = b"not a real executable"
        self.asset.write_bytes(self.payload)
        self.sha = hashlib.sha256(self.payload).hexdigest()

    def test_copy_and_log_with_chinese_paths(self):
        result = archive.archive(self.root, self.asset, self.sha)
        artifact = Path(result["file"])
        self.assertEqual(artifact.parent.parent, self.project / "出餐口" / "windows" / "preview")
        self.assertEqual(artifact.read_bytes(), self.payload)
        self.assertEqual(self.asset.read_bytes(), self.payload)
        self.assertTrue(result["logSaved"])
        log = json.loads((self.project / "数据" / "日志" / "windows-archive.jsonl").read_text(encoding="utf-8"))
        self.assertEqual(set(log), {"timeUtc", "kind", "action", "outcome", "sha256", "bytes"})

    def test_mismatch_never_publishes_file(self):
        with self.assertRaisesRegex(ValueError, "mismatch"):
            archive.archive(self.root, self.asset, "0" * 64)
        self.assertEqual(list((self.project / "出餐口" / "windows" / "preview").iterdir()), [])

    def test_log_error_does_not_mask_archive(self):
        with patch.object(archive, "append_log", return_value=False):
            result = archive.archive(self.root, self.asset, self.sha)
        self.assertFalse(result["logSaved"])
        self.assertTrue(Path(result["file"]).is_file())

    def test_unknown_file_is_rejected(self):
        unknown = self.root / "unrelated.zip"
        unknown.write_bytes(self.payload)
        with self.assertRaisesRegex(ValueError, "known workflow filename"):
            archive.archive(self.root, unknown, self.sha)
        self.assertFalse((self.project / "出餐口").exists())


if __name__ == "__main__":
    unittest.main()
