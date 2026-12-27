from core.combinational.gates_ext import (
    decoder_2to4,
    decoder_3to8,
    decoder_4to16,
    gate_and,
    gate_mux2,
    gate_mux2_n,
    gate_or,
    gate_xor,
    inv,
)


def test_inv_truth_table() -> None:
    assert inv(0) == 1
    assert inv(1) == 0


def test_gate_and_truth_table() -> None:
    for a in (0, 1):
        for b in (0, 1):
            assert gate_and(a, b) == (a & b)


def test_gate_or_truth_table() -> None:
    for a in (0, 1):
        for b in (0, 1):
            assert gate_or(a, b) == (a | b)


def test_gate_xor_truth_table() -> None:
    for a in (0, 1):
        for b in (0, 1):
            assert gate_xor(a, b) == (a ^ b)


def test_mux2_truth_table() -> None:
    # Quy ước: sel = 0 chọn a, sel = 1 chọn b
    for sel in (0, 1):
        for a in (0, 1):
            for b in (0, 1):
                expected = b if sel == 1 else a
                assert gate_mux2(a, b, sel) == expected


def test_mux2_n() -> None:
    d0 = [1, 0, 1, 0, 0, 0, 1, 1]
    d1 = [0, 1, 0, 1, 1, 1, 0, 0]
    assert gate_mux2_n(d0, d1, 0) == d0
    assert gate_mux2_n(d0, d1, 1) == d1


def test_decoders() -> None:
    for val in range(4):
        a0, a1 = val & 1, (val >> 1) & 1
        assert decoder_2to4(a0, a1, enable=1) == [1 if i == val else 0 for i in range(4)]
        assert decoder_2to4(a0, a1, enable=0) == [0] * 4

    for val in range(8):
        a0, a1, a2 = val & 1, (val >> 1) & 1, (val >> 2) & 1
        assert decoder_3to8(a0, a1, a2, enable=1) == [1 if i == val else 0 for i in range(8)]

    for val in range(16):
        bits = [(val >> i) & 1 for i in range(4)]
        assert decoder_4to16(bits, enable=1) == [1 if i == val else 0 for i in range(16)]