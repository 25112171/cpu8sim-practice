from __future__ import annotations

import pytest

from core.algorithms.encoding import bits_to_int, int_to_bits
from core.combinational.alu8 import alu8


def _ref_alu8(a: int, b: int, op: str) -> tuple[int, int, int, int, int]:
    """Lời giải tham chiếu số học/logic 8-bit: trả về (res, z, c, n, v)."""
    c = 0
    v = 0
    if op == "ADD":
        total = a + b
        res = total & 0xFF
        c = 1 if total > 0xFF else 0
        v = 1 if ((~(a ^ b) & (a ^ res)) & 0x80) != 0 else 0
    elif op == "SUB":
        b_inv = (~b) & 0xFF
        total = a + b_inv + 1
        res = total & 0xFF
        c = 1 if total > 0xFF else 0
        v = 1 if ((~(a ^ b_inv) & (a ^ res)) & 0x80) != 0 else 0
    elif op == "AND":
        res = a & b
    elif op == "OR":
        res = a | b
    elif op == "XOR":
        res = a ^ b
    elif op == "NOT":
        res = (~a) & 0xFF
    else:
        raise ValueError(f"Unsupported op: {op}")

    z = 1 if res == 0 else 0
    n = (res >> 7) & 1
    return res, z, c, n, v


@pytest.mark.parametrize("adder_mode", ["cla", "rca"])
@pytest.mark.parametrize("op", ["ADD", "SUB", "AND", "OR", "XOR", "NOT"])
def test_alu8_exhaustive_2_pow_16(adder_mode: str, op: str) -> None:
    """Kiểm tra vét cạn toàn bộ 65.536 cặp toán hạng (a, b) in [0..255]."""
    # Tiền xử lý danh sách Bits8 để tăng tốc vòng lặp 65.536 lần
    bits_table = [int_to_bits(x, 8) for x in range(256)]

    # Với phép NOT chỉ phụ thuộc vào a (vẫn kiểm tra đủ 256 giá trị)
    if op == "NOT":
        for a in range(256):
            out = alu8(bits_table[a], bits_table[0], op, adder_mode=adder_mode)  # type: ignore[arg-type]
            res = bits_to_int(out.result, signed=False)
            assert (res, out.flags.z, out.flags.c, out.flags.n, out.flags.v) == _ref_alu8(a, 0, op)
        return

    for a in range(256):
        a_bits = bits_table[a]
        for b in range(256):
            out = alu8(a_bits, bits_table[b], op, adder_mode=adder_mode)  # type: ignore[arg-type]
            res = bits_to_int(out.result, signed=False)
            expected = _ref_alu8(a, b, op)
            actual = (res, out.flags.z, out.flags.c, out.flags.n, out.flags.v)
            assert actual == expected, f"Sai tại {adder_mode}/{op} ({a}, {b}): {actual} != {expected}"