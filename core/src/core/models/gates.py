from typing import Literal

Bit = Literal[0, 1]

def _validate_bit(value: int, name: str) -> Bit:
    if value not in (0, 1) or isinstance(value, bool):
        raise ValueError(f"{name} phải là bit 0 hoặc 1, nhận được: {value!r}")
    return value  # type: ignore[return-value]


def nand(a: int, b: int) -> Bit:
    bit_a = _validate_bit(a, "a")
    bit_b = _validate_bit(b, "b")
    return 0 if (bit_a == 1 and bit_b == 1) else 1