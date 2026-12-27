from typing import Sequence

from core.models.gates import Bit, nand

def inv(a: int) -> Bit:
    return nand(a, a)

def gate_and(a: int, b: int) -> Bit:
    return inv(nand(a, b))

def gate_or(a: int, b: int) -> Bit:
    return nand(inv(a), inv(b))

def gate_xor(a: int, b: int) -> Bit:
    t = nand(a, b)
    return nand(nand(a, t), nand(b, t))

def gate_mux2(d0: int, d1: int, sel: int) -> Bit:
    return gate_or(gate_and(d0, inv(sel)), gate_and(d1, sel))


def gate_mux2_n(d0: Sequence[int], d1: Sequence[int], sel: int) -> list[Bit]:
    """Bộ dồn kênh 2-1 n-bit ghép từ n cổng gate_mux2."""
    if len(d0) != len(d1):
        raise ValueError(f"Độ dài d0 ({len(d0)}) và d1 ({len(d1)}) phải bằng nhau")
    return [gate_mux2(a, b, sel) for a, b in zip(d0, d1)]


def decoder_2to4(a0: int, a1: int, enable: int = 1) -> list[Bit]:
    """Bộ giải mã 2-sang-4 (LSB-first: a0 là bit thấp, a1 là bit cao)."""
    na0, na1 = inv(a0), inv(a1)
    raw = [
        gate_and(na1, na0),
        gate_and(na1, a0),
        gate_and(a1, na0),
        gate_and(a1, a0),
    ]
    return [gate_and(out, enable) for out in raw]


def decoder_3to8(a0: int, a1: int, a2: int, enable: int = 1) -> list[Bit]:
    """Bộ giải mã 3-sang-8 ghép từ hai bộ giải mã 2-sang-4."""
    low_en = gate_and(enable, inv(a2))
    high_en = gate_and(enable, a2)
    return decoder_2to4(a0, a1, low_en) + decoder_2to4(a0, a1, high_en)


def decoder_4to16(bits: Sequence[int], enable: int = 1) -> list[Bit]:
    """Bộ giải mã 4-sang-16 (bits[0] là LSB) ghép từ hai bộ giải mã 3-sang-8."""
    if len(bits) != 4:
        raise ValueError(f"Cần đúng 4 bit cho decoder_4to16, nhận được {len(bits)}")
    low_en = gate_and(enable, inv(bits[3]))
    high_en = gate_and(enable, bits[3])
    return (
        decoder_3to8(bits[0], bits[1], bits[2], low_en)
        + decoder_3to8(bits[0], bits[1], bits[2], high_en)
    )