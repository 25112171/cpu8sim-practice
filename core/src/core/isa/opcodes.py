from __future__ import annotations
NOP = 0x00
LDI = 0x01
ADD = 0x02
SUB = 0x03
JMP = 0x04
JZ = 0x05
HLT = 0xFF
VALID_OPCODES = {NOP, LDI, ADD, SUB, JMP, JZ, HLT}