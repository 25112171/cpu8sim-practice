from __future__ import annotations

from dataclasses import dataclass

from core.isa import opcodes as op


@dataclass(frozen=True)
class CPUState:
    pc: int
    acc: int
    z: int
    c: int
    n: int
    v: int
    halted: bool
    mem: tuple[int, ...]


def _alu_add_sub(a: int, b: int, sub: bool = False) -> tuple[int, int, int, int, int]:
    """Mô phỏng chính xác số học bù 2 8-bit:
    - ADD: a + b + 0
    - SUB: a + (~b & 0xFF) + 1
    Trả về tuple (res, z, c, n, v).
    """
    a &= 0xFF
    b &= 0xFF
    b_eff = (~b) & 0xFF if sub else b
    cin = 1 if sub else 0

    total = a + b_eff + cin
    res = total & 0xFF

    z = 1 if res == 0 else 0
    c = 1 if total > 0xFF else 0
    n = (res >> 7) & 1
    v = 1 if ((~(a ^ b_eff) & (a ^ res)) & 0x80) != 0 else 0

    return res, z, c, n, v


def step_isa(state: CPUState) -> CPUState:
    """Thực thi đúng 1 chu kỳ Fetch - Decode - Execute theo ngữ nghĩa ISA."""
    if state.halted:
        return state

    cur_pc = state.pc & 0xFF
    opcode = state.mem[cur_pc]
    if opcode not in op.VALID_OPCODES:
        raise ValueError(f"Opcode không hợp lệ: 0x{opcode:02X} tại PC={cur_pc}")

    operand = state.mem[(cur_pc + 1) & 0xFF]
    next_pc = (cur_pc + 2) & 0xFF

    pc, acc = cur_pc, state.acc
    z, c, n, v = state.z, state.c, state.n, state.v
    halted = state.halted
    mem = state.mem

    if opcode == op.NOP:
        pc = next_pc
    elif opcode == op.LDI:
        acc = operand & 0xFF
        pc = next_pc
    elif opcode == op.LDA:
        acc = mem[operand & 0xFF]
        z = 1 if acc == 0 else 0
        n = (acc >> 7) & 1
        pc = next_pc
    elif opcode == op.STA:
        mem_list = list(mem)
        mem_list[operand & 0xFF] = acc & 0xFF
        mem = tuple(mem_list)
        pc = next_pc
    elif opcode == op.ADD or opcode == op.SUB:
        val = mem[operand & 0xFF]
        acc, z, c, n, v = _alu_add_sub(acc, val, sub=(opcode == op.SUB))
        pc = next_pc
    elif opcode == op.AND:
        val = mem[operand & 0xFF]
        acc = (acc & val) & 0xFF
        z = 1 if acc == 0 else 0
        n = (acc >> 7) & 1
        c = 0
        v = 0
        pc = next_pc
    elif opcode == op.SHL:
        c = (acc >> 7) & 1
        acc = (acc << 1) & 0xFF
        z = 1 if acc == 0 else 0
        n = (acc >> 7) & 1
        v = 0
        pc = next_pc
    elif opcode == op.SHR:
        c = acc & 1
        acc = (acc >> 1) & 0xFF
        z = 1 if acc == 0 else 0
        n = (acc >> 7) & 1
        v = 0
        pc = next_pc
    elif opcode == op.JMP:
        pc = operand & 0xFF
    elif opcode == op.JZ:
        pc = (operand & 0xFF) if z == 1 else next_pc
    elif opcode == op.JC:
        pc = (operand & 0xFF) if c == 1 else next_pc
    elif opcode == op.HLT:
        halted = True

    return CPUState(
        pc=pc,
        acc=acc,
        z=z,
        c=c,
        n=n,
        v=v,
        halted=halted,
        mem=mem,
    )


def run_isa(
    program: list[int],
    max_cycles: int = 100,
    init_mem: dict[int, int] | None = None,
) -> CPUState:
    """Nạp chương trình (từ địa chỉ 0) và chạy tối đa max_cycles chu kỳ."""
    mem = [0] * 256
    for i, byte in enumerate(program):
        if i >= 256:
            break
        mem[i] = byte & 0xFF
    if init_mem:
        for addr, val in init_mem.items():
            mem[addr & 0xFF] = val & 0xFF

    state = CPUState(pc=0, acc=0, z=0, c=0, n=0, v=0, halted=False, mem=tuple(mem))
    for _ in range(max_cycles):
        if state.halted:
            break
        state = step_isa(state)
    return state