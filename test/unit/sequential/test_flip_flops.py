import pytest

from core.sequential.flip_flops import DFlipFlop


def test_d_flip_flop_initial_state() -> None:
    ff0 = DFlipFlop()
    assert ff0.q == 0

    ff1 = DFlipFlop(initial=1)
    assert ff1.q == 1


def test_d_flip_flop_tick_updates_when_enabled() -> None:
    ff = DFlipFlop(initial=0)
    assert ff.tick(d=1, enable=1, reset=0) == 1
    assert ff.q == 1

    assert ff.tick(d=0) == 0  # mặc định enable=1, reset=0
    assert ff.q == 0


def test_d_flip_flop_holds_state_when_disabled() -> None:
    ff = DFlipFlop(initial=1)
    # enable = 0: giữ nguyên q dù d thay đổi
    assert ff.tick(d=0, enable=0, reset=0) == 1
    assert ff.q == 1


def test_d_flip_flop_reset_overrides_enable_and_d() -> None:
    ff = DFlipFlop(initial=1)
    # reset = 1 luôn ưu tiên đưa q về 0 bất kể d hay enable
    assert ff.tick(d=1, enable=1, reset=1) == 0
    assert ff.q == 0

    ff2 = DFlipFlop(initial=1)
    assert ff2.tick(d=1, enable=0, reset=1) == 0
    assert ff2.q == 0


def test_d_flip_flop_rejects_invalid_bits() -> None:
    with pytest.raises(ValueError):
        DFlipFlop(initial=2)  # type: ignore[arg-type]

    ff = DFlipFlop()
    with pytest.raises(ValueError):
        ff.tick(d=2)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        ff.tick(d=1, enable=-1)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        ff.tick(d=1, reset=3)  # type: ignore[arg-type]