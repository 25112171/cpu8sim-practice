from __future__ import annotations
from faulthandler import enable
from turtle import reset
from core.algorithms.encoding import bits_to_int, int_to_bits
from core.models.gates import Bit
from core.sequential.flip_flops import DFlipFlop
class Register8:
    def __init__(self, initial: int = 0) -> None:
        bits = int_to_bits(initial)
        self._cells = [DFlipFlop(b) for b in bits]

    def read(self) -> int:
        return bits_to_int([cell.q for cell in self._cells])
    
    def read_bits(self) -> list[Bit]:
        return [cell.q for cell in self._cells]
    
    def write(self, value: int, enable: Bit = 1, reset: Bit = 0) -> int:
        bits = int_to_bits(value)
        for cell, b in zip(self._cells, bits):
            cell.tick(b, enable=enable, reset=reset)
        return self.read()

class ProgramCounter(Register8):
    def step(self, load: Bit = 0, target: int = 0, reset: Bit = 0) -> int:
        if reset == 1:
            return self.write(0, reset=1)
        if load == 1:
            return self.write(target, enable=1)
        return self.write((self.read() + 1) & 0xFF, enable=1)