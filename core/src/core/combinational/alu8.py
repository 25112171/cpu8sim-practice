from dataclasses import dataclass
from typing import Literal
from core.models.gates import Bit
from core.combinational.gates_ext import gate_and, gate_or, gate_xor, inv
from core.combinational.adders import Bits8, carry_lookahead_adder_8, ripple_carry_adder_8

AluOp = Literal["ADD", "SUB", "AND", "OR", "XOR", "NOT"]

@dataclass(frozen=True)
class AluFlags:
    z: Bit; c: Bit; n: Bit; v: Bit

@dataclass(frozen=True)
class AluResult:
    result: Bits8
    flags: AluFlags

def _is_zero(bits: Bits8) -> Bit:
    acc: Bit = 0
    for b in bits:
        acc = gate_or(acc, b)
    return inv(acc)

def alu8(a: Bits8, b: Bits8, op: AluOp, adder_mode: Literal["rca", "cla"] = "cla") -> AluResult:
    adder = carry_lookahead_adder_8 if adder_mode == "cla" else ripple_carry_adder_8
    c_flag: Bit = 0; v_flag: Bit = 0
    if op == "ADD":
        res, c_flag, c7 = adder(a, b, 0)
        v_flag = gate_xor(c7, c_flag)
    elif op == "SUB":
        res, c_flag, c7 = adder(a, [inv(bit) for bit in b], 1)
        v_flag = gate_xor(c7, c_flag)
    elif op == "AND":
        res = [gate_and(a[i], b[i]) for i in range(8)]
    elif op == "OR":
        res = [gate_or(a[i], b[i]) for i in range(8)]
    elif op == "XOR":
        res = [gate_xor(a[i], b[i]) for i in range(8)]
    elif op == "NOT":
        res = [inv(a[i]) for i in range(8)]
    else:
        raise ValueError(f"Phép toán ALU không hợp lệ: {op}")
    return AluResult(result=res, flags=AluFlags(z=_is_zero(res), c=c_flag, n=res[7], v=v_flag))