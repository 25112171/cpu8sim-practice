from __future__ import annotations

from dataclasses import asdict

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from core.benchmarks.gate_metrics import (
    estimate_cla_metrics,
    estimate_rca_metrics,
    measure_alu8_metrics,
)
from core.isa.assembler import assemble
from core.isa.cpu import CPU8
from core.isa.opcodes import OPCODE_NAMES
from core.isa.programs import FIBONACCI_ASM, GCD_ASM, MUL_SHIFT_ADD_ASM

app = FastAPI(title="CPU8Sim API", version="1.0.0")

# Lưu trạng thái CPU hiện tại trên server (đủ dùng cho demo local)
_cpu = CPU8(adder_mode="cla")


class LoadRequest(BaseModel):
    source: str = Field(..., description="Mã nguồn hợp ngữ CPU8")
    adder_mode: str = Field("cla", pattern="^(cla|rca)$")
    init_mem: dict[int, int] = Field(default_factory=dict)


class RunRequest(BaseModel):
    max_cycles: int = Field(2000, ge=1, le=10000)


def _cpu_payload() -> dict[str, object]:
    snap = _cpu.snapshot()
    signals = asdict(_cpu.last_signals) if _cpu.last_signals is not None else None
    mnemonic = OPCODE_NAMES.get(_cpu.last_opcode, None) if _cpu.last_opcode is not None else None
    return {
        "state": snap.__dict__,
        "cycles": _cpu.cycles,
        "last_instruction": {
            "opcode": _cpu.last_opcode,
            "mnemonic": mnemonic,
            "operand": _cpu.last_operand,
        },
        "signals": signals,
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/programs")
def get_sample_programs() -> dict[str, str]:
    return {
        "Fibonacci": FIBONACCI_ASM.strip(),
        "GCD (Euclid)": GCD_ASM.strip(),
        "Multiply (Shift & Add)": MUL_SHIFT_ADD_ASM.strip(),
    }


@app.get("/metrics")
def get_alu_metrics(bits: int = Query(8, ge=1, le=64)) -> dict[str, object]:
    rca = estimate_rca_metrics(bits)
    cla = estimate_cla_metrics(bits)
    alu_rca = measure_alu8_metrics("ADD", "rca") if bits == 8 else None
    alu_cla = measure_alu8_metrics("ADD", "cla") if bits == 8 else None
    return {
        "bits": bits,
        "rca": {
            "gate_count": rca.gate_count,
            "depth": rca.depth,
            "nand_count": rca.nand_count,
            "nand_depth": rca.nand_depth,
        },
        "cla": {
            "gate_count": cla.gate_count,
            "depth": cla.depth,
            "nand_count": cla.nand_count,
            "nand_depth": cla.nand_depth,
        },
        "alu8_add": {
            "rca": asdict(alu_rca) if alu_rca else None,
            "cla": asdict(alu_cla) if alu_cla else None,
        },
    }


@app.post("/load")
def load_program(req: LoadRequest) -> dict[str, object]:
    global _cpu
    try:
        machine_code = assemble(req.source)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi hợp ngữ: {exc}") from exc

    _cpu = CPU8(adder_mode=req.adder_mode)  # type: ignore[arg-type]
    _cpu.load_program(machine_code, start_addr=0)
    for addr, val in req.init_mem.items():
        if not (0 <= addr <= 255):
            raise HTTPException(status_code=400, detail=f"Địa chỉ RAM ngoài 0..255: {addr}")
        _cpu.ram.write(addr, val & 0xFF)

    return {
        "machine_code": machine_code,
        **_cpu_payload(),
    }


@app.post("/step")
def step_cpu() -> dict[str, object]:
    try:
        _cpu.step()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi thực thi: {exc}") from exc
    return _cpu_payload()


@app.post("/run")
def run_cpu(req: RunRequest) -> dict[str, object]:
    try:
        _cpu.run(max_cycles=req.max_cycles)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi thực thi: {exc}") from exc
    return _cpu_payload()


@app.get("/state")
def get_state() -> dict[str, object]:
    return _cpu_payload()