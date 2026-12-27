from __future__ import annotations

import pytest

from core.isa import opcodes as op
from core.isa.assembler import assemble


def test_assemble_labels_and_byte() -> None:
    src = """
    START:
        LDI 5       ; nap 5
        ADD DATA
        HLT
    DATA:
        .BYTE 0x0A, 12
    """
    code = assemble(src)
    assert code == [op.LDI, 5, op.ADD, 6, op.HLT, 0, 10, 12]


def test_assemble_errors() -> None:
    with pytest.raises(ValueError):
        assemble("STA 300\nHLT")
    with pytest.raises(ValueError):
        assemble("JMP UNKNOWN_LABEL\nHLT")
    with pytest.raises(ValueError):
        assemble("FOO 1\nHLT")
    with pytest.raises(ValueError):
        assemble("HLT 1")
    with pytest.raises(ValueError):
        assemble("LDI")
