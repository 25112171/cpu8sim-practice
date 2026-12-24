from __future__ import annotations
from gc import enable
from turtle import reset
from core.models.gates import Bit, _validate_bit
class DFlipFlop:
    def __init__(self, initial: Bit = 0) -> None:
        self._q: Bit = _validate_bit(initial, "initial")
    @property
    def q(self) -> Bit:
        return self._q
    def tick(self, d: Bit, enable: Bit = 1, reset: Bit = 0) -> Bit:
        _validate_bit(d, "d")
        _validate_bit(enable, "enable")
        _validate_bit(reset, "reset")
        if reset == 1:
            self._q = 0
        elif enable == 1:
            self._q = d
        return self._q