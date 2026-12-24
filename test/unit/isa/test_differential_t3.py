from __future__ import annotations

import random

import pytest

from core.isa import opcodes as op
from core.isa.cpu import CPU8
from core.isa.isa_sim import CPUState as ISACPUState
from core.isa.isa_sim import step_isa

# Vùng dữ liệu ngẫu nhiên đặt ở nửa sau RAM (0x80..0xFF) để không đè lên chương trình
DATA_START = 0x80
DATA_END = 0xFF
MAX_INSTRUCTIONS = 12
MAX_CYCLES = 40
NUM_PROGRAMS = 10_000


def _generate_random_program(rng: random.Random) -> tuple[list[int], dict[int, int]]:
    """Sinh ngẫu nhiên 1 chương trình 2-byte/lệnh và vùng nhớ dữ liệu ban đầu."""
    num_inst = rng.randint(2, MAX_INSTRUCTIONS)
    program: list[int] = []

    # Danh sách các địa chỉ bắt đầu lệnh hợp lệ (0, 2, 4, ..., 2*num_inst)
    valid_targets = [i * 2 for i in range(num_inst + 1)]

    for _ in range(num_inst):
        opcode = rng.choice([op.NOP, op.LDI, op.ADD, op.SUB, op.JMP, op.JZ])
        if opcode == op.NOP:
            operand = 0x00
        elif opcode == op.LDI:
            operand = rng.randint(0, 0xFF)
        elif opcode in (op.ADD, op.SUB):
            operand = rng.randint(DATA_START, DATA_END)
        elif opcode in (op.JMP, op.JZ):
            # Chỉ nhảy tới biên lệnh hợp lệ để tránh giải mã nhầm byte operand thành opcode
            operand = rng.choice(valid_targets)
        else:
            operand = 0x00

        program.extend([opcode, operand])

    # Kết thúc bằng HLT
    program.extend([op.HLT, 0x00])

    # Khởi tạo dữ liệu ngẫu nhiên cho các ô nhớ 0x80..0xFF
    init_mem = {addr: rng.randint(0, 0xFF) for addr in range(DATA_START, DATA_END + 1)}
    return program, init_mem


def _assert_states_match(
    isa_state: ISACPUState,
    gate_cpu: CPU8,
    prog_idx: int,
    cycle: int,
    program: list[int],
) -> None:
    gate_state = gate_cpu.snapshot()
    mismatches: list[str] = []

    for field_name in ("pc", "acc", "z", "c", "n", "v", "halted", "mem"):
        isa_val = getattr(isa_state, field_name)
        gate_val = getattr(gate_state, field_name)
        if isa_val != gate_val:
            if field_name == "mem":
                mismatches.append("mem: khác nội dung RAM8")
            else:
                mismatches.append(f"{field_name}: ISA={isa_val} != GATE={gate_val}")

    if mismatches:
        prog_hex = " ".join(f"{b:02X}" for b in program)
        raise AssertionError(
            f"Lệch trạng thái tại chương trình #{prog_idx}, chu kỳ {cycle}!\n"
            f"Chi tiết: {', '.join(mismatches)}\n"
            f"Program: {prog_hex}"
        )


@pytest.mark.parametrize("adder_mode", ["cla", "rca"])
def test_differential_10000_random_programs(adder_mode: str) -> None:
    """So sánh từng chu kỳ (lock-step) giữa ISA và Gate-level trên 10^4 chương trình."""
    rng = random.Random(2026)  # Cố định seed để tái lập kết quả khi cần gỡ lỗi

    for prog_idx in range(NUM_PROGRAMS):
        program, init_mem = _generate_random_program(rng)

        # Khởi tạo RAM chung cho cả ISA và Gate-level
        mem = [0] * 256
        for i, byte in enumerate(program):
            mem[i] = byte & 0xFF
        for addr, val in init_mem.items():
            mem[addr] = val & 0xFF

        isa_state = ISACPUState(
            pc=0, acc=0, z=0, c=0, n=0, v=0, halted=False, mem=tuple(mem)
        )

        gate_cpu = CPU8(adder_mode=adder_mode)  # type: ignore[arg-type]
        for addr, val in enumerate(mem):
            gate_cpu.ram.write(addr, val)

        # Chạy lock-step và đối chiếu ngay sau TỪNG chu kỳ
        for cycle in range(1, MAX_CYCLES + 1):
            isa_state = step_isa(isa_state)
            gate_cpu.step()

            _assert_states_match(isa_state, gate_cpu, prog_idx, cycle, program)

            if isa_state.halted and gate_cpu.halted:
                break