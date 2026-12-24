from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class AdderMetrics:
    bits: int
    mode: str
    gate_count: int
    depth: int


def estimate_rca_metrics(n: int) -> AdderMetrics:
    """Bộ cộng gợn sóng (Ripple-Carry Adder) n-bit.
    Mỗi Full Adder: 2 XOR + 2 AND + 1 OR = 5 cổng.
    Độ sâu đường găng (carry chain): 2*n + 1 cổng.
    """
    return AdderMetrics(bits=n, mode="rca", gate_count=5 * n, depth=2 * n + 1)


def estimate_cla_metrics(n: int) -> AdderMetrics:
    """Bộ cộng nhìn trước số nhớ dạng cây (Tree CLA) n-bit.
    Số cổng xấp xỉ: 4*n + 2*n*ceil(log2(n)).
    Độ sâu đường găng: 2 + 2*ceil(log2(n)) cổng (Θ(log n)).
    """
    levels = math.ceil(math.log2(max(n, 2)))
    gate_count = 4 * n + 2 * n * levels
    depth = 2 + 2 * levels
    return AdderMetrics(bits=n, mode="cla", gate_count=gate_count, depth=depth)


def print_comparison_table(bit_widths: tuple[int, ...] = (4, 8, 16, 32, 64)) -> None:
    print(f"{'n-bit':>6} | {'RCA Gates':>10} | {'RCA Depth':>10} | {'CLA Gates':>10} | {'CLA Depth':>10}")
    print("-" * 58)
    for n in bit_widths:
        rca = estimate_rca_metrics(n)
        cla = estimate_cla_metrics(n)
        print(
            f"{n:>6} | {rca.gate_count:>10} | {rca.depth:>10} | "
            f"{cla.gate_count:>10} | {cla.depth:>10}"
        )


if __name__ == "__main__":
    print_comparison_table()