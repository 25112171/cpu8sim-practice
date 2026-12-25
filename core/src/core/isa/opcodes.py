from __future__ import annotations

NOP = 0x00
LDI = 0x01
ADD = 0x02
SUB = 0x03
JMP = 0x04
JZ = 0x05
LDA = 0x06  # Nạp ACC <- RAM[addr]
STA = 0x07  # Lưu RAM[addr] <- ACC
SHL = 0x08  # Dịch trái logic 1 bit: C <- bit 7, ACC <- (ACC << 1) & 0xFF
SHR = 0x09  # Dịch phải logic 1 bit: C <- bit 0, ACC <- ACC >> 1
JC = 0x0A   # Nhảy tới addr nếu cờ nhớ/mượn C == 1
AND = 0x0B  # ACC <- ACC & RAM[addr], cập nhật cờ Z, N (C = 0, V = 0)
HLT = 0xFF

VALID_OPCODES = {NOP, LDI, ADD, SUB, JMP, JZ, LDA, STA, SHL, SHR, JC, AND, HLT}

OPCODE_NAMES: dict[int, str] = {
    NOP: "NOP",
    LDI: "LDI",
    ADD: "ADD",
    SUB: "SUB",
    JMP: "JMP",
    JZ: "JZ",
    LDA: "LDA",
    STA: "STA",
    SHL: "SHL",
    SHR: "SHR",
    JC: "JC",
    AND: "AND",
    HLT: "HLT",
}