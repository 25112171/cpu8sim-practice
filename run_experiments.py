"""Tập lệnh chạy lại toàn bộ thực nghiệm cho CPU8Sim (R4)."""
from __future__ import annotations

import random
import subprocess
import sys

from core.benchmarks.gate_metrics import print_comparison_table

# Cố định hạt giống (seed) cho mọi bộ sinh dữ liệu ngẫu nhiên
SEED = 42
random.seed(SEED)


def main() -> None:
    print(f"=== CPU8Sim Experiments (seed={SEED}) ===\n")

    print("[1/2] Chạy bộ kiểm thử tích hợp (pytest test -v)...")
    res = subprocess.run([sys.executable, "-m", "pytest", "test", "-v"], check=False)
    if res.returncode != 0:
        sys.exit(res.returncode)

    print("\n[2/2] Đo số cổng và độ sâu đường găng thực tế của ALU (RCA vs Kogge-Stone CLA):")
    print_comparison_table((4, 8, 16, 32, 64))


if __name__ == "__main__":
    main()
