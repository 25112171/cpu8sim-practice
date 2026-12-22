from core.models.gates import Bit, nand

def inv(a: int) -> Bit:
    return nand(a, a)

def gate_and(a: int, b: int) -> Bit:
    return inv(nand(a, b))

def gate_or(a: int, b: int) -> Bit:
    return nand(inv(a), inv(b))

def gate_xor(a: int, b: int) -> Bit:
    t = nand(a, b)
    return nand(nand(a, t), nand(b, t))

def gate_mux2(d0: int, d1: int, sel: int) -> Bit:
    return gate_or(gate_and(d0, inv(sel)), gate_and(d1, sel))