from __future__ import annotations
from core.combinational.gates_ext import gate_and, gate_mux2, inv
from core.models.gates import Bit, _validate_bit


class DFlipFlop:
    """Phần tử nhớ D Flip-Flop 1-bit với logic chọn trạng thái xây từ cổng NAND."""

    def __init__(self, initial: Bit = 0) -> None:
        self._q: Bit = _validate_bit(initial, "initial")

    @property
    def q(self) -> Bit:
        return self._q

    def tick(self, d: Bit, enable: Bit = 1, reset: Bit = 0) -> Bit:
        _validate_bit(d, "d")
        _validate_bit(enable, "enable")
        _validate_bit(reset, "reset")
        # Bộ chọn enable ở mức cổng: next_val = enable ? d : self._q
        next_val = gate_mux2(self._q, d, enable)
        # Bộ xóa đồng bộ ở mức cổng: reset == 1 => 0
        self._q = gate_and(next_val, inv(reset))
        return self._q