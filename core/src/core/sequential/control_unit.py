from __future__ import annotations

from dataclasses import dataclass

from core.algorithms.encoding import int_to_bits
from core.combinational.gates_ext import decoder_4to16, gate_and, gate_or, inv
from core.models.gates import Bit


@dataclass(frozen=True)
class ControlSignals:
    """Tín hiệu điều khiển sinh ra từ bộ giải mã lệnh mức cổng."""

    opcode: int
    reg_write: Bit
    mem_write: Bit
    mem_read: Bit
    use_imm: Bit
    alu_en: Bit
    alu_op: str | None
    shift_left: Bit
    shift_right: Bit
    pc_load: Bit
    halt: Bit


class ControlUnit:
    """Đơn vị điều khiển (Control Unit) giải mã opcode 8-bit bằng bộ giải mã 4-16 mức cổng."""

    def decode(self, opcode: int, flag_z: Bit = 0, flag_c: Bit = 0) -> ControlSignals:
        bits = int_to_bits(opcode & 0xFF, 8)
        # Kiểm tra 4 bit cao == 0000 (opcode 0x00..0x0F) và == 1111 (HLT = 0xFF)
        upper_zero = gate_and(
            gate_and(inv(bits[4]), inv(bits[5])),
            gate_and(inv(bits[6]), inv(bits[7])),
        )
        upper_ones = gate_and(
            gate_and(bits[4], bits[5]),
            gate_and(bits[6], bits[7]),
        )
        lower_ones = gate_and(
            gate_and(bits[0], bits[1]),
            gate_and(bits[2], bits[3]),
        )

        # Bộ giải mã 4-sang-16 mức cổng cho 16 opcode chuẩn (0x00..0x0F)
        d = decoder_4to16(bits[:4], enable=upper_zero)
        is_hlt: Bit = gate_and(upper_ones, lower_ones)

        # d[0]=NOP, d[1]=LDI, d[2]=ADD, d[3]=SUB, d[4]=JMP, d[5]=JZ,
        # d[6]=LDA, d[7]=STA, d[8]=SHL, d[9]=SHR, d[10]=JC, d[11]=AND
        alu_en: Bit = gate_or(gate_or(d[2], d[3]), d[11])
        mem_read: Bit = gate_or(d[6], alu_en)
        mem_write: Bit = d[7]
        use_imm: Bit = d[1]
        shift_left: Bit = d[8]
        shift_right: Bit = d[9]

        reg_write: Bit = gate_or(
            gate_or(d[1], d[6]),
            gate_or(alu_en, gate_or(shift_left, shift_right)),
        )
        pc_load: Bit = gate_or(
            d[4],
            gate_or(gate_and(d[5], flag_z), gate_and(d[10], flag_c)),
        )

        alu_op: str | None = None
        if d[2] == 1:
            alu_op = "ADD"
        elif d[3] == 1:
            alu_op = "SUB"
        elif d[11] == 1:
            alu_op = "AND"

        return ControlSignals(
            opcode=opcode & 0xFF,
            reg_write=reg_write,
            mem_write=mem_write,
            mem_read=mem_read,
            use_imm=use_imm,
            alu_en=alu_en,
            alu_op=alu_op,
            shift_left=shift_left,
            shift_right=shift_right,
            pc_load=pc_load,
            halt=is_hlt,
        )
