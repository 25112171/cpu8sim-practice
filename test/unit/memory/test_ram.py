import pytest

from core.memory.ram import RAM8


def test_ram8_initial_state() -> None:
    ram = RAM8()
    assert len(ram.dump()) == RAM8.SIZE
    assert all(cell == 0 for cell in ram.dump())
    assert ram.read(0) == 0
    assert ram.read(255) == 0


def test_ram8_read_write_and_mask_8bit() -> None:
    ram = RAM8()
    ram.write(0x10, 0xAB)
    assert ram.read(0x10) == 0xAB

    # Giá trị lớn hơn 8-bit phải được cắt theo & 0xFF
    ram.write(0x20, 0x123)
    assert ram.read(0x20) == 0x23

    # Số âm cũng được cắt về 8-bit không dấu (bù 2)
    ram.write(0x30, -1)
    assert ram.read(0x30) == 0xFF


def test_ram8_load_program() -> None:
    ram = RAM8()
    program = [0x01, 0x05, 0x02, 0x80, 0xFF, 0x00]
    ram.load_program(program, start_addr=4)

    for offset, expected in enumerate(program):
        assert ram.read(4 + offset) == expected
    # Các ô trước start_addr vẫn giữ nguyên 0
    assert ram.read(3) == 0


def test_ram8_dump_returns_copy() -> None:
    ram = RAM8()
    ram.write(0, 0x42)

    snapshot = ram.dump()
    snapshot[0] = 0x99
    # Sửa bản sao không được làm thay đổi dữ liệu gốc trong RAM8
    assert ram.read(0) == 0x42


def test_ram8_out_of_bounds_raises_index_error() -> None:
    ram = RAM8()

    with pytest.raises(IndexError):
        ram.read(-1)
    with pytest.raises(IndexError):
        ram.read(256)
    with pytest.raises(IndexError):
        ram.write(-1, 0x01)
    with pytest.raises(IndexError):
        ram.write(256, 0x01)
    with pytest.raises(IndexError):
        ram.load_program([0x01, 0x02], start_addr=255)