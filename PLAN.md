# SFG — PLAN (MVP, 4 tuần, 1 người)

> Deadline bảo vệ: ~2026-12-09. Bắt đầu: 2026-11-09.
> Trọng tâm chấm điểm: **ML** (huấn luyện, đánh giá, so sánh model) + **app MVP đủ để triển khai**.
> Chiến lược: dồn toàn bộ chuẩn bị dữ liệu + train + export vào **tuần 1** → tuần 2–4 tập trung app với model thật (không cần ONNX stub).
> **P0** = bắt buộc cho bảo vệ. **P1** = làm nếu đúng tiến độ; trễ thì chuyển sang mục Hạn chế.
> Mỗi task chỉ tick `[x]` khi đạt "Xong khi".

## Phạm vi đã cắt / hoãn (ghi vào phần Hạn chế & Hướng phát triển của báo cáo)

- Pineapple: không có trong Roboflow, loại khỏi classifier. Orange chỉ có 3 box trong Roboflow → YOLO gần như không nhận ra cam.
- Tươi/hỏng bằng classifier chỉ cho 7 loại; món khác dùng vision-LLM fallback quyết định trạng thái (lời khuyên vẫn là logic cứng). Ghi vào Hạn chế.
- Object storage (MinIO/R2) → lưu ảnh trên ổ đĩa local qua một interface storage nhỏ (đổi sang S3 sau).
- Redis queue → FastAPI `BackgroundTasks` + polling trạng thái job.
- Hoãn: Google login, Household nhiều thành viên (UC10), Web Push VAPID, gợi ý món ăn (UC7), theo dõi trạng thái theo thời gian (UC8), PWA offline.

## Tuần 1 (09/11–15/11): Dữ liệu + train + export toàn bộ model

Ngày 1–2: chuẩn bị dữ liệu (chặn mọi job train).

- [x] **ML-1.1 (P0)** `ml/scripts/audit_roboflow.py`: đếm ảnh/split, số box mỗi lớp (chú ý Papaya, Bitter Gourd), pHash trùng lặp, lưới 50 ảnh mẫu có bbox.
  - Xong khi: có `ml/reports/audit_roboflow.md` + ảnh mẫu; ghi số liệu thật vào MEMORY.md.
- [x] **ML-1.2 (P0)** Cell `04` trong `ml/scripts/01_data_and_yolo.ipynb`: giữ cả 120 lớp Roboflow (YOLO nhận diện mọi thực phẩm), giữ split gốc, ghi `freshness_routing.json` (7 lớp Roboflow → food của classifier).
  - Xong khi: `data.yaml` đủ 120 lớp; assert 7 lớp định tuyến có trong `names` và mọi class id hợp lệ; in số ảnh/box mỗi split.
- [x] **ML-1.3 (P0)** `ml/scripts/prepare_agrifresh.py`: chuẩn hoá tên thư mục → `(food_type, state)`, `(x-y)` vào metadata CSV, dedup pHash, group-aware split.
  - Xong khi: CSV metadata + split; kiểm tra 0 nhóm pHash nằm ở 2 split; ghi số liệu thật vào MEMORY.md.

Ngày 3–6: chạy song song trên Kaggle/Colab (YOLO 1 notebook, classifier 1 notebook khác).

- [x] **ML-2.1 (P0)** Train YOLO11s **và** YOLOv8s (imgsz=640, `close_mosaic`, cùng seed/epochs).
  - Xong khi: bảng so sánh mAP50, mAP50-95, AP từng lớp, tốc độ suy luận; PR curve + confusion matrix.
- [ ] **ML-2.2 (P0)** Train EfficientNet-B0, ResNet18, MobileNetV3 (3 trạng thái, 1 model chung), 2 giai đoạn freeze/unfreeze, class weights, crop jitter giả lập bbox YOLO, chỉ jitter sáng/tương phản nhẹ, early stopping theo val Macro F1; sau đó CE vs CORAL trên backbone tốt nhất.
  - Xong khi: bảng so sánh Macro F1, QWK, số tham số, latency CPU; MEMORY.md chốt model + loss.

Ngày 7: calibration + export.

- [ ] **ML-2.3 (P0)** Temperature scaling (ECE trước/sau), chọn ngưỡng confidence HITL, export ONNX 2 model + `manifest.json` (version, seed, dataset hash, metrics, temperature, threshold) vào `ml/models_onnx/`.
  - Xong khi: ONNX Runtime khớp PyTorch (assert sai số nhỏ); manifest đầy đủ.

Song song cả tuần 1–2 (việc tay, không cần GPU):

- [ ] **DATA-1.4 (P0)** Chụp ~100 ảnh tủ lạnh thật (7 loại, đủ 3 trạng thái, nhiều góc/ánh sáng), gán bbox + state.
  - Xong khi: tập `fridge_test` (YOLO format + CSV state); KHÔNG dùng để train.

## Tuần 2 (16/11–22/11): Backend lõi với model thật

- [x] **backend-3.1 (P0)** Chốt 1 package root (hiện có cả `backend/app/` và `backend/src/backend/`), `core/config.py` (pydantic-settings), `GET /api/v1/health`, Alembic, compose dùng `pgvector/pgvector:pg16`. (2026-11-19: root `backend/app/`, module `app/modules/<context>/{domain,application,infrastructure,interfaces}`, 18 bảng + seed, ruff/mypy/pytest pass.)
  - Xong khi: `docker compose up` chạy; `uv run ruff check . && uv run mypy . && uv run pytest` pass.
- [x] **identity-3.4 (P0)** Đăng ký/đăng nhập email+password, JWT; cờ consent lưu crop (UC14). (2026-11-20: màn đăng nhập + AuthGate, Google sign-in (chờ Client ID), Settings có consent; test `tests/test_households.py`.)
  - Xong khi: test đăng ký → login → gọi endpoint có auth.
- [ ] **backend-3.2 (P0)** (2026-11-19: luồng chạy với Gemini thay ONNX, xem Đợt B; còn thay bằng ONNX khi ML-2.3 xong) Recognition với ONNX thật: upload → xoá EXIF → lưu local → job `BackgroundTasks` → YOLO → crop → classifier → polling `GET /jobs/{id}`; ngưỡng HITL đọc từ manifest, confidence thấp hoặc lớp không hỗ trợ → `needs_confirmation=true`; endpoint sửa nhãn (UC11) ghi log correction.
  - Xong khi: test e2e với ảnh mẫu thật; test ảnh lưu không còn EXIF; test nhánh confidence thấp.
- [x] **inventory-3.5 (P0)** CRUD item theo zone (Fridge/Freezer/Room Temp), sắp xếp khẩn (Rotten > Semi-Fresh > sắp hết hạn) (UC3), outcome consumed/discarded (UC5, UC9). (2026-11-19: + storage tree, catalog, tiêu thụ một phần, `GET /inventory/summary`; frontend Inventory/Overview/Calendar dùng API thật qua TanStack Query.)
- [x] **Đợt B (vision, xong 2026-11-19):** `/vision/scans` (upload, list, get, confirm) chạy thật với `gemini-4-hydrogen` + Cloudinary; mock khi trống `GEMINI_API_KEY`, lưu local `backend/media/` khi trống `CLOUDINARY_URL`; đồ khô `freshness_label` NULL; tab Scanner nối API (polling, xác nhận từng món, chọn ngăn); Scan History dùng lịch sử thật. Chưa: crop cho retrain (UC14), YOLO/classifier ONNX sau interface `ObjectDetector` / `FreshnessClassifier`. Mô tả gốc: `POST /vision/scans` (UploadFile, xoá EXIF, lưu Cloudinary qua interface `ImageStorage`, cần `CLOUDINARY_URL`), chạy nền `BackgroundTasks` + polling `GET /vision/scans/{id}`; `AIModule` có interface cho YOLO/classifier, tạm thời Gemini làm cả nhận diện + tên + trạng thái (JSON schema cố định, bbox 0-1, `state_source=vision_llm`, mọi món `needs_confirmation=true`), mock khi thiếu API key; `POST /vision/scans/{id}/confirm` tạo entries có `source_assessment_id`. Cần chốt: model Gemini, cách lưu đồ khô (`freshness_label` NULL hay thêm `Unknown` vào CHECK).
- [x] **Đợt C (xong 2026-11-19, trừ dữ liệu FoodKeeper):** `/advisory/predictions/calculate`, `/advisory/calendar`, `/advisory/notifications` (+ mark read; APScheduler mỗi giờ, chỉ trong app), `/advisory/rag/ask` (gemini-embedding-2 768 + gemini-4-hydrogen, guardrail trích dẫn + disclaimer, từ chối khi không có nguồn), `/recipes/suggest` (9 công thức, styles/base_servings); confirm scan tự tính hạn. Frontend: Recipe Wizard gọi API, chuông thông báo có panel, thẻ Storage Q&A. **Còn:** người dùng tải FoodKeeper JSON vào `backend/data/foodkeeper.json` rồi chạy `uv run python -m scripts.ingest_foodkeeper` (in bảng ánh xạ món -> bản ghi, kiểm tra cấu trúc file); tới lúc đó hạn dùng là `catalog_default` và RAG luôn từ chối. Mô tả gốc: dự đoán hạn bằng bảng tra (loại × zone, FoodKeeper), không công thức nhiệt độ tự chế; Semi-Fresh/Rotten không có số ngày; lịch theo tháng; notifications; RAG chỉ là khung tới khi nạp FoodKeeper + chọn embedding; `POST /recipes/suggest` cần thêm cột `styles` JSONB + `base_servings` cho `recipes`, không dùng món Spoiled.
  - Xong khi: test thứ tự sắp xếp + test outcome.
- [ ] **ML-2.4 (P0)** Đánh giá end-to-end detect → crop → freshness trên `fridge_test` (domain shift) + Grad-CAM vài mẫu. Làm ngay khi DATA-1.4 xong.
  - Xong khi: bảng test gốc vs `fridge_test` cho báo cáo.

## Tuần 3 (23/11–29/11): Advisory + frontend chính

- [ ] **advisory-3.3a (P0)** FoodKeeper JSON: shelf-life rule-based theo loại + zone. Rotten → luôn khuyên bỏ; Semi-Fresh → khuyên dùng sớm, không hứa số ngày (logic cứng).
  - Xong khi: test các nhánh Rotten/Semi-Fresh/Fresh.
- [ ] **frontend-4.1 (P0)** Tailwind + shadcn theo DESIGN.md, TanStack Query, script sinh TS client từ `/openapi.json`.
  - Xong khi: `pnpm gen:api` sinh types; `pnpm tsc --noEmit` pass.
- [ ] **frontend-4.2 (P0)** UC1: chụp/tải ảnh, nén `<canvas>`, overlay bbox + badge state + confidence, sửa tay, bắt buộc xác nhận khi `needs_confirmation`.
  - Xong khi: luồng thật chạy trên điện thoại.
- [ ] **frontend-4.3 (P0)** Màn tồn kho ưu tiên (UC3), ghi outcome, hiển thị advisory.

## Tuần 4 (30/11–06/12): Tính năng bổ sung, deploy, báo cáo

- [x] **notification-3.6 (P1)** APScheduler quét item sắp hỏng → thông báo trong app + email (UC4). (2026-11-20: trong app + Web Push VAPID; email bỏ theo quyết định người dùng; thêm `recheck_reminder`.)
- [x] **extra-2026-11-20** (người dùng thêm): UC10 Household, UC8 lịch sử trạng thái + kiểm tra lại, UC14 lưu crop, danh sách đi chợ, mã vạch (Open Food Facts), báo cáo lãng phí + CSV, PWA (manifest + service worker), i18n VI/EN (next-intl, phía client).
  - Xong khi: test scheduler tạo notification đúng item.
- [x] **extra-2026-11-22** (người dùng thêm): Thực đơn tuần `POST /recipes/plan` (`plan_week` trong `backend/app/modules/advisory/domain/recipes.py`, tab Recipes → "Thực đơn tuần", `frontend/src/components/ui/MealPlan.tsx`); bảo mật: `backend/.dockerignore`, giới hạn đăng ký theo IP + trần scan/chat toàn server (`REGISTER_HOURLY_LIMIT`, `SCAN_SERVER_DAILY_LIMIT`, `CHAT_SERVER_DAILY_LIMIT`; deploy phải đặt `FORWARDED_ALLOW_IPS`). Chưa xem trên trình duyệt.
- [ ] **advisory-3.3b (P1)** RAG pgvector + LLM API trả phí: chỉ trả lời có trích dẫn FoodKeeper + disclaimer; không có trích dẫn → chặn.
  - Xong khi: test guardrail không phụ thuộc output LLM.
- [ ] **frontend-4.4 (P1)** 3D tủ lạnh R3F + GSAP (fallback: grid 2D theo zone).
- [ ] **deploy-5.0 (P0)** Chuẩn bị CI/CD trên VPS (làm được trước khi có VPS; khảo sát ngày 2026-11-19: chỉ frontend deploy được, `pnpm build` pass, mọi file `.py` trong `backend/app/` đang rỗng).
  - [x] `.gitignore` gốc loại `data/` (FoodClass2 85k ảnh), `ml/kaggle_outputs*` (~440 MB), `node_modules/`, `.venv/`, `.env`; `git init` + commit đầu. (2026-11-22: monorepo ở gốc, nhánh `main`, commit `0739537`, 321 file; bỏ `.git` rỗng của backend/frontend; skill bên thứ ba cài lại từ `skills-lock.json`; chưa có remote.)
  - [x] File lạ ở gốc: `main.py` chuyển thành `ml/scripts/try_yoloworld.py`; xoá `package.json`, `pnpm-lock.yaml`, `node_modules/`, `check_buttons.py` (người dùng chọn, 2026-11-22).
  - [ ] Frontend: `output: "standalone"` trong `frontend/next.config.ts` + `frontend/Dockerfile`.
  - [ ] `docker-compose.prod.yml`: frontend + Postgres `pgvector/pgvector:pg16` (KHÔNG mở cổng 5432 ra ngoài, mật khẩu từ `.env`) + Caddy (HTTPS tự động); `.env.example`. `docker-compose.yml` hiện tại chỉ cho dev (mở 5432, mật khẩu cứng `postgrespassword`).
  - [ ] `backend/Dockerfile`: ghim phiên bản `uv` (đang `uv:latest`); thêm backend vào compose khi backend-3.1 có `/api/v1/health`.
  - [ ] Quyết định cách đưa ONNX lên server (`ml/models_onnx/` đang trống): commit thẳng hay tải từ GitHub Release lúc deploy.
  - [ ] GitHub Actions: lint + `tsc` + build → image lên GHCR → SSH `docker compose pull && up -d`.
  - [ ] Script dựng VPS: cài Docker, ufw chỉ mở 22/80/443, user deploy.
  - Người dùng chuẩn bị: VPS Ubuntu 24.04 (2 vCPU / 4 GB, đặt ở VN hoặc Singapore), domain trỏ bản ghi A về VPS (camera + PWA trên điện thoại cần HTTPS), repo GitHub; tự thêm secret `host` / `user` / SSH key (không gửi private key cho Claude).
  - Xong khi: push lên `main` tự deploy frontend qua HTTPS; mở được trên điện thoại thật.
- [ ] **deploy-5.1 (P0)** Deploy demo (backend + DB + frontend), 3–5 người dùng thử.
- [ ] **report-5.2 (P0)** Báo cáo + slide: kiến trúc, bảng so sánh model, domain shift, hạn chế; video demo dự phòng.
- Buffer 07/12–09/12: sửa lỗi, tập bảo vệ.

## Phụ thuộc & rủi ro

- ML-2.1/2.2 ← ML-1.1–1.3 (dữ liệu sạch phải xong trong 2 ngày đầu).
- backend-3.2 ← ML-2.3 (ONNX + manifest xong cuối tuần 1).
- ML-2.4 ← DATA-1.4 (phải xong trước cuối tuần 2).
- frontend-4.x ← OpenAPI backend (chạy `gen:api` sau mỗi thay đổi schema).
- Rủi ro tuần 1: 5 model + 1 thí nghiệm CORAL trong ~4 ngày, phụ thuộc quota GPU Kaggle (~30h/tuần). Nếu tới ngày 6 chưa xong → ưu tiên YOLO11s + EfficientNet-B0 để export, các model so sánh chạy tiếp sang tuần 2 (không chặn backend).
- Cuối mỗi tuần nếu trễ > 2 ngày → chuyển một task P1 sang Hạn chế, không cắt P0 của ML.

## Handoff

> Cập nhật: 2026-11-22 (phiên làm ngày 2026-11-21). Một phiên dài, không đụng ML: rà soát + sửa lỗi/bảo mật/hiệu năng, dựng lại hỏi đáp thành Trợ lý bếp (Gemini tool calling + USDA FoodKeeper + USDA FoodData Central), trang Thông báo mới, căn bếp 3D làm hero, Fridge Preservation Studio thay tab Inventory, sửa 9 lỗi theo review. ML (notebook 02, ML-2.2/2.3) vẫn KHÔNG tiến triển.

### Đã làm

- **Rà soát (ponytail-audit) + sửa 7 mục:**
  - Google sign-in gộp vào tài khoản mật khẩu thì xoá `password_hash` (chống chiếm tài khoản trước, `backend/app/modules/identity/application/use_cases.py`).
  - Tham gia gia đình khác thì chuyển cả danh sách đi chợ (`SqlStorageRepository.move_stock`).
  - Ảnh upload: `clean_image` chạy `asyncio.to_thread`, chặn > 50 MP từ header, bắt `DecompressionBombError` (`recognition/infrastructure/images.py`).
  - Giới hạn request trong RAM `backend/app/core/rate_limit.py`: quét 30/ngày (`SCAN_DAILY_LIMIT`), chat 50/ngày (`CHAT_DAILY_LIMIT`), đăng nhập 10 lần/15 phút mỗi email, mã mời 10 lần/giờ mỗi user. Chỉ đúng với 1 tiến trình (`shortcut:`).
  - Múi giờ: setting `TIMEZONE=Asia/Ho_Chi_Minh` (`time.tzset` trên Linux + `server_settings.timezone` của asyncpg, `app/core/config.py`, `app/core/db.py`).
  - Frontend: `ScanParticles` không còn chạy lại (`NO_BOXES`); canvas 3D `frameloop="demand"` + `invalidate()`.
- **Trợ lý bếp (thay `/advisory/rag/ask`, đã xoá endpoint cũ, `GeminiAnswerer`, `rag.check`):**
  - API `/assistant/conversations` (GET, POST), `/assistant/conversations/{id}` (GET, DELETE), `POST /assistant/conversations/{id}/messages` trả SSE (`fastapi.sse.EventSourceResponse`): sự kiện `delta` / `tool` / `done` / `error`. File: `advisory/interfaces/assistant_router.py`, `assistant_schemas.py`, `application/assistant.py`, `infrastructure/assistant_ai.py`, `assistant_repository.py`, `domain/assistant.py`.
  - Gemini (`gemini-3.1-flash-lite`) gọi công cụ, vòng tay có streaming, tối đa 5 vòng, tự thử lại 503 (2 s, 5 s). Công cụ: `get_kitchen` (kèm bản ghi FoodKeeper từng món còn tươi), `lookup_storage`, `lookup_nutrition`, `suggest_recipes`, `get_shopping_list`, `propose_shopping_items`, `propose_profile_update` (chỉ đề xuất, người dùng bấm mới ghi).
  - Guardrail cố định `domain/assistant.py check_reply`: câu có số ngày bảo quản phải trích FoodKeeper/kho, câu có kcal/g/mg phải trích FoodData Central, không thì gỡ; bỏ qua "100 g"; dòng gạch đầu dòng dùng nguồn của câu dẫn. Món Dùng sớm/Đã hỏng không có thời gian bảo quản; món Đã hỏng có `notices` cố định. `CLAUDE.md` rule 1 + `backend/CLAUDE.md` đã sửa theo quyết định "tách 2 loại".
  - Bảng mới `chat_conversations`, `chat_messages`, `nutrition_foods` (migration `bcf54ec1fef0`, có `pg_trgm`). Script `uv run python -m scripts.ingest_fooddata` tải FoodData Central Foundation (2026-10-29) + SR Legacy (2018-04) vào `backend/data/fooddata/` và nạp 8.217 món (16 chỉ số / 100 g). Tìm theo từ nguyên vẹn + ưu tiên tên bắt đầu bằng từ đầu (`assistant_repository.nutrition`).
  - Hồ sơ bếp thêm `allergies`, `goals` (không lưu tình trạng sức khoẻ); Settings có mục "Hồ sơ dinh dưỡng".
  - Frontend `frontend/src/components/ui/KitchenAssistant.tsx`: nút nổi, desktop panel non-modal / điện thoại modal toàn màn hình, danh sách cuộc trò chuyện, SSE qua `assistantSendMessage` với `sseMaxRetryAttempts: 1`, chip nguồn, thông báo đồ hỏng, nút đề xuất. `sfg.chat` xoá khi đăng xuất.
  - Đã chạy thật với Gemini: câu về kho ~11 s, "100 g ức gà" → 22,5 g đạm / 112 kcal có nguồn FDC, "dị ứng tôm" → đề xuất lưu hồ sơ (bấm lưu thì `allergies: ["tôm"]`).
- **Thông báo:** `frontend/src/components/ui/NotificationsSheet.tsx` (nhóm Đã hỏng → Dùng sớm → Sắp đến hạn → Kiểm tra lại → Đã xử lý, mỗi món một thẻ, nút Đã bỏ đi / Đã dùng / Vẫn dùng được / Đã hỏng rồi / Xem), chuông hiện số; `POST /advisory/notifications/read-all`. `relativeTime` dùng `useNow`.
- **Căn bếp hero + hiệu năng:** Overview split 60% (`useSceneStore`), điện thoại 52dvh có pin; bỏ `backdrop-filter` ở `card` (`dialog .card` nền 0.97), bỏ transition `flex-basis`, `Environment` bằng `Lightformer` (không tải HDR CDN), `compileAsync` trước khi camera bay. Đo headless: chuyển 3 tab 13 → 7 khung khựng (1.452 → ~700 ms); chuyến bay intro không còn khung khựng.
- **Fridge Preservation Studio (tab Inventory):** `frontend/src/components/fridge/` (`FridgeStudio`, `HealthCard`, `ExpiringPriority`, `InventoryList`, `PreservationInspector`, `CompartmentBar`, `compartments.ts`); `COMPARTMENTS` trong `useSceneStore` (pin 01 Ngăn đông, 02 Ngăn mát, 03 Ngăn rau củ, 04 Cánh tủ, camera + mở cửa/ngăn kéo); ngăn thật "Door Shelf" 7°C (`DEFAULT_STORAGE` + migration `b2f9165ae420`); `GET /advisory/entries/{id}/storage` (đọc FoodKeeper theo ngăn, `zone_advice` trong `shelf_life.py`). Component `FridgeInventory` cũ đã xoá (giữ `foodIcon`, `useShelfLife`, `FRESH_DOT`). `frontend/DESIGN.md` đã cập nhật.
- **Sửa 9 lỗi theo review:** khoá dòng `with_for_update(of=InventoryEntry)` khi consume/discard (`tests/test_inventory_concurrency.py`, đã chứng minh test fail khi tắt lock); CHECK `quantity >= 0` (migration `5d5af03b5c06`, head hiện tại); `notified_since` một query; `WasteReport` tải CSV qua `inventoryWasteReportCsv(parseAs: "blob")` (thử trình duyệt OK); `EntryUpdate.quantity` `gt=0`; `tabular-nums`; vùng bấm ≥ 44 px.
- **Kiểm chứng cuối:** backend `ruff` + `mypy` + `pytest` 44 passed, `alembic check` sạch; frontend `pnpm tsc --noEmit` + `pnpm lint` sạch; console trình duyệt không lỗi (chỉ cảnh báo deprecation `THREE.Clock`).

### Chưa làm (theo ưu tiên)

1. **ML-2.2 + ML-2.3** (`ml/scripts/02_classifier.ipynb` trên Kaggle) → ONNX + `manifest.json` → tầng ONNX sau `ObjectDetector` / `FreshnessClassifier`; DATA-1.4 → ML-2.4. Trọng tâm chấm điểm, đang trễ (bảo vệ ~2026-12-09).
2. **deploy-5.0** + việc mới: `.gitignore` thêm `backend/data/fooddata/*.zip`; sau `alembic upgrade head` chạy `scripts.ingest_fooddata` và `scripts.ingest_foodkeeper` (hoặc dump/restore 2 bảng); `backend/data/foodkeeper.json` phải có trên server (đọc lúc chạy); đặt `TIMEZONE`; chạy 1 tiến trình uvicorn (bộ giới hạn ở RAM); bật billing Gemini trước demo (free tier 503 liên tục ngày 2026-11-21, mỗi tin nhắn chat 2–3 request).
3. **Figma:** chạy `/mcp` xác thực Figma, rồi dựng frame `02_Fridge_Preservation_Studio`, trang Thông báo, Trợ lý bếp, Settings "Hồ sơ dinh dưỡng" (file `ZSNXwlXQOfMcsNOXrbz0Sj`).
4. **Chưa thử trên giao diện:** nút Dùng bớt / Dùng hết / Bỏ / Chuyển ngăn của studio, nút xử lý trong trang Thông báo (API đã có test); ảnh điện thoại của studio sau lần sửa bố cục cuối; điện thoại thật. Camera ngăn đông: mặt trước ngăn kéo còn che một phần.
5. Chữ tiếng Anh từ server: câu từ chối/quá tải của trợ lý, nội dung nguồn FoodKeeper/FDC và nguồn "Kho của bạn", câu thông báo gốc.
6. Từ trước, vẫn mở: token localStorage → cookie httpOnly; `VAPID_SUBJECT`; tải notebook 01 bản đã chạy; mục Hạn chế của báo cáo (thêm: tầng nhận diện tạm Gemini, bộ giới hạn theo tiến trình, trợ lý chỉ tra FDC bằng tên tiếng Anh, món Việt đặc thù không có trong USDA).

### Chưa chốt

- Nguồn công thức món Việt (người dùng để pending: seed tự viết hay TheMealDB 27 món tiếng Anh).
- Bật billing Gemini trước demo.
- Giao diện không còn kính mờ (đổi để giảm giật, đã ghi DESIGN.md): người dùng chưa duyệt bằng mắt.
- Thumbnail trong studio là icon (Claude chọn vì một ảnh scan chứa nhiều món, không có bbox theo món).
- Từ trước: "tự học mã vạch"; tên món/công thức tiếng Việt; ngôn ngữ mặc định; có lưu ảnh "kiểm tra lại"; hướng YOLO; `MIN_SIMILARITY`; class weights CORAL; Hamming ≤ 6 / HITL ≥ 0.95.

### Bắt đầu phiên sau

1. Đọc `## Handoff` này và `MEMORY.md` mục `## 2026-11-22`, tóm tắt 2–3 dòng, rồi hỏi người dùng (AskUserQuestion): (a) notebook 02 đã chạy chưa (có thì tải output về đọc số liệu ML-2.2/2.3); (b) việc tiếp: ML-2.2/2.3 + tầng ONNX, deploy-5.0, hay Figma (nếu đã `/mcp`); (c) bật billing Gemini chưa.
2. Chạy stack: Docker Desktop → `docker compose up -d postgres` (thư mục gốc) → `cd backend && uv run alembic upgrade head` (head `5d5af03b5c06`) → nếu DB mới: `uv run python -m scripts.seed_data`, `uv run python -m scripts.ingest_fooddata`, `uv run python -m scripts.ingest_foodkeeper` → `uv run uvicorn app.main:app --port 8000` (KHÔNG dùng `--reload` trên Windows: hay kẹt) → `cd frontend && pnpm dev`. Sau mỗi lần đổi schema backend: `cd frontend && pnpm gen:api`.
3. Kiểm tra trước khi kết thúc: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest`; `cd frontend && pnpm tsc --noEmit && pnpm lint`.
