from __future__ import annotations

from core.isa import opcodes as op
from core.sequential.control_unit import ControlUnit


def test_control_unit_decode_opcodes() -> None:
    cu = ControlUnit()

    s_nop = cu.decode(op.NOP)
    assert (s_nop.reg_write, s_nop.mem_write, s_nop.pc_load, s_nop.halt) == (0, 0, 0, 0)

    s_ldi = cu.decode(op.LDI)
    assert (s_ldi.reg_write, s_ldi.use_imm, s_ldi.mem_read) == (1, 1, 0)

    s_lda = cu.decode(op.LDA)
    assert (s_lda.reg_write, s_lda.use_imm, s_lda.mem_read) == (1, 0, 1)

    s_sta = cu.decode(op.STA)
    assert (s_sta.mem_write, s_sta.reg_write) == (1, 0)

    s_add = cu.decode(op.ADD)
    assert (s_add.alu_en, s_add.alu_op, s_add.reg_write, s_add.mem_read) == (1, "ADD", 1, 1)

    s_sub = cu.decode(op.SUB)
    assert (s_sub.alu_en, s_sub.alu_op, s_sub.reg_write) == (1, "SUB", 1)

    s_and = cu.decode(op.AND)
    assert (s_and.alu_en, s_and.alu_op, s_and.reg_write) == (1, "AND", 1)

    assert cu.decode(op.SHL).shift_left == 1
    assert cu.decode(op.SHR).shift_right == 1
    assert cu.decode(op.JMP).pc_load == 1
    assert cu.decode(op.JZ, flag_z=0).pc_load == 0
    assert cu.decode(op.JZ, flag_z=1).pc_load == 1
    assert cu.decode(op.JC, flag_c=0).pc_load == 0
    assert cu.decode(op.JC, flag_c=1).pc_load == 1
    assert cu.decode(op.HLT).halt == 1
