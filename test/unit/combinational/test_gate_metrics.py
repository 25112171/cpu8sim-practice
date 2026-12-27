from __future__ import annotations

import pytest

from core.benchmarks.gate_metrics import (
    estimate_cla_metrics,
    estimate_rca_metrics,
    measure_alu8_metrics,
)


def test_rca_vs_cla_depth_scaling() -> None:
    rca8 = estimate_rca_metrics(8)
    cla8 = estimate_cla_metrics(8)
    rca32 = estimate_rca_metrics(32)
    cla32 = estimate_cla_metrics(32)

    assert cla8.depth < rca8.depth
    assert cla32.depth < rca32.depth
    assert cla8.nand_depth < rca8.nand_depth
    # RCA tăng tuyến tính, CLA tăng logarit
    assert rca32.depth > 3 * rca8.depth
    assert cla32.depth < 2 * cla8.depth


def test_alu8_metrics_positive() -> None:
    add_cla = measure_alu8_metrics("ADD", "cla")
    add_rca = measure_alu8_metrics("ADD", "rca")
    assert add_cla.gate_count > 0 and add_rca.gate_count > 0
    assert add_cla.depth < add_rca.depth


def test_invalid_bit_width() -> None:
    with pytest.raises(ValueError):
        estimate_rca_metrics(0)
    with pytest.raises(ValueError):
        estimate_cla_metrics(-4)
