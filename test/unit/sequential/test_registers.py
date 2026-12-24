from core.sequential.registers import ProgramCounter, Register8


def test_register8_init_read_and_read_bits() -> None:
    reg = Register8()
    assert reg.read() == 0
    assert reg.read_bits() == [0, 0, 0, 0, 0, 0, 0, 0]

    # 5 = 0b0000_0101 -> LSB-first: [1, 0, 1, 0, 0, 0, 0, 0]
    reg5 = Register8(initial=5)
    assert reg5.read() == 5
    assert reg5.read_bits() == [1, 0, 1, 0, 0, 0, 0, 0]


def test_register8_write_enable_and_reset() -> None:
    reg = Register8(initial=0x0A)

    # Mặc định enable=1, reset=0: ghi giá trị mới
    assert reg.write(0x55) == 0x55
    assert reg.read() == 0x55

    # enable=0: giữ nguyên giá trị cũ
    assert reg.write(0xFF, enable=0, reset=0) == 0x55
    assert reg.read() == 0x55

    # reset=1: ưu tiên đưa về 0 bất kể value hay enable
    assert reg.write(0xFF, enable=0, reset=1) == 0
    assert reg.read() == 0
    assert reg.read_bits() == [0] * 8


def test_register8_masks_to_8_bits() -> None:
    reg = Register8(initial=0x105)
    assert reg.read() == 0x05

    assert reg.write(0x1FF) == 0xFF
    assert reg.read() == 0xFF


def test_program_counter_step_increment_and_wrap() -> None:
    pc = ProgramCounter(initial=0)
    assert pc.read() == 0

    assert pc.step() == 1
    assert pc.step() == 2

    # Kiểm tra tràn 8-bit: 255 + 1 -> 0
    pc.write(0xFF)
    assert pc.step() == 0


def test_program_counter_load_and_reset() -> None:
    pc = ProgramCounter(initial=4)

    # Nhảy (load=1) tới địa chỉ target
    assert pc.step(load=1, target=0x20) == 0x20
    assert pc.read() == 0x20

    # reset=1 luôn ưu tiên hơn load=1
    assert pc.step(load=1, target=0x40, reset=1) == 0
    assert pc.read() == 0