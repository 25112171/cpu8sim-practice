from __future__ import annotations

import pandas as pd
import requests
import streamlit as st
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# Bảng tra tên opcode để giải mã ngược (Disassembler) hiển thị ở tab Execute
OPCODE_MAP: dict[int, str] = {
    0x00: "NOP",
    0x01: "LDI",
    0x02: "ADD",
    0x03: "SUB",
    0x04: "JMP",
    0x05: "JZ",
    0x06: "LDA",
    0x07: "STA",
    0x08: "SHL",
    0x09: "SHR",
    0x0A: "JC",
    0x0B: "AND",
    0xFF: "HLT",
}
NO_OPERAND = {"NOP", "SHL", "SHR", "HLT"}

st.set_page_config(page_title="CPU8Sim — MARS/MIPS Style", layout="wide")

# Tinh chỉnh CSS nhẹ cho gọn và giống IDE
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.2rem; padding-bottom: 1rem; }
    .flag-box {
        display: inline-block; padding: 6px 14px; margin-right: 6px;
        border-radius: 6px; font-weight: 600; font-family: monospace;
    }
    .flag-on { background-color: #1f7a4c; color: white; }
    .flag-off { background-color: #2c2f36; color: #9aa0a6; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("CPU8Sim — Bộ mô phỏng CPU 8-bit (Phong cách MIPS/MARS)")

# Kết nối API
try:
    samples = requests.get(f"{API_URL}/programs", timeout=3).json()
    alu_metrics = requests.get(f"{API_URL}/metrics", params={"bits": 8}, timeout=3).json()
except Exception:
    st.error(f"Chưa kết nối được tới API FastAPI tại {API_URL}. Hãy chạy uvicorn trước.")
    st.stop()

# Khởi tạo session state
st.session_state.setdefault("cpu_state", None)
st.session_state.setdefault("machine_code", [])
st.session_state.setdefault("cycle_count", 0)
st.session_state.setdefault("signals", None)
st.session_state.setdefault("last_instruction", None)
st.session_state.setdefault("last_error", None)
st.session_state.setdefault("messages", [])
st.session_state.setdefault("run_io", [])


def _log(msg: str) -> None:
    st.session_state["messages"].append(msg)


# ------------------------------------------------------------------
# THANH ĐIỀU KHIỂN CHÍNH (TOOLBAR KIỂU MARS)
# ------------------------------------------------------------------
options = {"Tự nhập (trống)": "", **samples}

tb1, tb2, tb3, tb4, tb5, tb6 = st.columns([2.2, 1.3, 1.3, 1.0, 1.0, 0.9])
with tb1:
    preset = st.selectbox("Chương trình", list(options.keys()), label_visibility="collapsed")
with tb2:
    adder_mode = st.selectbox(
        "Bộ cộng ALU",
        ["cla", "rca"],
        format_func=lambda m: f"ALU: {m.upper()}",
        label_visibility="collapsed",
    )

load_clicked = tb3.button("Assemble & Load", type="primary", use_container_width=True)
step_clicked = tb4.button("Step (1 lệnh)", use_container_width=True)
run_clicked = tb5.button("Run (đến HLT)", use_container_width=True)
reset_clicked = tb6.button("Reset", use_container_width=True)

# ------------------------------------------------------------------
# THANH BÊN (SIDEBAR) GIỐNG BẢNG REGISTERS CỦA MARS
# ------------------------------------------------------------------
with st.sidebar:
    st.subheader("RAM / Data Segment")
    tab_ram_init, tab_reg_view = st.tabs(["Init RAM", "Registers"])

    with tab_ram_init:
        st.caption("Sửa trực tiếp cột **Value** (hỗ trợ cả `0x30` hoặc `48`)")

        preset_vals: dict[int, int] = {}
        if "Fibonacci" in preset:
            preset_vals = {0x83: 7}
        elif "GCD" in preset:
            preset_vals = {0x80: 48, 0x81: 18}
        elif "Multiply" in preset:
            preset_vals = {0x80: 6, 0x81: 7}

        ram_rows = [
            {
                "Address": f"0x{addr:02X}",
                "Number": addr,
                "Value": f"0x{preset_vals.get(addr, 0):02X}",
            }
            for addr in range(0x80, 0xA0)
        ]

        sidebar_mem_df = st.data_editor(
            pd.DataFrame(ram_rows),
            disabled=["Address", "Number"],
            hide_index=True,
            use_container_width=True,
            height=480,
            key=f"sidebar_ram_{preset}",
        )

    with tab_reg_view:
        cur = st.session_state.get("cpu_state")
        if cur:
            reg_rows = [
                {"Name": "PC", "Number": 0, "Value": f"0x{cur['pc']:02X}"},
                {"Name": "ACC", "Number": 1, "Value": f"0x{cur['acc']:02X}"},
                {"Name": "FLAG Z", "Number": 2, "Value": str(cur["z"])},
                {"Name": "FLAG C", "Number": 3, "Value": str(cur["c"])},
                {"Name": "FLAG N", "Number": 4, "Value": str(cur["n"])},
                {"Name": "FLAG V", "Number": 5, "Value": str(cur["v"])},
            ]
            st.dataframe(pd.DataFrame(reg_rows), hide_index=True, use_container_width=True)
        else:
            st.info("Chưa nạp chương trình.")

st.divider()

# ------------------------------------------------------------------
# BỐ CỤC 2 CỘT CHÍNH: TRÁI (CODE) | PHẢI (REGISTERS & MEMORY)
# ------------------------------------------------------------------
col_left, col_right = st.columns([1.15, 1.0], gap="large")

with col_left:
    tab_edit, tab_exec = st.tabs(["Edit (Hợp ngữ)", "Execute (Mã máy & PC)"])

    with tab_edit:
        source = st.text_area(
            "Mã nguồn hợp ngữ",
            value=options[preset],
            height=380,
            placeholder="Nhập mã hợp ngữ tại đây...\nVí dụ:\n    LDI 5\n    ADD 0x80\n    HLT",
            label_visibility="collapsed",
        )

    # Xử lý các nút bấm trên Toolbar
    if load_clicked or reset_clicked:
        init_mem: dict[int, int] = {}
        try:
            for _, row in sidebar_mem_df.iterrows():
                addr = int(row["Number"])
                val_raw = str(row["Value"]).strip()
                val = int(val_raw, 0) if val_raw else 0
                if not (0 <= val <= 255):
                    raise ValueError(f"RAM[0x{addr:02X}] ngoài khoảng 0..255: {val_raw}")
                if val != 0:
                    init_mem[addr] = val
        except ValueError as exc:
            st.session_state["last_error"] = f"Lỗi dữ liệu RAM: {exc}"
            _log(f"Error in RAM init: {exc}")
        else:
            res = requests.post(
                f"{API_URL}/load",
                json={"source": source, "adder_mode": adder_mode, "init_mem": init_mem},
                timeout=5,
            )
            if res.status_code != 200:
                err = res.json().get("detail", "Lỗi nạp chương trình")
                st.session_state["last_error"] = err
                _log(f"Error in assemble: {err}")
            else:
                data = res.json()
                st.session_state["cpu_state"] = data["state"]
                st.session_state["machine_code"] = data["machine_code"]
                st.session_state["cycle_count"] = data.get("cycles", 0)
                st.session_state["signals"] = data.get("signals")
                st.session_state["last_instruction"] = data.get("last_instruction")
                st.session_state["last_error"] = None
                _log(f"Assemble: operation completed successfully ({len(data['machine_code'])} bytes).")

    if step_clicked:
        res = requests.post(f"{API_URL}/step", timeout=5)
        if res.status_code != 200:
            err = res.json().get("detail", "Lỗi thực thi")
            st.session_state["last_error"] = err
            _log(f"Step: execution terminated with errors. ({err})")
        else:
            data = res.json()
            st_new = data["state"]
            st.session_state["cpu_state"] = st_new
            st.session_state["cycle_count"] = data.get("cycles", st.session_state["cycle_count"] + 1)
            st.session_state["signals"] = data.get("signals")
            st.session_state["last_instruction"] = data.get("last_instruction")
            st.session_state["last_error"] = None
            _log(f"Step: PC=0x{st_new['pc']:02X}, ACC=0x{st_new['acc']:02X}")

    if run_clicked:
        res = requests.post(f"{API_URL}/run", json={"max_cycles": 2000}, timeout=5)
        if res.status_code != 200:
            err = res.json().get("detail", "Lỗi thực thi")
            st.session_state["last_error"] = err
            _log(f"Go: execution terminated with errors. ({err})")
        else:
            data = res.json()
            st_new = data["state"]
            st.session_state["cpu_state"] = st_new
            st.session_state["cycle_count"] = data.get("cycles", st.session_state["cycle_count"])
            st.session_state["signals"] = data.get("signals")
            st.session_state["last_instruction"] = data.get("last_instruction")
            st.session_state["last_error"] = None
            _log(f"Go: execution completed successfully (ACC={st_new['acc']}, cycles={st.session_state['cycle_count']}).")
            st.session_state["run_io"].append(f"ACC = {st_new['acc']} (0x{st_new['acc']:02X})")

    if st.session_state["last_error"]:
        st.error(st.session_state["last_error"])

    with tab_exec:
        state = st.session_state["cpu_state"]
        code = st.session_state["machine_code"]
        if not code:
            st.info("Bấm **Assemble & Load** để xem bảng mã máy và theo dõi con trỏ lệnh `PC`.")
        else:
            pc_now = state["pc"] if state else 0
            exec_rows = []
            for addr in range(0, len(code), 2):
                opc = code[addr]
                opr = code[addr + 1] if addr + 1 < len(code) else 0
                mnemonic = OPCODE_MAP.get(opc, f"DB 0x{opc:02X}")
                instr = mnemonic if mnemonic in NO_OPERAND else f"{mnemonic} 0x{opr:02X} ({opr})"
                exec_rows.append(
                    {
                        "PC": "▶" if addr == pc_now else "",
                        "Addr": f"0x{addr:02X}",
                        "Code (Hex)": f"{opc:02X} {opr:02X}",
                        "Basic (Disasm)": instr,
                    }
                )
            st.dataframe(pd.DataFrame(exec_rows), use_container_width=True, hide_index=True, height=340)

with col_right:
    state = st.session_state["cpu_state"]
    st.subheader("Registers & Status")

    if not state:
        st.info("Bấm **Assemble & Load** trên thanh công cụ để bắt đầu mô phỏng.")
    else:
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("PC", f"0x{state['pc']:02X}", f"dec: {state['pc']}")
        r2.metric("ACC", f"0x{state['acc']:02X}", f"dec: {state['acc']}")
        r3.metric("Chu kỳ", st.session_state["cycle_count"])
        r4.metric("Trạng thái", "HALTED" if state["halted"] else "READY")

        # Hiển thị cờ Z, C, N, V dạng badge màu trực quan
        flags_html = "".join(
            f'<span class="flag-box {"flag-on" if state[k] else "flag-off"}">{k.upper()} = {state[k]}</span>'
            for k in ("z", "c", "n", "v")
        )
        st.markdown(flags_html, unsafe_allow_html=True)

        tab_mem, tab_dp = st.tabs(["Data Segment (RAM8)", "Datapath"])

        with tab_mem:
            view_mode = st.radio(
                "Định dạng hiển thị",
                ["Hex", "Decimal"],
                horizontal=True,
                label_visibility="collapsed",
            )
            mem = state["mem"]
            grid = []
            for base in range(0x80, 0xA0, 8):
                row = {"Addr": f"0x{base:02X}"}
                for off in range(8):
                    val = mem[base + off]
                    row[f"+{off}"] = f"0x{val:02X}" if view_mode == "Hex" else val
                grid.append(row)
            st.dataframe(pd.DataFrame(grid), use_container_width=True, hide_index=True)

        with tab_dp:
            sig = st.session_state.get("signals") or {}
            last_inst = st.session_state.get("last_instruction") or {}
            mnemonic = last_inst.get("mnemonic") or "IDLE"
            operand_val = last_inst.get("operand")
            inst_label = f"{mnemonic} 0x{operand_val:02X}" if operand_val is not None else mnemonic

            def _edge_style(active: bool) -> str:
                return 'color="#22c55e", penwidth=2.5' if active else 'color="#525866", style="dashed"'

            st.caption(f"Lệnh gần nhất: `{inst_label}` | Tín hiệu điều khiển đang bật: " + (
                ", ".join(k for k in ("reg_write", "mem_read", "mem_write", "use_imm", "alu_en", "shift_left", "shift_right", "pc_load", "halt") if sig.get(k) == 1)
                or "none"
            ))

            st.graphviz_chart(
                f"""
                digraph CPU8 {{
                    rankdir=LR;
                    bgcolor="transparent";
                    node [shape=box, style="rounded,filled", fillcolor="#1e222a", fontcolor="white", color="#4f8bf9"];
                    PC  [label="PC\\n0x{state['pc']:02X}"];
                    RAM [label="RAM8\\n256B"];
                    CU  [label="Control Unit\\n({mnemonic})"];
                    ALU [label="ALU8\\n({adder_mode.upper()})"];
                    ACC [label="ACC\\n0x{state['acc']:02X}"];
                    PC -> RAM [label="addr", {_edge_style(True)}];
                    RAM -> CU [label="opcode", {_edge_style(bool(sig))}];
                    CU -> ALU [label="alu_op", {_edge_style(sig.get("alu_en") == 1)}];
                    RAM -> ALU [label="mem_read", {_edge_style(sig.get("mem_read") == 1)}];
                    ALU -> ACC [label="reg_write", {_edge_style(sig.get("reg_write") == 1)}];
                    ACC -> RAM [label="mem_write", {_edge_style(sig.get("mem_write") == 1)}];
                    ACC -> ALU [label="acc", {_edge_style(sig.get("alu_en") == 1 or sig.get("shift_left") == 1 or sig.get("shift_right") == 1)}];
                    CU -> PC [label="pc_load", {_edge_style(sig.get("pc_load") == 1)}];
                }}
                """
            )

        st.markdown("**Số cổng & Độ sâu mạch bộ cộng ALU 8-bit (đo từ mạch thật)**")
        m_rca = alu_metrics["rca"]
        m_cla = alu_metrics["cla"]
        st.dataframe(
            pd.DataFrame([
                {"Kiểu": "RCA (Ripple-Carry)", "Cổng logic": m_rca["gate_count"], "Độ sâu (gate)": m_rca["depth"], "Cổng NAND": m_rca["nand_count"], "Độ sâu (NAND)": m_rca["nand_depth"]},
                {"Kiểu": "CLA (Kogge-Stone)", "Cổng logic": m_cla["gate_count"], "Độ sâu (gate)": m_cla["depth"], "Cổng NAND": m_cla["nand_count"], "Độ sâu (NAND)": m_cla["nand_depth"]},
            ]),
            hide_index=True,
            use_container_width=True,
        )

# ------------------------------------------------------------------
# CONSOLE DƯỚI CÙNG (KIỂU MARS MESSAGES / RUN I/O)
# ------------------------------------------------------------------
st.divider()
tab_msg, tab_io = st.tabs(["CPU8 Messages", "Run I/O"])

with tab_msg:
    c_btn, c_log = st.columns([0.8, 9.2])
    if c_btn.button("Clear", key="clear_msg", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()
    log_text = "\n".join(st.session_state["messages"]) or "Ready."
    c_log.text_area(
        "Messages",
        value=log_text,
        height=130,
        disabled=True,
        label_visibility="collapsed",
    )

with tab_io:
    c_btn, c_io = st.columns([0.8, 9.2])
    if c_btn.button("Clear", key="clear_io", use_container_width=True):
        st.session_state["run_io"] = []
        st.rerun()
    io_text = "\n".join(st.session_state["run_io"]) or ""
    c_io.text_area(
        "Run I/O",
        value=io_text,
        height=130,
        disabled=True,
        label_visibility="collapsed",
    )