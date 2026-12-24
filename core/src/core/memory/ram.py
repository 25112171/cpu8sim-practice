from __future__ import annotations
class RAM8:
    SIZE = 256
    def __init__(self) -> None:
        self._cells: list[int] = [0] * self.SIZE
    def _check_addr(self, addr: int) -> int:
        if not (0 <= addr < self.SIZE):
            raise IndexError(f"Địa chỉ RAM ngoài phạm vi 0..255: {addr}")
        return addr
    def read(self, addr: int) -> int:
        return self._cells[self._check_addr(addr)]
    def write(self, addr: int, value: int) -> None:
        self._cells[self._check_addr(addr)] = value & 0xFF
    def load_program(self, words: list[int], start_addr: int = 0) -> None:
        for offset, word in enumerate(words):
            self.write(start_addr + offset, word)
    def dump(self) -> list[int]:
        return list(self._cells)