from __future__ import annotations

from core.isa import opcodes as op

MNEMONIC_TO_OPCODE: dict[str, int] = {name: code for code, name in op.OPCODE_NAMES.items()}
NO_OPERAND_OPS = {"NOP", "SHL", "SHR", "HLT"}


def _parse_int(token: str) -> int:
    try:
        val = int(token, 0)
    except ValueError as exc:
        raise ValueError(f"Toán hạng hoặc nhãn không hợp lệ: '{token}'") from exc
    if not (-128 <= val <= 255):
        raise ValueError(f"Giá trị 8-bit ngoài phạm vi [-128, 255]: {token} ({val})")
    return val & 0xFF


def _clean_line(line: str) -> str:
    return line.split(";", 1)[0].strip()


def assemble(source: str) -> list[int]:
    """Biên dịch mã nguồn hợp ngữ 2-pass sang danh sách byte (2 byte/lệnh)."""
    lines = [_clean_line(line) for line in source.splitlines()]
    labels: dict[str, int] = {}
    parsed_items: list[tuple[str, list[str], int]] = []
    addr = 0

    # Pass 1: Thu thập nhãn và tính địa chỉ cho từng lệnh / byte dữ liệu
    for raw in lines:
        if not raw:
            continue
        if ":" in raw:
            label_part, rest = raw.split(":", 1)
            label_name = label_part.strip()
            if not label_name:
                raise ValueError(f"Nhãn không hợp lệ ở dòng: {raw}")
            if label_name in labels:
                raise ValueError(f"Trùng nhãn: {label_name}")
            labels[label_name] = addr
            raw = rest.strip()
            if not raw:
                continue

        parts = raw.replace(",", " ").split()
        mnemonic = parts[0].upper()
        args = parts[1:]

        if mnemonic == ".BYTE":
            parsed_items.append((mnemonic, args, addr))
            addr += len(args)
        elif mnemonic in MNEMONIC_TO_OPCODE:
            parsed_items.append((mnemonic, args, addr))
            addr += 2
        else:
            raise ValueError(f"Lệnh không hợp lệ: {mnemonic}")

        if addr > 256:
            raise ValueError("Chương trình vượt quá dung lượng RAM8 (256 byte).")

    # Pass 2: Sinh mã máy
    machine_code: list[int] = []
    for mnemonic, args, cur_addr in parsed_items:
        if mnemonic == ".BYTE":
            for arg in args:
                val = labels[arg] if arg in labels else _parse_int(arg)
                machine_code.append(val & 0xFF)
            continue

        opcode = MNEMONIC_TO_OPCODE[mnemonic]
        if mnemonic in NO_OPERAND_OPS:
            if args:
                raise ValueError(f"Lệnh {mnemonic} tại 0x{cur_addr:02X} không nhận toán hạng.")
            operand = 0x00
        else:
            if len(args) != 1:
                raise ValueError(f"Lệnh {mnemonic} tại 0x{cur_addr:02X} cần đúng 1 toán hạng.")
            arg = args[0]
            operand = labels[arg] if arg in labels else _parse_int(arg)

        machine_code.extend([opcode, operand & 0xFF])

    return machine_code