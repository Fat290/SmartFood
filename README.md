# Smart Food Guardian (SFG)

Ứng dụng web quản lý tủ lạnh và thực phẩm trong gia đình: quét ảnh để nhận diện món và độ tươi, theo dõi hạn dùng theo USDA FoodKeeper, nhắc món sắp hỏng, gợi ý món ăn từ đồ có sẵn, và trợ lý bếp trả lời có trích nguồn (USDA FoodKeeper, USDA FoodData Central).

| Thư mục | Nội dung |
|---|---|
| `backend/` | API FastAPI (Python 3.12, kiến trúc DDD, PostgreSQL + pgvector, Alembic) |
| `frontend/` | Web Next.js 16 (React 19, TanStack Query, Three.js/R3F, GSAP, next-intl, PWA) |
| `docker-compose.yml` | PostgreSQL cho môi trường dev |

Phần huấn luyện model (`ml/`) không nằm trong repo.

---

## 1. Cài đặt trước

| Công cụ | Phiên bản đã dùng | Ghi chú |
|---|---|---|
| Docker Desktop | bản mới | chạy PostgreSQL (`pgvector/pgvector:pg16`) |
| Python | 3.12 | backend |
| [uv](https://docs.astral.sh/uv/) | 0.13 | quản lý môi trường Python của backend |
| Node.js | 22 | frontend |
| pnpm | 11 | `npm install -g pnpm` |

Các lệnh dưới đây chạy được trong Git Bash, macOS hoặc Linux. Trên PowerShell, thay `cp` bằng `Copy-Item`.

---

## 2. Chạy nhanh (lần đầu)

Mở 3 cửa sổ terminal ở thư mục gốc của repo.

### Bước 1: Cơ sở dữ liệu

```bash
docker compose up -d postgres
```

PostgreSQL chạy ở `localhost:5432` (user `sfg_user`, mật khẩu `sfg_pass`, database `sfg_db`). Cấu hình này chỉ dùng cho dev.

### Bước 2: Backend (terminal 1)

```bash
cd backend
cp .env.example .env             # rồi mở .env để điền các key (xem mục 3)
uv sync                          # cài thư viện vào backend/.venv
uv run alembic upgrade head      # tạo bảng
uv run python -m scripts.seed_data        # tài khoản demo, danh mục 23 món, 8 món trong kho, 9 công thức
uv run python -m scripts.ingest_fooddata  # bảng dinh dưỡng USDA FoodData Central (tự tải ~14 MB)
uv run uvicorn app.main:app --port 8000
```

- API: http://localhost:8000/api/v1. Kiểm tra bằng http://localhost:8000/api/v1/health, kết quả đúng là `{"status":"ok"}`.
- Tài liệu API (Swagger): http://localhost:8000/docs
- Trên Windows, **không** dùng `--reload`: uvicorn hay bị kẹt cổng 8000 khi tự nạp lại. Sửa code xong thì dừng (Ctrl+C) và chạy lại.
- **Thử trên điện thoại cùng Wi-Fi:**
  - Chạy backend bằng `uv run uvicorn app.main:app --host 0.0.0.0 --port 8000`. Khi Windows Firewall hỏi, cho phép mạng Private.
  - Trong `backend/.env` cần có dòng `CORS_ORIGIN_REGEX` (xem `.env.example`).
  - Để trống `NEXT_PUBLIC_API_URL`, frontend sẽ tự gọi `http://<IP máy>:8000`.
  - Trên điện thoại mở `http://<IP máy>:3000`. Lấy IP máy bằng lệnh `ipconfig`, xem dòng IPv4 của Wi-Fi, ví dụ `192.168.1.13`.
  - Hạn chế khi chạy qua IP:
    - Không đăng nhập bằng Google được, vì Google không nhận địa chỉ IP; dùng email hoặc tài khoản demo.
    - Không có camera trực tiếp và push, vì trình duyệt chỉ bật chúng trên HTTPS; chọn ảnh từ máy vẫn dùng được.

Tuỳ chọn, cần `GEMINI_API_KEY`: nạp USDA FoodKeeper cho trợ lý bếp. Lệnh mất khoảng 8 phút vì giới hạn của gói Gemini miễn phí.

```bash
uv run python -m scripts.ingest_foodkeeper
```

### Bước 3: Frontend (terminal 2)

```bash
cd frontend
pnpm install
pnpm dev
```

Mở http://localhost:3000.

### Bước 4: Đăng nhập

Ở chế độ dev, màn đăng nhập có nút đăng nhập bằng tài khoản demo:

- Email: `demo@example.com`
- Mật khẩu: `demo1234`

Tài khoản này do `scripts.seed_data` tạo ra, chỉ dùng trên máy dev. Bạn cũng có thể tự đăng ký tài khoản mới.

---

## 3. Cấu hình

### Backend: `backend/.env`

Sao chép từ `backend/.env.example`. Không bao giờ commit file `.env`.

**Bắt buộc**

| Biến | Ý nghĩa |
|---|---|
| `DATABASE_URL` | Chuỗi kết nối PostgreSQL; giá trị mẫu khớp với `docker-compose.yml` |
| `JWT_SECRET` | Chuỗi ngẫu nhiên dài để ký token, ví dụ lấy từ `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `CORS_ORIGINS` | Địa chỉ frontend, mặc định `["http://localhost:3000"]` |

**Tuỳ chọn** (để trống thì app vẫn chạy, chức năng liên quan bị tắt hoặc chạy bản thay thế)

| Biến | Để trống thì |
|---|---|
| `GEMINI_API_KEY` | Quét ảnh dùng model giả (mock); trợ lý bếp không trả lời |
| `GEMINI_MODEL` | Mặc định `gemini-3.5-flash-lite` |
| `CLOUDINARY_URL` | Ảnh quét lưu ở `backend/media/`, server dev phục vụ tại `/media` |
| `GOOGLE_CLIENT_ID` | Ẩn nút đăng nhập Google (phải trùng với `NEXT_PUBLIC_GOOGLE_CLIENT_ID` của frontend) |
| `SMTP_USER`, `SMTP_PASSWORD` | Bản deploy ẩn "Quên mật khẩu"; ở máy dev mã 6 số được ghi vào log server. Với Gmail: địa chỉ Gmail và mật khẩu ứng dụng 16 chữ, viết liền (Tài khoản Google > Bảo mật > Xác minh 2 bước > Mật khẩu ứng dụng) |
| `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY` | Không có Web Push, nhắc nhở chỉ hiện trong app. Tạo khoá: `uv run python -m scripts.gen_vapid` |
| `AUTH_DEV_FALLBACK` | `.env.example` đặt `true` cho dev: request không có token được tính là tài khoản demo. Khi deploy phải đặt `false` (app từ chối khởi động nếu `ENV=production` mà biến này là `true`) |
| `TIMEZONE` | Mặc định `Asia/Ho_Chi_Minh`, dùng cho "hôm nay", lịch và nhắc nhở |

**Giới hạn chống quá tải** (đã có giá trị mặc định)

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `SCAN_DAILY_LIMIT`, `CHAT_DAILY_LIMIT` | 30, 50 | Số lần quét ảnh và tin nhắn chat mỗi người mỗi ngày |
| `SCAN_SERVER_DAILY_LIMIT`, `CHAT_SERVER_DAILY_LIMIT` | 200, 100 | Tổng của cả server mỗi ngày |
| `AI_SERVER_DAILY_LIMIT` | 450 | Mọi lời gọi Gemini của cả server mỗi ngày (quét, ảnh món, chat tính 4, gợi ý nấu, gợi ý mua) |
| `RATE_LIMIT_AUTH_PER_MINUTE` | 5 | Đăng nhập, đăng ký mỗi IP mỗi phút |
| `RATE_LIMIT_HEAVY_PER_MINUTE` | 10 | Quét ảnh, gợi ý món, trợ lý bếp mỗi IP mỗi phút |
| `RATE_LIMIT_DEFAULT_PER_MINUTE` | 300 | Các API còn lại mỗi IP mỗi phút |
| `REGISTER_HOURLY_LIMIT` | 5 | Số tài khoản mới mỗi IP mỗi giờ |
| `INFERENCE_CONCURRENCY`, `INFERENCE_TIMEOUT_SECONDS` | 2, 30 | Số ảnh phân tích cùng lúc, thời gian tối đa mỗi ảnh |

Ảnh tải lên tối đa 10 MB, định dạng JPEG, PNG hoặc WebP; server tự thu nhỏ về cạnh dài nhất 1920 px.

### Frontend: `frontend/.env.local`

Không bắt buộc. Tạo file khi cần:

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000     # mặc định đã là địa chỉ này
NEXT_PUBLIC_GOOGLE_CLIENT_ID=                 # OAuth Client ID (loại Web) để bật nút đăng nhập Google
```

---

## 4. Quy trình khi phát triển

### Đổi schema API thì sinh lại client TypeScript

Frontend không tự viết kiểu dữ liệu cho phản hồi của backend: mọi kiểu được sinh từ OpenAPI. Sau mỗi lần đổi schema hoặc endpoint ở backend:

```bash
cd frontend
pnpm gen:api        # xuất backend ra frontend/openapi.json, rồi sinh src/lib/api/generated/
```

### Đổi model database thì tạo migration

```bash
cd backend
uv run alembic revision --autogenerate -m "mô tả ngắn"
uv run alembic upgrade head
```

Alembic autogenerate không phát hiện thay đổi ràng buộc `CHECK`; loại thay đổi này phải tự viết trong migration.

### Kiểm tra trước khi commit

```bash
cd backend && uv run ruff check . && uv run mypy . && uv run pytest
cd frontend && pnpm tsc --noEmit && pnpm lint
```

Test backend chạy trên database dev, nên cần PostgreSQL đang chạy (bước 1). Test tự tạo rồi tự xoá tài khoản tạm.

---

## 5. Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Backend báo không kết nối được database | Kiểm tra `docker compose ps`; cổng 5432 có thể đang bị container PostgreSQL khác chiếm, dừng container đó |
| Frontend báo không gọi được API | Backend có đang chạy ở cổng 8000 không; `CORS_ORIGINS` có chứa địa chỉ frontend không |
| `uvicorn` không nhận code mới | Không dùng `--reload` trên Windows; dừng và chạy lại |
| `pnpm` báo lỗi build script bị bỏ qua | Khai báo gói đó trong `allowBuilds` của `frontend/pnpm-workspace.yaml` |
| Trợ lý bếp không tìm được bản ghi USDA FoodKeeper khi hỏi về bảo quản | Chưa chạy `scripts.ingest_foodkeeper`, hoặc chưa có `GEMINI_API_KEY` |
| Quét ảnh báo vượt giới hạn hoặc quá tải | Gói Gemini miễn phí có hạn mức theo phút và theo ngày; chờ rồi thử lại, hoặc bật billing |
| Lỗi 429 "Too many requests" | Vượt giới hạn theo IP ở mục 3; chờ 1 phút |

---

## 6. Chạy bằng Docker

`backend/Dockerfile` build image cho API (`.env` không được đóng vào image; cấu hình truyền qua biến môi trường lúc chạy). Cấu hình triển khai lên server (compose production, HTTPS, CI/CD) chưa có trong repo.
