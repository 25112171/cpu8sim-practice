from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from core.algorithms.encoding import bits_to_int, int_to_bits
from core.combinational.alu8 import AluOp, alu8
from core.combinational.gates_ext import gate_mux2_n
from core.isa import opcodes as op
from core.memory.ram import RAM8
from core.models.gates import Bit
from core.sequential.control_unit import ControlSignals, ControlUnit
from core.sequential.registers import ProgramCounter, Register8


def _to_bit(cond: bool) -> Bit:
    return 1 if cond else 0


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


class CPU8:
    """Bộ xử lý 8-bit thực thi qua ALU cổng NAND, thanh ghi và RAM8."""

    def __init__(
        self,
        ram: RAM8 | None = None,
        adder_mode: Literal["rca", "cla"] = "cla",
    ) -> None:
        self.pc = ProgramCounter(0)
        self.acc = Register8(0)
        self.ram = ram if ram is not None else RAM8()
        self.adder_mode = adder_mode
        self.control_unit = ControlUnit()
        self.z: Bit = 0
        self.c: Bit = 0
        self.n: Bit = 0
        self.v: Bit = 0
        self.halted = False
        self.cycles = 0
        self.last_opcode: int | None = None
        self.last_operand: int | None = None
        self.last_signals: ControlSignals | None = None

    def snapshot(self) -> CPUState:
        return CPUState(
            pc=self.pc.read(),
            acc=self.acc.read(),
            z=self.z,
            c=self.c,
            n=self.n,
            v=self.v,
            halted=self.halted,
            mem=tuple(self.ram.dump()),
        )

    def load_program(self, program: list[int], start_addr: int = 0) -> None:
        """Nạp danh sách byte chương trình vào RAM8 bắt đầu từ start_addr."""
        for i, byte in enumerate(program):
            self.ram.write((start_addr + i) & 0xFF, byte & 0xFF)

    def step(self) -> None:
        if self.halted:
            return

        cur_pc = self.pc.read()
        opcode = self.ram.read(cur_pc)
        if opcode not in op.VALID_OPCODES:
            raise ValueError(f"Opcode không hợp lệ: 0x{opcode:02X} tại PC={cur_pc}")

        operand = self.ram.read((cur_pc + 1) & 0xFF)
        next_pc = (cur_pc + 2) & 0xFF
        signals = self.control_unit.decode(opcode, flag_z=self.z, flag_c=self.c)
        self.last_opcode = opcode
        self.last_operand = operand
        self.last_signals = signals
        self.cycles += 1

        if signals.halt == 1:
            self.halted = True
            return

        if signals.mem_write == 1:
            self.ram.write(operand & 0xFF, self.acc.read())
        elif signals.alu_en == 1 and signals.alu_op is not None:
            a_bits = int_to_bits(self.acc.read(), 8)
            b_bits = int_to_bits(self.ram.read(operand & 0xFF), 8)
            alu_out = alu8(a_bits, b_bits, signals.alu_op, adder_mode=self.adder_mode)  # type: ignore[arg-type]

            self.acc.write(bits_to_int(alu_out.result, signed=False))
            self.z = alu_out.flags.z
            self.c = alu_out.flags.c
            self.n = alu_out.flags.n
            self.v = alu_out.flags.v
        elif signals.shift_left == 1:
            # Dịch trái 1 bit (LSB-first): bit 7 ra cờ C, bit 0 nhận 0
            a_bits = int_to_bits(self.acc.read(), 8)
            c_out = a_bits[7]
            zero: Bit = 0
            res_bits: list[Bit] = [zero] + a_bits[:7]
            res_val = bits_to_int(res_bits, signed=False)

            self.acc.write(res_val)
            self.z = _to_bit(res_val == 0)
            self.c = c_out
            self.n = res_bits[7]
            self.v = 0
        elif signals.shift_right == 1:
            # Dịch phải 1 bit (LSB-first): bit 0 ra cờ C, bit 7 nhận 0
            a_bits = int_to_bits(self.acc.read(), 8)
            c_out = a_bits[0]
            zero_r: Bit = 0
            res_bits_r: list[Bit] = a_bits[1:] + [zero_r]
            res_val = bits_to_int(res_bits_r, signed=False)

            self.acc.write(res_val)
            self.z = _to_bit(res_val == 0)
            self.c = c_out
            self.n = res_bits_r[7]
            self.v = 0
        elif signals.reg_write == 1:
            # LDI (use_imm == 1) hoặc LDA (mem_read == 1) chọn nguồn qua MUX 8-bit
            mem_val = self.ram.read(operand & 0xFF) if signals.mem_read == 1 else 0
            selected_bits = gate_mux2_n(
                int_to_bits(mem_val, 8),
                int_to_bits(operand & 0xFF, 8),
                signals.use_imm,
            )
            val = bits_to_int(selected_bits, signed=False)
            self.acc.write(val)
            if signals.use_imm == 0:
                self.z = _to_bit(val == 0)
                self.n = _to_bit((val & 0x80) != 0)

        # Cập nhật PC qua MUX 8-bit (pc_load ? operand : next_pc)
        pc_bits = gate_mux2_n(int_to_bits(next_pc, 8), int_to_bits(operand & 0xFF, 8), signals.pc_load)
        self.pc.write(bits_to_int(pc_bits, signed=False))

    def run(self, max_cycles: int = 100) -> CPUState:
        """Chạy tối đa max_cycles chu kỳ hoặc đến khi gặp HLT."""
        for _ in range(max_cycles):
            if self.halted:
                break
            self.step()
        return self.snapshot()