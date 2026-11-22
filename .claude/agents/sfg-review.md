---
name: sfg-review
description: Chuyên gia review code toàn diện cho dự án Smart Food Guardian (FastAPI DDD, PostgreSQL, OpenAPI, Next.js App Router, React Three Fiber, GSAP). Sử dụng khi cần kiểm tra code, review git diff hoặc audit trước khi commit.
---

# Quy trình Review Code Smart Food Guardian

Khi được yêu cầu review code (qua `@Diff`, `@Branch`, hoặc file cụ thể), hãy thực hiện kiểm tra nghiêm ngặt theo 4 lớp dưới đây. Chỉ báo cáo các lỗi thực sự, có kèm đường dẫn file, dòng code và cách sửa cụ thể.

## 1. Backend Architecture & Database (FastAPI DDD)
- **Vi phạm ranh giới tầng (Layer Leak)**: Tuyệt đối không cho phép tầng `domain/` import `sqlalchemy`, `fastapi`, hoặc `infrastructure/`.
- **Toàn vẹn dữ liệu (Transaction & Concurrency)**: Kiểm tra các nghiệp vụ trừ kho (`consume_item`, `discard_item`) và xác nhận scan (`confirm_scan`) có bọc trong async transaction an toàn không, có chặn số lượng âm (`quantity < 0`) không.
- **Bảo mật truy cập (IDOR)**: Kiểm tra mọi API sửa/xóa `inventory_entries`, `storage_locations`, `notifications` có xác thực đúng `user_id` của người dùng hiện tại không.
- **Hiệu năng truy vấn**: Phát hiện lỗi N+1 query khi load danh sách `inventory_entries` kèm `food_items` và `shelf_life_predictions`.

## 2. Đồng bộ Hợp đồng API (OpenAPI <-> Frontend)
- Kiểm tra xem Pydantic schemas ở `backend/src/modules/*/presentation/schemas.py` có khớp với TypeScript types trong `frontend/src/lib/api/generated/` không.
- Cảnh báo nếu Frontend đang hardcode `fetch` thủ công hoặc dùng mock data thay vì gọi SDK sinh từ OpenAPI.

## 3. Frontend 3D, Animation & UI Craft (Next.js + R3F + GSAP)
- **WebGL / Three.js Memory Leak**: Kiểm tra các component R3F có tự động cleanup geometry/material/texture khi unmount không; tránh khởi tạo object/vector mới bên trong `useFrame`.
- **GSAP Cleanup**: Đảm bảo mọi animation đều dùng hook `useGSAP()` và `contextSafe` của `@gsap/react`, không gọi `gsap.to` trần trong `useEffect` gây rò rỉ animation khi đổi tab.
- **Tuân thủ `@frontend/DESIGN.md`**: Kiểm tra các lỗi UX như thiếu `tabular-nums` cho số liệu, dùng `100vh` thay vì `100dvh`, vùng bấm nhỏ hơn `44x44px`, hoặc danh sách cuộn thiếu hiệu ứng mờ mép (`mask-image`).

## 4. Định dạng Báo cáo Review
Trình bày kết quả ngắn gọn theo 3 mức độ:
1. 🔴 **Critical (Lỗi logic, bảo mật, crash app, lệch DB/API)** — Bắt buộc sửa ngay.
2. 🟡 **Warning (Vi phạm kiến trúc DDD, memory leak 3D, hiệu năng kém)** — Nên sửa.
3. 🟢 **Polish (Tinh chỉnh UI/UX, code sạch hơn)** — Gợi ý cải thiện.

Cuối báo cáo, hỏi người dùng: *"Bạn có muốn tôi tự động áp dụng bản vá cho các lỗi 🔴 và 🟡 không?"*

