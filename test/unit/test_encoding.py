from __future__ import annotations

import pytest

from core.algorithms.encoding import bits_to_int, int_to_bits, twos_complement_neg


def test_encoding_roundtrip() -> None:
    for val in (0, 1, 5, 127, 128, 255):
        bits = int_to_bits(val, 8)
        assert len(bits) == 8
        assert bits_to_int(bits, signed=False) == val

    assert bits_to_int(int_to_bits(-1, 8), signed=True) == -1
    assert bits_to_int(int_to_bits(-128, 8), signed=True) == -128
    assert bits_to_int(twos_complement_neg(int_to_bits(5, 8)), signed=True) == -5


def test_encoding_invalid_width() -> None:
    with pytest.raises(ValueError):
        int_to_bits(1, width=0)
