import pytest
from core.models.gates import nand
@pytest.mark.parametrize(("a", "b", "expected"), [(0, 0, 1), (0, 1, 1), (1, 0, 1), (1,
1, 0)])

def test_nand_truth_table(a: int, b: int, expected: int) -> None:
    assert nand(a, b) == expected
@pytest.mark.parametrize("invalid", [-1, 2, True, False, "0"])

def test_nand_invalid_inputs(invalid: object) -> None:
    with pytest.raises(ValueError):
        nand(invalid, 0) # type: ignore[arg-type]
