from core.combinational.gates_ext import (
    gate_and,
    gate_or,
    gate_xor,
    inv,
    gate_mux2,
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