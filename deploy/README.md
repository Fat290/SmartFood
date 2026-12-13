# Deploy Smart Food Guardian lên VPS

Một VPS Ubuntu chạy 4 container: **Caddy** (HTTPS), **Postgres + pgvector**, **backend** (FastAPI + ONNX) và **frontend** (Next.js).
Mỗi lần push lên `main`, GitHub Actions kiểm tra code, build 2 image lên GHCR, rồi SSH vào VPS để kéo image mới, chạy migration và khởi động lại.

Những thứ không có trong git, phải tự đưa lên VPS: file `.env` (chứa bí mật) và thư mục `ml/models_onnx/` (model ONNX).

## 1. Chuẩn bị trên máy bạn

1. **Khóa SSH cho GitHub Actions.** Tạo một lần trong PowerShell:
   ```powershell
   ssh-keygen -t ed25519 -f $HOME\.ssh\sfg_deploy -C "sfg-deploy"
   ```
   Khi được hỏi passphrase, bấm Enter hai lần để trống: GitHub Actions không gõ được passphrase.
   `sfg_deploy.pub` là khóa công khai, dùng ở bước 3. `sfg_deploy` là khóa bí mật, chỉ dán vào GitHub secret ở bước 5.
2. **Tên miền.** Vào trang quản lý DNS, thêm **bản ghi A**: tên `@`, giá trị là IP của VPS. Đợi vài phút, rồi kiểm tra bằng `nslookup <tên miền>` xem đã ra đúng IP chưa.

## 2. Cài đặt VPS (chỉ làm một lần)

Đăng nhập bằng tài khoản root mà nhà cung cấp gửi qua email:
```powershell
scp deploy/setup_vps.sh root@<IP>:/root/
ssh root@<IP>
```
## 3. Chạy script cài đặt

Trên VPS, dán **nội dung** file `sfg_deploy.pub` vào giữa hai dấu ngoặc kép:
```bash
bash /root/setup_vps.sh "ssh-ed25519 AAAA... sfg-deploy"
exit
```
Script cài Docker, tạo user `deploy`, mở tường lửa cho 22/80/443, thêm 2 GB swap và tạo thư mục `/home/deploy/sfg`.

Thử đăng nhập bằng user mới: `ssh -i $HOME\.ssh\sfg_deploy deploy@<IP>`.

## 4. Đưa file `.env` và model lên VPS

Chạy trên máy bạn, ở thư mục gốc `d:\DOANTN\apps`:
1. Chép `deploy/.env.prod.example` ra một file mới, ví dụ `d:\sfg.env` (để **ngoài** repo), rồi điền vào:
   - `DOMAIN`: tên miền của bạn, không có `https://`.
   - `POSTGRES_PASSWORD`: chạy `openssl rand -hex 24`.
   - `JWT_SECRET`: chạy `openssl rand -hex 32`.
   - `GEMINI_API_KEY`, `CLOUDINARY_URL`, `GOOGLE_CLIENT_ID`, `VAPID_*`: lấy từ `backend/.env` đang dùng ở máy bạn.
   - `SMTP_USER`, `SMTP_PASSWORD`: địa chỉ Gmail và mật khẩu ứng dụng 16 chữ, viết liền; để trống thì app ẩn "Quên mật khẩu".
2. Chép lên VPS:
   ```powershell
   scp -i $HOME\.ssh\sfg_deploy d:\sfg.env deploy@<IP>:sfg/.env
   scp -i $HOME\.ssh\sfg_deploy -r ml/models_onnx deploy@<IP>:sfg/
   ssh -i $HOME\.ssh\sfg_deploy deploy@<IP> "sed -i 's/\r$//' sfg/.env"
   ```
   Lệnh `sed` xóa ký tự xuống dòng kiểu Windows trong `.env`. Nếu không xóa, mật khẩu sẽ dính thêm một ký tự ẩn.
   Khi đổi model, chạy lại lệnh `scp -r` ở trên: nó ghi đè vào `sfg/models_onnx`.

## 5. Khai báo cho GitHub

Vào repo trên GitHub → **Settings → Secrets and variables → Actions**.

- **Secrets** (tab *Secrets*):
  - `VPS_HOST`: IP của VPS
  - `VPS_USER`: `deploy`
  - `VPS_SSH_KEY`: toàn bộ nội dung file `sfg_deploy`, kể cả dòng `-----BEGIN` và `-----END`
- **Variables** (tab *Variables*):
  - `DOMAIN`: tên miền
  - `GOOGLE_CLIENT_ID`: client id Google (nếu dùng đăng nhập Google)

Khi chưa có biến `DOMAIN`, workflow chỉ kiểm tra code, không deploy.

**Google Cloud Console** → OAuth client → **Authorized JavaScript origins**: thêm `https://<tên miền>`.

## 6. Deploy lần đầu

Push lên `main`, hoặc vào tab **Actions → CI/CD → Run workflow**. Khi bước *Health check* báo xanh thì mở `https://<tên miền>` để xem.

Sau đó nạp dữ liệu cho database mới. Đăng nhập `ssh deploy@<IP>`, rồi chạy:
```bash
cd sfg
docker compose exec backend python -m scripts.seed_data          # danh mục món, ngăn tủ, công thức
docker compose exec backend python -m scripts.ingest_fooddata     # dinh dưỡng USDA (~1 phút)
docker compose exec backend python -m scripts.ingest_foodkeeper   # thời gian bảo quản USDA + embedding (~8 phút, cần Gemini)
docker compose exec backend python -m scripts.seed_demo           # bếp demo: demo@example.com / demo1234
```

## Việc hằng ngày

- **Xem log:** `cd sfg && docker compose logs -f backend`
- **Sao lưu trước buổi demo:** `docker compose exec postgres pg_dump -U sfg sfg > backup_$(date +%F).sql`
- **Khởi động lại:** `docker compose restart backend`
- **Quay về bản cũ:** mỗi image có thêm tag là mã commit. Sửa `:latest` thành `:<sha>` trong `docker-compose.yml` trên VPS, rồi chạy `docker compose up -d`.
