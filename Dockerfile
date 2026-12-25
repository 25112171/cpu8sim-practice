FROM python:3.11-slim

WORKDIR /app

# Tránh tạo file .pyc và hiển thị log ngay lập tức
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Cài dependencies đã ghim phiên bản trước để tận dụng Docker cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ mã nguồn dự án
COPY . .

# Cài đặt gói core ở chế độ editable (hoặc bình thường) để import được `core.*`
RUN pip install --no-cache-dir ./core