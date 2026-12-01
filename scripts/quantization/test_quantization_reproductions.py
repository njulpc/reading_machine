#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""量化复现测试入口：对 10 篇论文 demo 执行 synthetic 模式验证。

用法：python scripts/quantization/test_quantization_reproductions.py
"""
import subprocess
import sys
from pathlib import Path

QUANT_DIR = Path(__file__).resolve().parent
PAPER_IDS = [
    "2611.38968", "2611.39003", "2611.39032", "2611.39103", "2611.39144",
    "2611.39190", "2611.39201", "2611.39696", "2611.40586", "2611.40827",
]


def run_one(pid):
    demo = QUANT_DIR / pid / "demo.py"
    if not demo.exists():
        return pid, False, "missing demo.py"
    proc = subprocess.run(
        [sys.executable, str(demo), "--mode", "synthetic"],
        capture_output=True, text=True, timeout=180,
    )
    ok = proc.returncode == 0 and proc.stdout.strip()
    return pid, ok, proc.stdout.strip() + ("\n" + proc.stderr.strip() if proc.stderr.strip() else "")


def main():
    results = []
    for pid in PAPER_IDS:
        pid_, ok, out = run_one(pid)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {pid_}")
        print(out)
        print("-" * 60)
        results.append(bool(ok))
    print(f"total={len(results)}, pass={sum(results)}")
    if not all(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
