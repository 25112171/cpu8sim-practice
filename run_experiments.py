"""Tập lệnh chạy lại toàn bộ thực nghiệm cho CPU8Sim (R4)."""
from __future__ import annotations

import random
import subprocess
import sys

# Cố định hạt giống (seed) cho mọi bộ sinh dữ liệu ngẫu nhiên
SEED = 42
random.seed(SEED)


def main() -> None:
    print(f"=== CPU8Sim Experiments (seed={SEED}) ===\n")

    print("[1/2] Chạy bộ kiểm thử tích hợp (pytest test -v)...")
    res = subprocess.run([sys.executable, "-m", "pytest", "test", "-v"], check=False)
    if res.returncode != 0:
        sys.exit(res.returncode)

    print("\n[2/2] Hoàn tất chạy lại thực nghiệm.")
    print("Gợi ý: Nếu module core.benchmarks có hàm đo CLA/RCA, hãy gọi trực tiếp tại đây.")


if __name__ == "__main__":
    main()