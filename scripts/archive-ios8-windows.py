"""明确归档已完成来源检查的单个 Windows 资产，不下载、安装或发布。"""
import argparse
import hashlib
import json
import os
import re
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4


PROJECT = "VPN-hiddify-app"
SOURCE = Path(__file__).resolve().parents[1]
ASSETS = {
    "ios8-vpn-windows-x64-preview-unsigned.exe": "preview",
    "ios8-vpn-windows-x64-signed-candidate.exe": "candidate",
    "hiddify-windows-setup-x64.exe": "release",
    "hiddify-windows-setup-x64.msix": "release",
    "hiddify-windows-portable-x64.zip": "release",
}


def child(base, *parts):
    result = base.joinpath(*parts)
    if result.resolve() != result:
        raise ValueError("refusing a redirected archive directory")
    return result


def append_log(project, row):
    try:
        folder = child(project, "数据", "日志")
        folder.mkdir(parents=True, exist_ok=True)
        log = child(folder, "windows-archive.jsonl")
        if log.exists() and (not log.is_file() or log.stat().st_nlink != 1):
            return False
        flags = os.O_APPEND | os.O_CREAT | os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(log, flags, 0o600)
        try:
            info = os.fstat(fd)
            data = (json.dumps(row, separators=(",", ":")) + "\n").encode("utf-8")
            return stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and os.write(fd, data) == len(data)
        finally:
            os.close(fd)
    except (OSError, ValueError, RuntimeError):
        return False


def archive(root, asset, expected):
    """保留原件，只在完整复制且 SHA-256 相符时公布批次。"""
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected):
        raise ValueError("expected SHA-256 must contain 64 hex characters")
    if not root.is_absolute():
        raise ValueError("IOS8_STORAGE_ROOT must be an absolute path")
    root = root.resolve(strict=True)
    project = child(root, PROJECT)
    if not project.is_dir() or project == SOURCE or SOURCE in project.parents:
        raise ValueError("register a project directory outside the Git checkout first")
    category = ASSETS.get(asset.name.lower())
    if category is None or asset.is_symlink() or not asset.is_file() or asset.stat().st_size == 0:
        raise ValueError("expected a nonempty Windows asset with a known workflow filename")

    output = child(project, "出餐口", "windows", category)
    output.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    batch = output / (now.strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:12])
    with TemporaryDirectory(prefix=".staging-", dir=output) as temp:
        staged = Path(temp) / "archive"
        staged.mkdir()
        dest = staged / asset.name
        checksum = hashlib.sha256()
        size = 0
        with asset.open("rb") as original, dest.open("xb") as target:
            if not stat.S_ISREG(os.fstat(original.fileno()).st_mode):
                raise ValueError("source is not a regular file")
            for block in iter(lambda: original.read(1024 * 1024), b""):
                target.write(block)
                checksum.update(block)
                size += len(block)
        actual = checksum.hexdigest()
        if actual != expected.lower():
            raise ValueError("asset SHA-256 mismatch")
        if batch.exists() or batch.is_symlink():
            raise FileExistsError("batch already exists")
        staged.rename(batch)
    row = {"timeUtc": now.isoformat(timespec="seconds"), "kind": category,
           "action": "archive", "outcome": "saved", "sha256": actual, "bytes": size}
    return {"file": str(batch / asset.name), "logSaved": append_log(project, row), **row}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    args = parser.parse_args()
    raw = os.environ.get("IOS8_STORAGE_ROOT")
    if not raw:
        parser.error("set IOS8_STORAGE_ROOT to the project disk root")
    try:
        result = archive(Path(raw), args.asset, args.sha256)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Archive refused: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
