from core.models.gates import Bit, _validate_bit


def int_to_bits(value: int, width: int = 8) -> list[Bit]:
    """Chuyển số nguyên sang danh sách bit (LSB-first) với độ dài width.

    Ví dụ (width=8): 5 -> [1, 0, 1, 0, 0, 0, 0, 0]
    Hỗ trợ cả số âm theo biểu diễn bù 2 modulo 2^width.
    """
    if width <= 0:
        raise ValueError(f"width phải dương, nhận được: {width}")
    masked = value & ((1 << width) - 1)
    return [((masked >> i) & 1) for i in range(width)]  # type: ignore[misc]


def bits_to_int(bits: list[Bit], signed: bool = False) -> int:
    """Chuyển danh sách bit (LSB-first) sang số nguyên.

    - signed=False: số nguyên không dấu trong [0, 2^n - 1]
    - signed=True : số nguyên có dấu bù 2 trong [-2^(n-1), 2^(n-1) - 1]
    """
    n = len(bits)
    val = 0
    for i, b in enumerate(bits):
        val |= _validate_bit(b, f"bits[{i}]") << i
    if signed and n > 0 and (val & (1 << (n - 1))):
        val -= 1 << n
    return val


def twos_complement_neg(bits: list[Bit]) -> list[Bit]:
    """Đảo dấu số bù 2 (~b + 1) ở mức bit, giữ nguyên độ dài."""
    n = len(bits)
    val = bits_to_int(bits, signed=False)
    return int_to_bits(-val, width=n)