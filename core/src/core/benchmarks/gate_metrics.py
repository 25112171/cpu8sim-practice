from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Literal

from core.combinational import adders, gates_ext
from core.combinational.alu8 import AluOp, alu8
from core.models.gates import Bit, nand as _raw_nand


@dataclass(frozen=True)
class AdderMetrics:
    bits: int
    mode: str
    gate_count: int
    depth: int
    nand_count: int = 0
    nand_depth: int = 0


class _TracedBit(int):
    """Bit mang thông tin độ sâu đường găng theo cổng (tính bằng cổng NAND và cổng logic)."""

    nand_depth: int
    gate_depth: int

    def __new__(cls, value: int, nand_depth: int = 0, gate_depth: int = 0) -> _TracedBit:
        obj = super().__new__(cls, value)
        obj.nand_depth = nand_depth
        obj.gate_depth = gate_depth
        return obj


def _depth_of(x: int) -> tuple[int, int]:
    if isinstance(x, _TracedBit):
        return x.nand_depth, x.gate_depth
    return 0, 0


def _trace_circuit(fn: Callable[[], object]) -> tuple[int, int, int, int]:
    """Đo số cổng logic, độ sâu cổng logic, số cổng NAND và độ sâu NAND thực tế khi chạy mạch."""
    orig_nand = gates_ext.nand
    orig_inv = gates_ext.inv
    orig_and = gates_ext.gate_and
    orig_or = gates_ext.gate_or
    orig_xor = gates_ext.gate_xor
    orig_mux2 = gates_ext.gate_mux2

    orig_adders_and = adders.gate_and
    orig_adders_or = adders.gate_or
    orig_adders_xor = adders.gate_xor

    nand_count = 0
    gate_count = 0
    max_nand_depth = 0
    max_gate_depth = 0

    def traced_nand(a: int, b: int) -> Bit:
        nonlocal nand_count, max_nand_depth
        nand_count += 1
        na, ga = _depth_of(a)
        nb, gb = _depth_of(b)
        nd = max(na, nb) + 1
        if nd > max_nand_depth:
            max_nand_depth = nd
        val = _raw_nand(int(a), int(b))
        return _TracedBit(val, nand_depth=nd, gate_depth=max(ga, gb))  # type: ignore[return-value]

    def _wrap_unary(orig_fn: Callable[[int], Bit]) -> Callable[[int], Bit]:
        def wrapper(a: int) -> Bit:
            nonlocal gate_count, max_gate_depth
            gate_count += 1
            _, ga = _depth_of(a)
            res = orig_fn(a)
            nd, _ = _depth_of(res)
            gd = ga + 1
            if gd > max_gate_depth:
                max_gate_depth = gd
            return _TracedBit(int(res), nand_depth=nd, gate_depth=gd)  # type: ignore[return-value]

        return wrapper

    def _wrap_binary(orig_fn: Callable[[int, int], Bit]) -> Callable[[int, int], Bit]:
        def wrapper(a: int, b: int) -> Bit:
            nonlocal gate_count, max_gate_depth
            gate_count += 1
            _, ga = _depth_of(a)
            _, gb = _depth_of(b)
            res = orig_fn(a, b)
            nd, _ = _depth_of(res)
            gd = max(ga, gb) + 1
            if gd > max_gate_depth:
                max_gate_depth = gd
            return _TracedBit(int(res), nand_depth=nd, gate_depth=gd)  # type: ignore[return-value]

        return wrapper

    try:
        setattr(gates_ext, "nand", traced_nand)
        w_inv = _wrap_unary(orig_inv)
        w_and = _wrap_binary(orig_and)
        w_or = _wrap_binary(orig_or)
        w_xor = _wrap_binary(orig_xor)

        setattr(gates_ext, "inv", w_inv)
        setattr(gates_ext, "gate_and", w_and)
        setattr(gates_ext, "gate_or", w_or)
        setattr(gates_ext, "gate_xor", w_xor)

        setattr(adders, "gate_and", w_and)
        setattr(adders, "gate_or", w_or)
        setattr(adders, "gate_xor", w_xor)

        def w_mux2(d0: int, d1: int, sel: int) -> Bit:
            nonlocal gate_count, max_gate_depth
            gate_count += 1
            _, g0 = _depth_of(d0)
            _, g1 = _depth_of(d1)
            _, gs = _depth_of(sel)
            res = orig_mux2(d0, d1, sel)
            nd, _ = _depth_of(res)
            gd = max(g0, g1, gs) + 1
            if gd > max_gate_depth:
                max_gate_depth = gd
            return _TracedBit(int(res), nand_depth=nd, gate_depth=gd)  # type: ignore[return-value]

        setattr(gates_ext, "gate_mux2", w_mux2)
        fn()
    finally:
        setattr(gates_ext, "nand", orig_nand)
        setattr(gates_ext, "inv", orig_inv)
        setattr(gates_ext, "gate_and", orig_and)
        setattr(gates_ext, "gate_or", orig_or)
        setattr(gates_ext, "gate_xor", orig_xor)
        setattr(gates_ext, "gate_mux2", orig_mux2)
        setattr(adders, "gate_and", orig_adders_and)
        setattr(adders, "gate_or", orig_adders_or)
        setattr(adders, "gate_xor", orig_adders_xor)

    return gate_count, max_gate_depth, nand_count, max_nand_depth


def measure_adder_metrics(n: int, mode: Literal["rca", "cla"]) -> AdderMetrics:
    """Đo trực tiếp số cổng và độ sâu đường găng trên mạch bộ cộng n-bit thật."""
    if n < 1:
        raise ValueError(f"Số bit phải >= 1, nhận được: {n}")

    a: list[Bit] = [_TracedBit(0) for _ in range(n)]  # type: ignore[misc]
    b: list[Bit] = [_TracedBit(1) for _ in range(n)]  # type: ignore[misc]
    cin: Bit = _TracedBit(0)  # type: ignore[assignment]

    if mode == "rca":
        gc, gd, nc, nd = _trace_circuit(lambda: adders.ripple_carry_adder_n(a, b, cin))
    elif mode == "cla":
        gc, gd, nc, nd = _trace_circuit(lambda: adders.carry_lookahead_adder_n(a, b, cin))
    else:
        raise ValueError(f"Chế độ bộ cộng không hợp lệ: {mode}")

    return AdderMetrics(
        bits=n,
        mode=mode,
        gate_count=gc,
        depth=gd,
        nand_count=nc,
        nand_depth=nd,
    )


def measure_alu8_metrics(op: AluOp = "ADD", adder_mode: Literal["rca", "cla"] = "cla") -> AdderMetrics:
    """Đo trực tiếp số cổng và độ sâu đường găng trên ALU 8-bit cho phép toán cụ thể."""
    a: list[Bit] = [_TracedBit(0) for _ in range(8)]  # type: ignore[misc]
    b: list[Bit] = [_TracedBit(1) for _ in range(8)]  # type: ignore[misc]
    gc, gd, nc, nd = _trace_circuit(lambda: alu8(a, b, op, adder_mode=adder_mode))
    return AdderMetrics(
        bits=8,
        mode=f"alu8-{op.lower()}-{adder_mode}",
        gate_count=gc,
        depth=gd,
        nand_count=nc,
        nand_depth=nd,
    )


def estimate_rca_metrics(n: int) -> AdderMetrics:
    """Đo số cổng và độ sâu mạch thực tế của bộ cộng gợn sóng (RCA) n-bit."""
    return measure_adder_metrics(n, "rca")


def estimate_cla_metrics(n: int) -> AdderMetrics:
    """Đo số cổng và độ sâu mạch thực tế của bộ cộng nhìn trước số nhớ dạng cây (Kogge-Stone) n-bit."""
    return measure_adder_metrics(n, "cla")


def print_comparison_table(bit_widths: tuple[int, ...] = (4, 8, 16, 32, 64)) -> None:
    print(
        f"{'n-bit':>6} | {'RCA Gates':>10} | {'RCA Depth':>10} | "
        f"{'CLA Gates':>10} | {'CLA Depth':>10} | {'CLA/RCA Depth':>13}"
    )
    print("-" * 74)
    for n in bit_widths:
        rca = estimate_rca_metrics(n)
        cla = estimate_cla_metrics(n)
        ratio = cla.depth / rca.depth if rca.depth else 0.0
        print(
            f"{n:>6} | {rca.gate_count:>10} | {rca.depth:>10} | "
            f"{cla.gate_count:>10} | {cla.depth:>10} | {ratio:>12.2f}x"
        )


if __name__ == "__main__":
    print_comparison_table()
