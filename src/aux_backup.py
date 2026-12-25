"""Create a timestamped backup of every frozen file before any auxiliary run.

This script is NEW. It is read-only with respect to the original project:
it copies files into runs/output/backup/<timestamp>/ and never overwrites an
original path.

{"backup": "D:\\..研究生\\year1_1\\课程\\自然语言处理\\project\\NLP_提交与展示\\D11project\\runs\\output\\backup\\20261224_145051_before_aux", "files": 10, "digest_ok": true}
"""
from __future__ import annotations

import argparse
import json
import shutil
import time
from pathlib import Path

from study import FILES, ROOT, freeze_digest


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tag", default="")
    args = ap.parse_args()

    stamp = time.strftime("%Y%m%d_%H%M%S") + (("_" + args.tag) if args.tag else "")
    dest = ROOT / "runs" / "output" / "backup" / stamp
    dest.mkdir(parents=True, exist_ok=False)

    before = freeze_digest()
    extra = ["runs/freeze_v2.json", "runs/test_v2.jsonl", "runs/summary_v2.json"]
    copied = []
    for rel in list(FILES) + extra:
        src = ROOT / rel
        if not src.exists():
            raise SystemExit(f"Missing expected file: {src}")
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
        copied.append(rel)

    after = freeze_digest()
    if before != after:
        raise SystemExit("Frozen digest changed during backup; aborting.")

    manifest = {
        "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "frozen_sha256": before,
        "copied": copied,
        "note": "Original files were not modified. Restore by copying back from this directory.",
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"backup": str(dest), "files": len(copied), "digest_ok": True}, ensure_ascii=False))


if __name__ == "__main__":
    main()
