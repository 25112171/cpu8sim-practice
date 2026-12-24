from __future__ import annotations
from dataclasses import astuple

import math

import pytest

from core.isa.assembler import assemble
from core.isa.cpu import CPU8
from core.isa.isa_sim import run_isa
from core.isa.programs import FIBONACCI_ASM, GCD_ASM, MUL_SHIFT_ADD_ASM


def _run_both(asm: str, init_mem: dict[int, int], adder_mode: str, max_cycles: int = 300) -> int:
    code = assemble(asm)
    isa_state = run_isa(code, max_cycles=max_cycles, init_mem=init_mem)

    cpu = CPU8(adder_mode=adder_mode)  # type: ignore[arg-type]
    cpu.load_program(code, start_addr=0)
    for addr, val in init_mem.items():
        cpu.ram.write(addr, val)
    gate_state = cpu.run(max_cycles=max_cycles)

    assert isa_state.halted and gate_state.halted
    assert astuple(isa_state) == astuple(gate_state)
    return gate_state.acc


@pytest.mark.parametrize("adder_mode", ["cla", "rca"])
@pytest.mark.parametrize("n,expected", [(0, 0), (1, 1), (2, 1), (5, 5), (7, 13), (10, 55)])
def test_fibonacci(adder_mode: str, n: int, expected: int) -> None:
    result = _run_both(FIBONACCI_ASM, {0x83: n}, adder_mode)
    assert result == expected


@pytest.mark.parametrize("adder_mode", ["cla", "rca"])
@pytest.mark.parametrize("a,b", [(48, 18), (100, 25), (17, 13), (0, 9), (12, 0), (252, 105)])
def test_gcd_euclid(adder_mode: str, a: int, b: int) -> None:
    result = _run_both(GCD_ASM, {0x80: a, 0x81: b}, adder_mode, max_cycles=500)
    assert result == math.gcd(a, b)


@pytest.mark.parametrize("adder_mode", ["cla", "rca"])
@pytest.mark.parametrize("a,b", [(0, 5), (7, 0), (6, 7), (12, 11), (15, 15), (3, 40)])
def test_mul_shift_and_add(adder_mode: str, a: int, b: int) -> None:
    result = _run_both(MUL_SHIFT_ADD_ASM, {0x80: a, 0x81: b}, adder_mode, max_cycles=300)
    assert result == (a * b) & 0xFF