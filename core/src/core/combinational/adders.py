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

def ripple_carry_adder_n(a: List[Bit], b: List[Bit], cin: Bit = 0) -> Tuple[List[Bit], Bit, Bit]:
    """Bộ cộng gợn sóng n-bit (RCA) có độ sâu mạch Θ(n)."""
    n = len(a)
    if n == 0 or len(b) != n:
        raise ValueError(f"Cần hai toán hạng cùng độ dài >= 1, nhận được {len(a)} và {len(b)}")
    res: List[Bit] = []
    carry: Bit = cin
    c_prev: Bit = 0
    for i in range(n):
        if i == n - 1:
            c_prev = carry
        s, carry = full_adder(a[i], b[i], carry)
        res.append(s)
    return res, carry, c_prev


def ripple_carry_adder_8(a: Bits8, b: Bits8, cin: Bit = 0) -> Tuple[Bits8, Bit, Bit]:
    return ripple_carry_adder_n(a, b, cin)


def carry_lookahead_adder_n(a: List[Bit], b: List[Bit], cin: Bit = 0) -> Tuple[List[Bit], Bit, Bit]:
    """Bộ cộng nhìn trước số nhớ dạng cây tiền tố song song Kogge-Stone n-bit.

    Độ sâu mạch tính số nhớ và tổng là Θ(log n).
    """
    n = len(a)
    if n == 0 or len(b) != n:
        raise ValueError(f"Cần hai toán hạng cùng độ dài >= 1, nhận được {len(a)} và {len(b)}")

    p: List[Bit] = [gate_xor(a[i], b[i]) for i in range(n)]
    g: List[Bit] = [gate_and(a[i], b[i]) for i in range(n)]

    # Cây tiền tố song song (Kogge-Stone): ceil(log2(n)) tầng
    group_p: List[Bit] = list(p)
    group_g: List[Bit] = list(g)
    step = 1
    while step < n:
        next_p = list(group_p)
        next_g = list(group_g)
        for i in range(step, n):
            next_g[i] = gate_or(group_g[i], gate_and(group_p[i], group_g[i - step]))
            next_p[i] = gate_and(group_p[i], group_p[i - step])
        group_p = next_p
        group_g = next_g
        step <<= 1

    # Tính carry tại mỗi vị trí từ (group_g, group_p) và cin
    c: List[Bit] = [cin]
    for i in range(n):
        c.append(gate_or(group_g[i], gate_and(group_p[i], cin)))

    res: List[Bit] = [gate_xor(p[i], c[i]) for i in range(n)]
    return res, c[n], c[n - 1]


def carry_lookahead_adder_8(a: Bits8, b: Bits8, cin: Bit = 0) -> Tuple[Bits8, Bit, Bit]:
    return carry_lookahead_adder_n(a, b, cin)