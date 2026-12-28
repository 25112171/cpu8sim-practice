# CPU8Sim — Bộ mô phỏng CPU 8-bit mức cổng

Dự án mô phỏng CPU 8-bit xây dựng từ các thành phần mức cổng logic, tích hợp hợp ngữ (assembler) 2-pass, giao diện mô phỏng phong cách MARS/MIPS, các chương trình mẫu và công cụ đo đếm số cổng / độ sâu mạch của ALU.

## Cấu trúc thư mục

```text
TEST/
├── api/                         # Backend FastAPI (nạp, step, run, chương trình mẫu)
├── core/                        # Package lõi (cpu8sim_core)
│   ├── pyproject.toml
│   └── src/core/
│       ├── algorithms/          # Các chương trình mẫu (Fibonacci, GCD, Multiply)
│       ├── benchmarks/          # Đếm số cổng, độ sâu mạch ALU (CLA vs RCA)
│       ├── combinational/       # Mạch tổ hợp (bộ cộng, MUX, decoder, ALU)
│       ├── isa/                 # Tập lệnh 12 opcode & assembler 2-pass
│       ├── memory/              # RAM8 (256 byte)
│       ├── models/              # Các model/trạng thái dữ liệu
│       ├── sequential/          # Mạch tuần tự (thanh ghi, PC, đơn vị điều khiển)
│       └── __init__.py
├── test/                        # Bộ kiểm thử pytest
├── ui/
│   ├── __init__.py
│   └── app.py                   # Giao diện web Streamlit phong cách MARS/MIPS
├── .github/workflows/ci.yml     # GitHub Actions CI
├── Dockerfile                   # Đóng gói container
├── docker-compose.yml           # Chạy đồng thời api & ui
├── requirements.txt             # Khai báo phụ thuộc có ghim phiên bản
├── run_experiments.py           # Tập lệnh chạy lại toàn bộ thực nghiệm (seed=42)
├── .gitignore
└── README.md
```

## Tập lệnh (13 Opcode)

| Opcode | Lệnh | Mô tả |
| :--- | :--- | :--- |
| `0x00` | `NOP` | Không làm gì |
| `0x01` | `LDI imm` | Nạp hằng số `imm` vào `ACC` |
| `0x02` | `ADD addr` | `ACC = ACC + RAM[addr]` |
| `0x03` | `SUB addr` | `ACC = ACC - RAM[addr]` |
| `0x04` | `JMP addr` | Nhảy không điều kiện tới `addr` |
| `0x05` | `JZ addr` | Nhảy tới `addr` nếu cờ `Z = 1` |
| `0x06` | `LDA addr` | Nạp `RAM[addr]` vào `ACC` |
| `0x07` | `STA addr` | Lưu `ACC` vào `RAM[addr]` |
| `0x08` | `SHL` | Dịch trái `ACC` 1 bit |
| `0x09` | `SHR` | Dịch phải `ACC` 1 bit |
| `0x0A` | `JC addr` | Nhảy tới `addr` nếu cờ `C = 1` |
| `0x0B` | `AND addr` | `ACC = ACC & RAM[addr]` (cập nhật cờ `Z`, `N`; `C = 0`, `V = 0`) |
| `0xFF` | `HLT` | Dừng CPU |

## Chạy bằng Docker (Khuyên dùng)

Sử dụng Docker giúp chạy **CPU8Sim** (cả FastAPI và Streamlit) ngay lập tức trên mọi máy mà không cần tạo hay kích hoạt môi trường ảo (`.venv`).

### 1. Yêu cầu
- Đã cài đặt và mở **Docker Desktop** (trên Windows, kiểm tra góc dưới bên trái Docker Desktop hiện **Engine running**).

### 2. Khởi chạy toàn bộ hệ thống (API + UI)
Tại thư mục gốc của dự án, chạy lệnh:

```bash
docker compose up --build
```
## Cài đặt & Chạy ứng dụng nếu không có Docker

### 1. Cài đặt môi trường
```powershell
pip install -e ./core
pip install -r requirements.txt
```

### 2. Chạy nhanh giao diện Web chỉ bằng 1 lệnh (hoặc deploy Streamlit Cloud)
`ui/app.py` tự động nhận diện backend FastAPI; nếu chưa bật `uvicorn`, giao diện sẽ tự chạy trực tiếp trên lõi `core` nên có thể deploy thẳng lên **Streamlit Community Cloud** (Main file path: `ui/app.py`) hoặc chạy cục bộ bằng 1 lệnh:

```powershell
streamlit run ui/app.py
```

### 3. Chạy đầy đủ cả Backend API + Giao diện Web (2 Terminal)
Terminal 1 (Backend API):
```powershell
uvicorn api.main:app --reload --port 8000
```

Terminal 2 (Giao diện Streamlit):
```powershell
streamlit run ui/app.py
```

## Chạy lại toàn bộ thực nghiệm & Kiểm thử

Tập lệnh `run_experiments.py` sử dụng **hạt giống cố định (`SEED = 42`)** cho các bộ sinh dữ liệu ngẫu nhiên để đảm bảo khả năng tái lập kết quả:

```powershell
python run_experiments.py
```

Hoặc chạy riêng bộ kiểm thử:

```powershell
pytest test -v
```
