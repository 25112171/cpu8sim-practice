from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from core.algorithms.encoding import bits_to_int, int_to_bits
from core.combinational.alu8 import alu8
from core.isa import opcodes as op
from core.memory.ram import RAM8
from core.sequential.registers import ProgramCounter, Register8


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
        self.z = 0
        self.c = 0
        self.n = 0
        self.v = 0
        self.halted = False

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

        if opcode == op.NOP:
            self.pc.write(next_pc)
        elif opcode == op.LDI:
            self.acc.write(operand & 0xFF)
            self.pc.write(next_pc)
        elif opcode == op.LDA:
            val = self.ram.read(operand & 0xFF)
            self.acc.write(val)
            self.z = 1 if val == 0 else 0
            self.n = (val >> 7) & 1
            self.pc.write(next_pc)
        elif opcode == op.STA:
            self.ram.write(operand & 0xFF, self.acc.read())
            self.pc.write(next_pc)
        elif opcode == op.ADD or opcode == op.SUB:
            alu_op = "ADD" if opcode == op.ADD else "SUB"
            a_bits = int_to_bits(self.acc.read(), 8)
            b_bits = int_to_bits(self.ram.read(operand & 0xFF), 8)
            alu_out = alu8(a_bits, b_bits, alu_op, adder_mode=self.adder_mode)

            self.acc.write(bits_to_int(alu_out.result, signed=False))
            self.z = alu_out.flags.z
            self.c = alu_out.flags.c
            self.n = alu_out.flags.n
            self.v = alu_out.flags.v
            self.pc.write(next_pc)
        elif opcode == op.AND:
            a_bits = int_to_bits(self.acc.read(), 8)
            b_bits = int_to_bits(self.ram.read(operand & 0xFF), 8)
            alu_out = alu8(a_bits, b_bits, "AND", adder_mode=self.adder_mode)

            self.acc.write(bits_to_int(alu_out.result, signed=False))
            self.z = alu_out.flags.z
            self.c = alu_out.flags.c
            self.n = alu_out.flags.n
            self.v = alu_out.flags.v
            self.pc.write(next_pc)
        elif opcode == op.SHL:
            # Dịch trái 1 bit (LSB-first): bit 7 ra cờ C, bit 0 nhận 0
            a_bits = int_to_bits(self.acc.read(), 8)
            c_out = a_bits[7]
            res_bits = [0] + a_bits[:7]
            res_val = bits_to_int(res_bits, signed=False)

            self.acc.write(res_val)
            self.z = 1 if res_val == 0 else 0
            self.c = c_out
            self.n = res_bits[7]
            self.v = 0
            self.pc.write(next_pc)
        elif opcode == op.SHR:
            # Dịch phải 1 bit (LSB-first): bit 0 ra cờ C, bit 7 nhận 0
            a_bits = int_to_bits(self.acc.read(), 8)
            c_out = a_bits[0]
            res_bits = a_bits[1:] + [0]
            res_val = bits_to_int(res_bits, signed=False)

            self.acc.write(res_val)
            self.z = 1 if res_val == 0 else 0
            self.c = c_out
            self.n = res_bits[7]
            self.v = 0
            self.pc.write(next_pc)
        elif opcode == op.JMP:
            self.pc.write(operand & 0xFF)
        elif opcode == op.JZ:
            target = (operand & 0xFF) if self.z == 1 else next_pc
            self.pc.write(target)
        elif opcode == op.JC:
            target = (operand & 0xFF) if self.c == 1 else next_pc
            self.pc.write(target)
        elif opcode == op.HLT:
            self.halted = True

    def run(self, max_cycles: int = 100) -> CPUState:
        """Chạy tối đa max_cycles chu kỳ hoặc đến khi gặp HLT."""
        for _ in range(max_cycles):
            if self.halted:
                break
            self.step()
        return self.snapshot()