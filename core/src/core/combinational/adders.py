from typing import List, Tuple
from core.models.gates import Bit
from core.combinational.gates_ext import gate_and, gate_or, gate_xor

Bits8 = List[Bit]

def int_to_bits8(n: int) -> Bits8:
    if not (0 <= n <= 255):
        raise ValueError(f"Giá trị phải nằm trong [0, 255], nhận được: {n}")
    return [(n >> i) & 1 for i in range(8)]  # type: ignore[misc]

def bits8_to_int(bits: Bits8) -> int:
    if len(bits) != 8:
        raise ValueError(f"Cần đúng 8 bit, nhận được: {len(bits)}")
    return sum((b << i) for i, b in enumerate(bits))

def half_adder(a: Bit, b: Bit) -> Tuple[Bit, Bit]:
    return gate_xor(a, b), gate_and(a, b)

def full_adder(a: Bit, b: Bit, cin: Bit) -> Tuple[Bit, Bit]:
    s1, c1 = half_adder(a, b)
    s2, c2 = half_adder(s1, cin)
    return s2, gate_or(c1, c2)

def ripple_carry_adder_8(a: Bits8, b: Bits8, cin: Bit = 0) -> Tuple[Bits8, Bit, Bit]:
    res: Bits8 = []
    carry: Bit = cin
    c7: Bit = 0
    for i in range(8):
        if i == 7:
            c7 = carry
        s, carry = full_adder(a[i], b[i], carry)
        res.append(s)
    return res, carry, c7

def carry_lookahead_adder_8(a: Bits8, b: Bits8, cin: Bit = 0) -> Tuple[Bits8, Bit, Bit]:
    p: List[Bit] = [gate_xor(a[i], b[i]) for i in range(8)]
    g: List[Bit] = [gate_and(a[i], b[i]) for i in range(8)]
    c: List[Bit] = [cin]
    for i in range(8):
        c.append(gate_or(g[i], gate_and(p[i], c[i])))
    res: Bits8 = [gate_xor(p[i], c[i]) for i in range(8)]
    return res, c[8], c[7]