from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from core.benchmarks.gate_metrics import estimate_cla_metrics, estimate_rca_metrics
from core.isa.assembler import assemble
from core.isa.cpu import CPU8
from core.isa.programs import FIBONACCI_ASM, GCD_ASM, MUL_SHIFT_ADD_ASM

app = FastAPI(title="CPU8Sim API", version="1.0.0")

# Lưu trạng thái CPU hiện tại trên server (đủ dùng cho demo local)
_cpu = CPU8(adder_mode="cla")


class LoadRequest(BaseModel):
    source: str = Field(..., description="Mã nguồn hợp ngữ CPU8")
    adder_mode: str = Field("cla", pattern="^(cla|rca)$")
    init_mem: dict[int, int] = Field(default_factory=dict)


class RunRequest(BaseModel):
    max_cycles: int = Field(200, ge=1, le=5000)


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
def get_alu_metrics(bits: int = 8) -> dict[str, object]:
    rca = estimate_rca_metrics(bits)
    cla = estimate_cla_metrics(bits)
    return {
        "bits": bits,
        "rca": {"gate_count": rca.gate_count, "depth": rca.depth},
        "cla": {"gate_count": cla.gate_count, "depth": cla.depth},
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

    snap = _cpu.snapshot()
    return {
        "machine_code": machine_code,
        "state": snap.__dict__,
    }


@app.post("/step")
def step_cpu() -> dict[str, object]:
    try:
        _cpu.step()
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi thực thi: {exc}") from exc
    return {"state": _cpu.snapshot().__dict__}


@app.post("/run")
def run_cpu(req: RunRequest) -> dict[str, object]:
    try:
        snap = _cpu.run(max_cycles=req.max_cycles)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi thực thi: {exc}") from exc
    return {"state": snap.__dict__}


@app.get("/state")
def get_state() -> dict[str, object]:
    return {"state": _cpu.snapshot().__dict__}