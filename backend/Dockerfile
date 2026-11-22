FROM python:3.12-slim

# Cài đặt uv siêu tốc
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Copy file quản lý gói trước để tận dụng Docker cache
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

# Copy toàn bộ code backend
COPY . .

# Chạy migration tự động (nếu có) và bật server ở cổng $PORT do Cloud cấp
CMD ["sh", "-c", "uv run fastapi run app/main.py --host 0.0.0.0 --port ${PORT:-8000}"]