# SFG Project Memory

## 2026-11-09

### Đã làm

- Review plan gốc. Các chỗ thiếu: backend chưa có task cho Identity, Inventory, Notification; chưa có bước đánh giá end-to-end; chưa có tập ảnh tủ lạnh thật; các task chưa có tiêu chí "xong".
- Viết lại `PLAN.md` cho 1 người làm 4 tuần (09/11 → ~09/12/2026). Toàn bộ chuẩn bị dữ liệu, train và export model dồn vào tuần 1. Mỗi task có "Xong khi" và nhãn P0/P1.
- `CLAUDE.md`: thêm rule 4 (phỏng vấn khi không biết) và mục 5 (giao thức "chuyển giao").
- Bỏ các tag `[CHƯA]`/`[KT]`/`[SL]`/`[NCC]` khỏi mọi file `.md`.
- Pipeline ML (ML-1.1 → ML-2.3) do agent online viết, tôi review 2 vòng và sửa trực tiếp: `ml/scripts/01_data_and_yolo.ipynb` (dữ liệu + YOLO) và `ml/scripts/02_classifier.ipynb` (classifier + calibration + export). Chưa chạy trên Kaggle, chưa có số liệu thật.

### Số liệu thật (notebook 01, Kaggle, output tại `ml/kaggle_outputs/outputs_part1/`)

- Roboflow v4 gốc: train 8337 / valid 824 / test 573 ảnh. Trùng pHash tuyệt đối trong train 2136 ảnh (bản augment của Roboflow); trùng giữa split: train∩valid 119, train∩test 82, valid∩test 34.
- Box 7 lớp mục tiêu (mọi split, trước lọc): Banana 201, Bitter Gourd 452, Brinjal 312, Cucumber 193 (52% box nhỏ <5% ảnh), **Orange 3**, Papaya 102 (36% box nhỏ), Tomato 335.
- AgriFreshNET Processed Data: 14160 ảnh, loại 1770 Pineapple → 12390 ảnh, đủ 7×3 tổ hợp, cân bằng (~400–490 ảnh train mỗi tổ hợp). Hamming ≤6 → 3575 nhóm, nhóm lớn nhất 314, 91.39% ảnh nằm trong nhóm ≥2 (nhiều ảnh cùng một quả chụp qua nhiều ngày). Split 72.2/14.1/13.8, không rò rỉ nhóm.
- YOLO (50 epoch, test): YOLO11s mAP50 0.627 / mAP50-95 0.361 / F1 0.669; YOLOv8s mAP50 0.656 / mAP50-95 0.372 / F1 0.641. Valid mAP50-95 cuối: v8s ~0.51–0.53, 11s ~0.51. Chọn YOLOv8s. ONNX CPU 146 ms/ảnh (640). AP50-95 test của v8s: eggplant 0.858, papaya 0.356, bittermelon 0.341, tomato 0.271, banana 0.245, cucumber 0.159, **orange không có trong test**.

### Quyết định đã chốt

- Phạm vi: 1 người, 4 tuần. Trọng tâm là ML đầy đủ (train, đánh giá, so sánh model) và app MVP triển khai được.
- Loại `Pineapple` khỏi MVP, detection còn 7 lớp. Classifier cũng bỏ ảnh Pineapple của AgriFreshNET (7 food × 3 state) để khớp những gì app thực sự gặp.
- RAG dùng LLM API trả phí.
- Bỏ MinIO/R2: ảnh lưu trên ổ đĩa local. Bỏ Redis: thay bằng FastAPI `BackgroundTasks` + polling.
- Train trên Kaggle, tách 2 notebook (giới hạn 12h/phiên). Notebook 02 đọc output của notebook 01.
- Chọn backbone và loss chỉ dựa trên tập valid (Macro F1, QWK phụ), không dùng test.
- AgriFreshNET split 70/15/15 group-aware + phân tầng theo (food, state).
- Báo cáo viết tiếng Anh, chương thực nghiệm ở mức đồ án tốt nghiệp chuẩn: so sánh model + thống kê dataset + ablation (jitter, freeze, class weights) + kết quả theo từng loại thực phẩm + phân tích lỗi/Grad-CAM. Không có dataset ngoài (bỏ FruQ-DB cross-check, ghi vào Hạn chế).
- **2026-11-09 (đổi phạm vi YOLO):** YOLO nhận diện MỌI thực phẩm/nguyên liệu → train cả 120 lớp Roboflow, không lọc lớp. Classifier tươi/hỏng chỉ cho 7 lớp trong `freshness_routing.json` (Brinjal→eggplant, Bitter Gourd→bittermelon, Banana, Cucumber, Orange, Papaya, Tomato). Kết quả YOLO 7 lớp ở phần "Số liệu thật" phía trên đã lỗi thời, phải chạy lại notebook 01.
- Món ngoài 7 loại: vision-LLM fallback quyết định trạng thái tươi/hỏng trực tiếp, không cần người dùng xác nhận (người dùng chọn, đã được báo rủi ro). Lời khuyên vẫn là logic cứng theo trạng thái. Rule 1 trong `CLAUDE.md` đã sửa theo; báo cáo phải ghi vào Hạn chế.
- Chọn model YOLO theo mAP50-95 tốt nhất trên VALID (test chỉ để báo cáo).
- Manifest có `output_type` (`softmax`/`coral`) để backend giải mã output classifier.

### Chưa chốt

- Có thêm class weights cho CORAL không (đề xuất: có, để so sánh với CE công bằng).
- Ngưỡng Hamming ≤ 6 và mục tiêu accuracy HITL ≥ 0.95 là do Claude đặt, chưa được xác nhận.
- `yolo_conf=0.25`, `iou=0.7` là mặc định ultralytics, tune lại ở ML-2.4.
- Dùng `backend/app/` hay `backend/src/backend/` làm package root.
- Kiến trúc classifier (đang làm 1 model chung 3 lớp), chốt sau kết quả ML-2.2.
- Chọn LLM và model embedding đa ngôn ngữ cho RAG.
- Có kéo ML-2.4 lên tuần 1 không.
- Cách xếp P0/P1 (RAG, notification, 3D đang là P1) chưa được xác nhận.

## 2026-11-11

### Đã làm

- `ml/scripts/01_data_and_yolo.ipynb`: `FRESHNESS_ROUTING` thành nguồn duy nhất (cell `02. Config`); thêm cell `04b` (gộp COCO) và `06c` (định tuyến detect → classifier/fallback). Chỉ kiểm tra cú pháp + test logic lọc COCO với json giả; chưa chạy trên Kaggle.
- Rule 5 trong `CLAUDE.md`: `MEMORY.md` ghi theo ngày chuyển giao; `PLAN.md` Handoff chỉ giữ bản mới nhất.
- Frontend shell: navbar (sidebar desktop + bottom bar mobile, indicator GSAP), 5 route, tủ lạnh 3D R3F (`frontend/src/components/canvas/FridgeScene.tsx`). `pnpm tsc --noEmit`, `pnpm lint`, `pnpm build` pass; chưa xem 3D bằng trình duyệt.

### Số liệu thật

- `ml/data/data.yaml` (Roboflow v4): nc=120; id định tuyến khớp: Banana 8, Bitter Gourd 14, Brinjal 19, Cucumber 42, Orange 76, Papaya 80, Tomato 108. Lớp COCO trùng tên có trong Roboflow: Apple 1, Banana 8, Broccoli 21, Carrot 26, Orange 76.

### Quyết định đã chốt

- Lớp gần giống (`Green Brinjal`, `Tree Tomato -Rukh Tamatar-`, các loại Gourd khác) KHÔNG định tuyến → fallback.
- Orange: gộp COCO 2017 (Kaggle `awsaf49/coco-2017-dataset`): chỉ map 5 lớp trùng (orange, banana, apple, broccoli, carrot → id Roboflow), không thêm lớp mới, bỏ ảnh có sandwich/hot dog/pizza/donut/cake, bỏ ảnh có box iscrowd. Train ≤400 ảnh có cam từ train2017; ảnh hợp lệ của val2017 chia đôi valid/test. Chưa chạy, chưa có số liệu.
- GGCD (issai, 241 lớp món ăn bày đĩa, CC-BY-NC): không gộp vào YOLO (khác quy ước nhãn: không gán nguyên liệu trong món, 1 box cho cả cụm).
- Frontend: Next.js 16.4.5 có `cacheComponents` + `partialPrefetching` (đọc `node_modules/next/dist/docs/` trước khi viết code Next). Thêm `gsap` 3.15.1 + `@gsap/react` 2.1.2; GSAP dùng qua `frontend/src/lib/motion.ts` (đăng ký `useGSAP`, `motionDuration` trả 0 khi reduced-motion).
- Frontend chưa có API → dữ liệu mẫu `frontend/src/lib/mock-fridge.ts` (có `shortcut:`), thay bằng type sinh từ OpenAPI ở frontend-4.3 (rule 2).
- UI tuân rule 1: Semi-Fresh hiện "dùng sớm" (không số ngày), Rotten hiện "nên bỏ".
- `design-taste-frontend` (taste-skill) dành cho website công ty tĩnh → chỉ áp dụng nguyên tắc thiết kế + DESIGN.md, không chạy quy trình deal/gate của skill cho app shell.
- Ngôn ngữ UI hiện tại: tiếng Việt (`<html lang="vi">`), chưa có next-intl.

### Chưa chốt

- Có lấy thêm ảnh COCO riêng cho banana/apple/broccoli/carrot không (hiện chỉ chọn ảnh theo cam).
- Có thêm task P1 "chạy song song detector GGCD cho món đã nấu/đồ ăn thừa" không.
- 3D tủ lạnh (frontend-4.4, P1 tuần 4) đã làm sớm theo yêu cầu: có đổi ưu tiên trong PLAN không.

## 2026-11-12

### Đã làm

- Notebook 01 (120 lớp + COCO) chạy xong trên Kaggle (phiên tương tác). Người dùng tự đổi `yolo_epochs` thành 80 và đường dẫn AgriFreshNET thành `/kaggle/input/datasets/phatle12323/agrifreshnet-freshness/.../Processed Data/Processed Data/...`; file local chưa đồng bộ. Output tại `ml/kaggle_outputs_1/outputs_part1/` (không có `datasets/`, `routed_crops/`, `*.pt`).
- Không sửa code. Nghiên cứu dataset bổ sung cho YOLO (Open Images V7, dataset Việt Nam trên Roboflow, Objects365, MVTec D2S, RPC, Packeat, FridgeFoodDetection, Meat Freshness).

### Số liệu thật (notebook 01, Kaggle, `ml/kaggle_outputs_1/outputs_part1/`)

- COCO gộp: train 400 ảnh (box Apple 491, Orange 1245, Banana 279, Broccoli 54, Carrot 149); valid 33 ảnh (Orange 91, Broccoli 13, Apple 25, Banana 8, Carrot 21); test 34 ảnh (Orange 124, Banana 36, Apple 73, Carrot 2). Box Apple gần như toàn bộ từ COCO.
- Log train: 543 batch × 16 (~8.680 ảnh train, dự kiến 8.737), valid 855 ảnh / 2138 box. Chưa rõ vì sao thiếu (~57 ảnh train, 2 ảnh valid).
- AgriFreshNET: 590 ảnh × 21 tổ hợp = 12.390; split train 8942 / valid 1743 / test 1705; valid/test hơi nhiều Rotten hơn Fresh (643 vs 542). Không có thư mục ảnh gốc (chỉ `Processed Data`), nghi có augment lật/xoay mà pHash không bắt được (chưa kiểm chứng).
- 19 lớp < 20 box (Wheat, Pear, Pea, Fish, Long Beans, Yellow Lentils, Ice, Ginger, Wallnut, Water Melon, Strawberry, Crab Meat, Green Peas, Black beans, seaweed, Tofu, Olive Oil, Minced Meat, Beef); 19 lớp không có trong test (AP nan).
- YOLO test: YOLO11s mAP50 0.625 / mAP50-95 0.380 / P 0.680 / R 0.583 / F1 0.568 / GPU 11.5 ms / ONNX CPU 130 ms; YOLOv8s mAP50 0.631 / mAP50-95 0.375 / F1 0.571 / GPU 10.8 ms. Val mAP50-95 best: 11s 0.361 (epoch 61, early stop 76), v8s 0.333 (epoch 65, chạy đủ 80). Chọn YOLO11s → `models_onnx/yolo11s_best.onnx`.
- AP test YOLO11s (AP50 / AP50-95) 7 lớp định tuyến: Brinjal 0.995/0.874, Bitter Gourd 0.767/0.492, Tomato 0.672/0.220, Orange 0.332/0.232, Papaya 0.314/0.268, Banana 0.295/0.134, Cucumber 0.244/0.100. AP50-95 < 0.05: Beef, Broad Beans, Chili Pepper, Ketchup, Sajjyun, Sugar, Tori ko Saag, Yellow Lentils.
- Định tuyến trên test: 607 ảnh, 1375 box, 224 box (16.3%) vào classifier (orange 86, bittermelon 35, banana 31, cucumber 30, tomato 17, papaya 15, eggplant 10), 1151 box fallback.
- Quan sát `routing_demo.png`: táo đỏ và đĩa bị nhận là Orange/Banana với conf 0.2–0.45. Biểu đồ kích thước box: 7 lớp định tuyến có đỉnh sqrt(area) < 0.05 (~30 px trên ảnh 640), suy luận do cam COCO chất đống (chưa tách theo nguồn).
- Open Images V7 (`data.yaml` 601 lớp người dùng dán): có Apple, Banana, Orange, Tomato, Cucumber, Carrot, Broccoli, Bell pepper, Cabbage, Potato, Pumpkin, Radish, Mushroom, Lemon, Pear, Strawberry, Watermelon, Grape, Mango, Pineapple, Zucchini, Shrimp, Squid, Oyster, Egg (Food), Bread, Cheese, Milk + lớp cha Fruit/Vegetable/Food/Dairy Product/Baked goods. KHÔNG có Papaya, eggplant, bitter gourd, thịt sống, packaged goods. `Chicken`/`Fish`/`Crab`/`Turkey` là con vật.

### Quyết định đã chốt

- YOLO dùng YOLO11s (theo valid mAP50-95).
- Không đưa box lớp cha "Fruit" vào classifier AgriFreshNET: classifier chỉ học 7 loại, ảnh ngoài phạm vi vẫn ra nhãn tự tin → vi phạm rule 1 (Claude giải thích, người dùng chưa phản đối; hướng kiến trúc cuối cùng vẫn chưa chốt).

### Chưa chốt

- Hướng YOLO: (a) giữ 120 lớp + thêm dữ liệu (đề xuất) / (b) thêm lớp cha "không rõ tên" → LLM / (c) flow thứ bậc.
- Gộp Open Images: có thêm lớp mới không, lớp nào, bao nhiêu ảnh/lớp (đề xuất 300), chỉ train YOLO11s.
- Kiểm tra dataset Roboflow NCKH Vietnamese (23 lớp, CC BY 4.0) và FridgeFoodDetection (516 ảnh, làm test).
- Thịt/cá dùng ngày mua + FoodKeeper (không phân loại bằng ảnh); đồ đóng gói dùng vision-LLM đọc tên + HSD có người dùng xác nhận.
- Ngưỡng định tuyến backend: conf ≥ 0.5, crop ≥ 64 px → HITL.
- Cell kiểm tra rò rỉ pHash 8 biến thể trong notebook 02 (assert hay tự chia lại), hoặc bỏ và ghi Hạn chế.

## 2026-11-14

### Quyết định đã chốt (người dùng trả lời AskUserQuestion)

- Train lại YOLO: đầu phiên người dùng chọn "Không train lại YOLO", cuối phiên lại yêu cầu tìm dataset để YOLO nhận diện và cắt ảnh tốt hơn → coi như mở lại, xem "Chưa chốt".
- Không dùng FoodClass2 để train classifier độ tươi (người dùng: "bỏ vụ này"); hướng phân loại độ tươi thịt/cá bằng ảnh tạm gác.
- Output notebook 01 đã Quick Save trên Kaggle (notebook 02 gắn làm input).
- Bỏ cell kiểm tra rò rỉ pHash 8 biến thể trong `ml/scripts/02_classifier.ipynb` → ghi vào Hạn chế của báo cáo.
- Định tuyến sang classifier: vision-LLM đặt tên món trước; tên thuộc danh sách hỗ trợ → classifier quyết định trạng thái, không thuộc → LLM quyết định. Không dựa vào tên lớp của YOLO.
- Người dùng muốn bỏ YOLO nhưng CHỈ KHI vẫn còn bounding box → không bỏ được hoàn toàn (classifier không sinh bbox).

### Chưa chốt

- Đề xuất của Claude (chờ xác nhận): giữ YOLO11s đã export chỉ để tìm box (bỏ qua tên lớp) → crop → LLM đặt tên → classifier 3 trạng thái. Notebook 02 chạy nguyên trạng, thay đổi chỉ nằm ở backend-3.2.
- Có train lại YOLO không; nếu có thì `single_cls=True` (một lớp "food") hay giữ 120 lớp, `imgsz` 640 hay 960, gộp dataset nào. Phụ thuộc số đo `val(single_cls=True)` trên test (chưa chạy).
- App có nhận món đã nấu/đồ ăn thừa không (quyết định có dùng Food Recognition 2022).
- Thịt/cá: có quay về đề xuất cũ (ngày mua + FoodKeeper, không phân loại bằng ảnh) không.

### Số liệu / sự thật đã kiểm chứng trên máy local

- `ml/scripts/02_classifier.ipynb`: classifier chỉ ra 3 trạng thái (`nn.Linear(inf, 3)`), tên món lấy từ YOLO. Cell `14. Manifest` đọc từ `part1_dir`: `metrics/yolo_best.json`, `metrics/dataset_hash.json`, `metrics/freshness_routing.json`, `datasets/food-ingredients/data.yaml`, `models_onnx/<yolo>.onnx`.
- `ml/kaggle_outputs_1/outputs_part1/yolo/yolo11s/args.yaml`: `imgsz=640`, `single_cls=false`, `agnostic_nms=false`, `epochs=80`, `patience=15`, `close_mosaic=10`.
- Python hệ thống trên máy local không có `ultralytics`, `PIL`, `numpy`; `ml/data/` chỉ có `data.yaml` + README (không có ảnh).
- FoodClass2 tại `D:\DOANTN\apps\data\FoodClass Fruit, Vegetable, Meat, Fish dataset\FoodClass2` (Mendeley `5fjkkv5xgt` v2, CC BY 4.0, ảnh 224×224 theo trang Mendeley): 85.012 file jpg, đếm theo thư mục (Fresh / Rotten trừ khi ghi khác):
  - Meat: Beef 1634 / 1634; Chicken 650 / 650; Mutton 500 / 500.
  - Fish: Mackerel 220 / 639; Tilapia 200 / 640; Tuna 200 / 637; Fish_Eye HighlyFresh 1764 / Fresh 1320 / NotFresh 1306 (khớp số ảnh bộ FFE); Silver_Barb 400 / 400 / 400.
  - Fruits: Apple 3431 / 4437; Banana 3473 / 4038; Mango 605 / 593; Orange 10831 / 3292; Strawberry 603 / 596.
  - Vegetables: Bellpepper 611 / 591; Bittergourd 327 / 357; Capsicum 990 / 901; Carrot 9899 / 2419; Cucumber 1104 / 1014; Okra 635 / 338; Potato 1151 / 1387; Tomato 13681 / 4014.
  - Không có Semi-Fresh, không có thịt lợn. Kiểm tra trùng lặp (md5 + dHash) bị dừng giữa chừng, CHƯA có kết quả.

### Dataset cho YOLO (tra web 2026-11-14; chưa tải, chưa xem ảnh bộ nào)

- LVIS Fruits And Vegetables (Hugging Face `henningheyen/LVIS_Fruits_And_Vegetables`, Apache-2.0): định dạng YOLO (`images/`, `labels/`, `data.yaml`), train 6721 / val 1500 / test 180, repo 2,88 GB, 63 lớp (có banana, cucumber, orange, papaya, eggplant, tomato, gourd; không có mướp đắng riêng, thịt, đồ đóng gói). `data.yaml` có 2 cặp tên lặp (`Strawberry`/`strawberry`, `Tomato`/`tomato`). Ảnh gốc từ COCO → có thể trùng 467 ảnh COCO đã gộp ở notebook 01 (chưa kiểm tra).
- Vietnamese Fruit and Vegetation Detection (Roboflow `nckh-oufrk`): 23 lớp có Bitter Melon, CC BY 4.0; số ảnh chưa rõ (trang 403).
- Pantry Object Detection (Roboflow `food-image-classification-mr746`): 56 lớp (rau quả, trứng, sữa, nước ép, yogurt, phô mai, hộp ngũ cốc), CC BY 4.0; số ảnh chưa rõ.
- FruitDet (Hugging Face `sirunchained/fruit-dataset-annotation`, CC BY 4.0): 18 lớp, ~540 ảnh, YOLO, 29,7 MB, có Papaya.
- VegQual (Figshare article 30596084): 4.736 ảnh, 14 loại rau, YOLO, nhãn tươi/hỏng theo box; danh sách lớp và giấy phép chưa rõ (trang 403).
- Kaggle `eunpyohong/fruit-object-detection`: 4.474 ảnh, 22.576 box, 11 loại quả; giấy phép không rõ. Kaggle `kvnpatel/fruits-vegetable-detection-for-yolov4`: 4.592 ảnh, 5.628 box, 14 lớp (có lớp đồ trong túi nilon); giấy phép không rõ.
- FridgeFoodDetection (Roboflow `objectdetectionlearning-4empo`): 516 ảnh, 30 nguyên liệu trong tủ lạnh → đề xuất chỉ làm test; `aicook` là bản augment 3.050 ảnh của cùng bộ.
- Đề xuất bỏ: Food Recognition 2022 (AIcrowd/MyFoodRepo, 39.962 ảnh train, 498 lớp, món đã nấu) trừ khi app cần nhận món đã nấu; FoodSeg103 (mask theo loại, món đã nấu); Zenodo 18618629 (76.981 ảnh, 17,6 GB, đã trộn augment); SKU-110K; Supermarket Shelves; Objects365; UECFOOD-256.
- Không tìm thấy bộ một lớp "food" nào đáng tin; `single_cls=True` của ultralytics biến mọi bộ nhiều lớp thành bộ một lớp.

### Dataset thịt/cá ứng viên (tra web 2026-11-14)

- Meat Freshness Image Dataset (Kaggle `vinayakshanawad/meat-freshness-image-dataset`): thịt đỏ, Fresh / Half-Fresh / Spoiled, ~2.266 ảnh, Spoiled nhiều hơn Fresh ~1,5 lần (theo bài viết bên thứ ba). Giấy phép CHƯA kiểm tra được (trang Kaggle không tải bằng WebFetch).
- LOCBEEF (Mendeley `nhs6mjg6yy`, CC BY 4.0): thịt bò, chỉ 2 lớp fresh/rotten, train 2228 / test 980.
- FFE (Mendeley `xzyx7pbr3w`, CC BY 4.0): 4.392 ảnh MẮT cá, 8 loài, 3 mức theo ngày bảo quản (1–2 / 3–4 / 5–6).
- MFED (Mendeley `67nmx3mhwh`, CC BY 4.0): 4.800 ảnh mắt cá, 2 loài cá chép, 1.600 ảnh × 3 mức (≤2 / 2–4 / >4 ngày, bảo quản 4 °C).
- Không tìm thấy dataset thịt lợn; dataset gà (Mendeley `7bbph66tn9`) là chuỗi thời gian 22 mốc, chưa rõ nhãn.

## 2026-11-15

### Quyết định đã chốt (người dùng nói trong phiên)

- Trang chủ dựng lại theo Warm Japandi Spatial UI của `frontend/DESIGN.md` v2: kính kem, không nền tối; 6 pin gắn vật thể 3D; HUD 4 góc; nhãn tiếng Anh như trong yêu cầu.
- Mô hình bếp 3D dựng bằng Blender MCP, phong cách theo ảnh mẫu người dùng gửi (phòng isometric cắt lát, tường trắng, tủ dưới xanh sage, tủ trên trắng, mặt đá, tủ lạnh inox cửa đôi, cửa sổ ô lưới, kệ mở, ghế gỗ). Ảnh chỉ là phong cách; bố cục hiện tại giữ nguyên.
- Ưu tiên tiếp theo: chất liệu bề mặt của mô hình phải giống ảnh hơn. Người dùng chê bản đầu "không giống ảnh, AI slop"; bản sửa: đá xám đốm, gạch trắng xám, tường trắng, tủ xanh mint, inox sẫm, ghế gỗ nâu, nan xanh đốm, cây có lá, ánh sáng bake Cycles. Chưa có phản hồi của người dùng về bản sửa.

### Sự thật đã kiểm chứng trên máy local

- Nguồn của `frontend/public/models/kitchen_scene.glb` là `frontend/scripts/build_kitchen_scene.py` (chạy trong Blender 5.2.3). Toạ độ dùng chung với `frontend/src/components/canvas/KitchenScene.tsx`: mét, Y hướng lên, phòng x -5..5, z -3..4 (mặt trước hở), tường cao 3,2. Vị trí: tủ lạnh x 2,55..3,45 sát tường sau; đảo bếp tâm (0,6; -0,6), mặt 2,5 x 1,0, cao 0,95; kệ pantry tường trái z -0,6..1,0; bảng ghim tường trái z 1,4..2,6; thùng rác (4,4; -1,6).
- Tên object mà code phụ thuộc: `Fridge_Door_L`, `Fridge_Door_R` (gốc toạ độ là bản lề; code xoay quanh Y ±1,75 rad). Material phát sáng: `SFG_LED` (emissive strength 6, nguồn Bloom duy nhất), `SFG_Window_Glow` (0,95, dưới ngưỡng Bloom 1,1 có chủ ý; code tắt `castShadow` của nó để nắng lọt qua cửa sổ), `SFG_Burner_Red` (3).
- glTF exporter của Blender 5.2 xuất node Mix (MULTIPLY) giữa Image Texture và màu thành `baseColorTexture` + `baseColorFactor` (đã đọc JSON trong GLB để xác nhận). Nhờ đó 6 texture xám dùng chung cho nhiều material; tổng ảnh ~130 KB.
- GLB cũ (xanh thép) chỉ có: Cabinet_Wall, Floor, Fridge_Body + 2 cửa + Fridge_Food, Room, Rug, Stove_Island (+ Fruit_Bowl, 2 Stool), Window_*. Không có kệ pantry, bảng ghim, thùng rác, dải LED; mọi material doubleSided.
- Ánh sáng là lightmap: script tạo bộ UV thứ hai (`Lightmap`, smart project + pack chung một atlas), bake Cycles kiểu DIFFUSE (direct + indirect, không màu) rồi lưu `frontend/public/models/kitchen_lightmap.jpg` = ánh sáng / 3 mã hoá sRGB. Phía web: `texture.flipY = false`, `channel = 1`, `colorSpace = SRGBColorSpace`, `lightMapIntensity = 3 * Math.PI` (three chia lightmap cho PI). Object `Window_Glass` tắt `visible_shadow` lúc bake, nếu không kính chặn hết nắng. Bake lúc cửa tủ lạnh đóng nên bên trong tối; code bật một `pointLight` khi mở.
- Drawer là `<dialog>` không modal mở bằng `show()`: phải dùng `open:flex` (không đặt `display` trần, nếu không dialog đóng vẫn hiện) và chỉ gọi `close()` sau khi tween thoát xong. Đã kiểm headless: mở thì focus vào nút Close, đóng thì `dialog.open` là false.
- Plugin `modern-web-guidance@googlechrome` chạy bằng `pnpx modern-web-guidance@latest search|retrieve`; hướng dẫn đã dùng: `dialog`.
- Tủ lạnh: `Fridge_Door_L`/`Fridge_Door_R` xoay quanh Y ±1,75 rad, `Fridge_Drawer` trượt `position.z` từ -2,39 ra -1,94 (bảng `FRIDGE_MOTION` trong `KitchenScene.tsx`). `<primitive onClick>` bắt mọi click vào cảnh nên handler tự gọi `setFocus("global")` cho bề mặt không phải tủ lạnh (thay cho `onPointerMissed`).
- Quyết định của người dùng (cuối ngày 2026-11-15): giao diện theo chất liệu ảnh dashboard xám nhạt, không theo kem Japandi nữa; giữ bố cục.
- Kim loại (metalness > 0,5) được đặt `envMapIntensity = 9` vì `environmentIntensity` chỉ 0,2; không có thì inox đen.
- three 0.187: `PCFSoftShadowMap` đã bị gỡ (cảnh báo "Using PCFShadowMap instead") nên dùng `<Canvas shadows>`.
- Nút trong `<Html>` của drei nằm trong event root của canvas: phải `stopPropagation` ở cả `onPointerDown` và `onClick`, nếu không click bị tính là `onPointerMissed` (camera quay về toàn cảnh) và OrbitControls bắt đầu kéo.
- ESLint `react-hooks/immutability` cấm sửa `camera.zoom` lấy từ `useThree`; cách đã dùng: `<PerspectiveCamera makeDefault zoom={...}>` của drei.
- `distanceFactor={10}` với fov 35: pin tỉ lệ 1:1 khi cách camera ~16 m, nên pin bị ẩn khi camera cận cảnh; màn hình dọc dùng `camera.zoom < 1` (pin không co lại) và pin chỉ còn icon.
- Chrome headless (SwiftShader) chạy rất ít khung hình, GSAP `lagSmoothing` làm tween chậm hẳn: muốn chụp trạng thái cuối phải giả lập `prefers-reduced-motion: reduce` hoặc dùng cửa sổ nhỏ.
- `lucide-react` 1.72.0 đã thêm vào `frontend/package.json`. Blender addon MCP đang ở protocol 15 (server chờ 16) nhưng vẫn chạy được.

- `frontend/DESIGN.md` v3.0 "Soft Lab" (người dùng yêu cầu cập nhật rule): nền `#e7e7e9`, kính trắng `glass-panel`, Inter Light cho tiêu đề, Doto cho số, một màu nhấn lime `#e3f55a`, nút chính ink `#1b1c1e`, trạng thái bằng chấm màu; sage chỉ thuộc cảnh 3D. `frontend/CLAUDE.md` mục 1 đã sửa cho khớp.
- Select trên trang 2D dùng utility `field` + `appearance: base-select` trong `@supports` (Firefox giữ select gốc).

### Chưa chốt (mới trong ngày)

- Nan đảo bếp đang xanh đốm theo ảnh mẫu, trái DESIGN.md (nan gỗ sồi); giữ hay bỏ dãy tủ + bồn rửa dưới cửa sổ do Claude tự thêm; lưu .blend ở đâu.
- Giao diện tiếng Anh hay tiếng Việt (hiện lẫn cả hai).

## 2026-11-17

### Quyết định đã chốt (người dùng)

- App chỉ còn một route `/`; bỏ các route 2D tiếng Việt. Mọi chức năng nằm trong panel của 6 hotspot (drawer phải cho Fridge/Pantry/Waste, modal giữa cho Scanner/Calendar/Cook).
- Figma: tạo file mới, bảng màu Soft Lab như app (không quay về Warm Japandi), nhãn tiếng Anh như app.
- 4 màn hình chức năng code theo Figma: Fridge Inventory, AI Scanner, Expiry Calendar, AI Recipe Wizard (3 bước).
- AI Scanner có hiệu ứng chờ dạng đám hạt trắng theo hình vật thể (người dùng gửi ảnh mẫu logo bằng hạt trên nền tối).

### Sự thật đã kiểm chứng

- Figma file `ZSNXwlXQOfMcsNOXrbz0Sj` (team key `team::1331439833338516578`). Collection `VariableCollectionId:3:2`; component set: Button `5:256`, Chip `5:269`, Status badge `5:279`, Food card `5:313`; trang Screens `0:1`, Components `5:2`; frame 01 `5:314`, 02 `5:316`, 03 `5:318`, 04 `5:320` / `5:322` / `5:324`.
- Figma MCP: `createAutoLayout` tự tô nền trắng cho mọi frame (phải đặt `fills = []`); ảnh render của MCP không vẽ image fill có LAYER_BLUR; image fill chép bằng `imageHash` đôi khi không hiện, tải thẳng bằng `upload_assets` với `nodeIds` thì hiện. Script lỗi được rollback toàn bộ.
- Next.js 16 (cacheComponents): đọc `new Date()` trong Client Component lúc prerender là lỗi; cách đã dùng: bọc phần đó trong `<Suspense>`. Xoá route xong phải chạy `pnpm next typegen` để `.next/types` hết lỗi tsc.
- ESLint `react-hooks/refs` báo lỗi khi bọc handler đọc `ref.current` trong `contextSafe`; handler chỉ ghi state/ref thì để hàm thường, tween chạy trong `useGSAP` có `dependencies`.
- drei `<Html>` mount nội dung trễ một khung: tween các nút trong đó phải bắt đầu bằng `gsap.delayedCall`, không dùng `delay` của tween đầu.
- Chrome headless (SwiftShader) + GSAP lagSmoothing: thời gian animation chậm hàng chục lần; muốn chụp trạng thái cuối thì dùng `prefers-reduced-motion: reduce`.
- `ScanParticles`: silhouette = điểm ảnh trong box khác màu trung bình của viền box (> 70 tổng |ΔRGB|), cắt theo elip mềm, tối đa 3600 hạt mỗi vật thể.

### Chưa chốt (mới trong ngày)

- Ngôn ngữ giao diện (đang toàn tiếng Anh, do Claude tự đổi khi gộp route).
- Giữ "Good morning!" hay đổi thành ngữ cảnh.

## 2026-11-19

### Quyết định đã chốt (người dùng)

- Giao diện: Bento + 3D Studio, 6 tab trên pill nav (Overview, 3D Kitchen, Inventory, Calendar, Scanner, Recipes); Scanner và Recipes là tab (thẻ 3D co còn 32%), Waste vào biểu đồ Consumption ở Overview. Màu và phong cách theo ảnh dashboard người dùng gửi: mesh gradient (xanh-đào / cam / hồng), số dot-matrix, chip lime, kính mờ trên nền có đốm màu; mọi ô Quick Actions có gradient. Mobile là đối tượng chính: tab bar đáy 5 mục (Home · Fridge · Scan · Calendar · Cook), thẻ 3D thu gọn chạm để mở.
- Figma: sửa file cũ `ZSNXwlXQOfMcsNOXrbz0Sj`, thêm trang mới (không tạo file mới).
- Hạ tầng: chưa có VPS/domain/repo; làm mobile trước, CI/CD sau (task deploy-5.0 trong PLAN).
- DB: cổng 5432 (dừng container `blog-cms-postgres-1`), package root `backend/app/modules/*`, cột trạng thái VARCHAR + CHECK, thêm `users.consent_store_crops`, HITL `needs_confirmation` / `is_confirmed` + bảng `assessment_corrections`, `state_source` (classifier / vision_llm / user).
- Backend làm theo 3 đợt (A identity + inventory, B vision, C advisory + recipes); frontend lấy dữ liệu bằng TanStack Query hooks sinh từ OpenAPI.
- Ảnh scan lưu Cloudinary (người dùng chọn, thay quyết định lưu local trước đó); Gemini làm cả 3 tầng (box, tên, trạng thái) tới khi có ONNX, chạy nền + polling; đồ khô / đóng gói lưu `freshness_label` NULL; thông báo quyền riêng tư trong Scanner (không bắt đồng ý).
- FoodKeeper: người dùng tự tải JSON; RAG làm thật với Gemini; thông báo APScheduler mỗi giờ (chỉ trong app); Recipe Wizard qua API, đủ 9 công thức.
- RAG tối đa 2 nguồn (TOP_K = 2). Model `gemini-3.1-flash-lite` cho Scanner và RAG (free tier 15 RPM / 500 RPD).
- Hướng YOLO 7 lớp: người dùng hoãn, quyết ở phiên khác.

### Sự thật đã kiểm chứng

- Gemini free tier (ảnh trang rate-limit người dùng gửi): `gemini-4-hydrogen` 5 RPM / 20 RPD; `gemini-3.1-flash-lite` 15 RPM / 500 RPD; `gemini-embedding-2` 100 RPM / 1K RPD; `gemini-2.5-flash` và `2.5-pro` đã deprecated, chuyển hướng từ 2026-12-01.
- SDK `google-genai` 3.6.1: tự thử lại 429 với backoff dài nên request treo hàng phút; phải tắt (`HttpRetryOptions(attempts=1)`, `app/core/gemini.py`). Interactions API (`client.aio.interactions.create`, `response_format` JSON schema) trả bbox `[ymin, xmin, ymax, xmax]` trên thang 0–1000. Lỗi 429 của interactions là `RateLimitError`, của models là `ClientError.code == 429`.
- `gemini-embedding-2` hiểu một danh sách chuỗi là các phần của MỘT nội dung (trả 1 vector); phải gửi mỗi văn bản một `types.Content`. Task truyền bằng tiền tố chữ (`task: search result | query: ...`, `title: ... | text: ...`), không có `task_type`; `output_dimensionality=768` được.
- FoodKeeper JSON (FMA-Data v128, CC0): `{"sheets": [...]}`, sheet `Product` có 661 hàng, mỗi hàng là danh sách dict một khoá; cột `DOP_*` (tính từ ngày mua) và cột thường; có mốc chỉ là chữ ("Package use-by date", "When Ripe"), có bản ghi chỉ có Max. Sữa thường (ID 27) ở ngăn mát = "Package use-by date"; cà chua (306) = pantry "When Ripe", tip "Until Ripe, then 7 days". FSIS chặn curl (403); tải bằng trình duyệt từ catalog.data.gov. Không có Bitter melon; "Bell pepper" phải map "Peppers" (bảng `ALIASES`).
- RAG thật: "raw chicken" → [131], [116] 1–2 ngày; "refrigerate tomatoes" → [306]; "best pizza recipe" → từ chối; độ giống cosine nguồn tốt ~0.76–0.84.
- Gemini 3.1 Flash Lite trên ảnh mẫu 3D: Orange, Lemon, Tomato, Cake (đúng cà chua; Hydrogen gọi nhầm là Apple); cả hai bỏ sót basil.
- Cloudinary SDK không có hàm public nhận `CLOUDINARY_URL`; tách `cloudinary://key:secret@cloud` rồi gọi `cloudinary.config(...)`; SDK đồng bộ nên chạy bằng `asyncio.to_thread`.
- FastAPI 0.162: router lồng thành `_IncludedRouter`, `len(app.routes)` chỉ ra 5; đếm operation qua `app.openapi()` (26).
- `EmailStr` (email-validator) từ chối tên miền `.local` → tài khoản demo là `demo@example.com`.
- Alembic autogenerate không so sánh CHECK constraint (đổi CHECK phải tự viết trong migration); hook `post_write` chạy `ruff --fix` cho migration mới (`alembic.ini`).
- Dùng sed với `#` làm ký tự phân tách sẽ hỏng khi nội dung có `#`; sửa file nhiều dòng thì dùng Edit hoặc Python.
- `@hey-api/openapi-ts` 0.99 đã gói sẵn client fetch (không cần cài `@hey-api/client-fetch`); `runtimeConfigPath` khai báo có đuôi `.ts` sẽ sinh import `.ts` mà tsconfig không cho phép → khai báo không đuôi. Body multipart sinh đúng `formDataBodySerializer`.
- Cổng 5432 trên máy: `wslrelay` giữ `[::1]:5432` khi container Docker chạy; dừng container thì cả hai trống.
- CSS: `overflow-y-auto` + `overscroll-contain` trên một khung không bị giới hạn chiều cao vẫn chặn cuộn trang trên mobile. Phần tử `absolute left-1/2` chỉ rộng tối đa nửa khung chứa (cần `w-max`). GSAP để lại `transform` sau tween → phần tử thành stacking context, `z-index` của con không vượt ra ngoài.
- Canvas R3F với `gl={{ alpha: true }}` + EffectComposer (ToneMapping) vẫn trong suốt, nền CSS của thẻ hiện qua được.
- Doto (dot-matrix) dưới ~60 px chấm mờ, khó đọc → chỉ dùng cho số điểm lớn.
- Chrome headless điều khiển được qua CDP bằng `WebSocket` có sẵn trong Node 22 (script trong scratchpad); `Emulation.setTouchEmulationEnabled` + `Input.dispatchTouchEvent` để thử vuốt.

### Chưa chốt (mới trong ngày)

- Có bật billing Gemini trước demo; có tách model RAG riêng.
- `MIN_SIMILARITY = 0.55`; cột `inventory_entries.freshness_state` do Claude thêm; dụng cụ công thức "ít nhất một" hay "đủ tất cả"; `psycopg2-binary` không dùng; bật lại `blog-cms-postgres-1`.

## 2026-11-20

### Quyết định đã chốt (người dùng trả lời AskUserQuestion)

- Phiên này làm hết module FE/BE còn lại + đưa lại phần đã hoãn: UC8 (lịch sử trạng thái), UC10 Household, Web Push (VAPID), đăng nhập Google; tính năng mới: danh sách đi chợ, quét mã vạch đồ đóng gói (Open Food Facts), báo cáo lãng phí (chỉ số lượng, không tiền), nhắc kiểm tra lại món Use soon.
- Giao diện VI + EN có nút đổi (next-intl). Bỏ email (chỉ trong app + Web Push), ghi vào Hạn chế.
- Household: 1 user = 1 household, mời bằng mã 6 ký tự, vai trò owner/member. Thông báo, consent theo từng người.
- Thứ tự: Đợt 1 auth UI + Google + Household + Settings/consent → Đợt 2 calendar API, "Not checked", category, UC8 + kiểm tra lại, crop UC14 → Đợt 3 đi chợ, mã vạch, báo cáo lãng phí → Đợt 4 PWA + Web Push + i18n.
- Google OAuth Client ID: người dùng chưa có → code trước, nút ẩn khi trống `GOOGLE_CLIENT_ID`.
- Notebook 02 chưa chạy (2026-11-20); backend 8000 đã restart, chạy ổn.

### Đã làm (2026-11-20, Đợt 1–3; kiểm chứng: backend ruff/mypy/pytest 33 passed, frontend tsc + lint, Chrome headless 390 và 1440)

- Đợt 1: bảng `households` (mã mời 6 ký tự, bỏ 0/O/1/I/L), `users.household_id/household_role/google_sub`, `password_hash` nullable; `storage_locations.household_id` (bỏ `user_id`), `inventory_entries.household_id` (giữ `user_id` = người thêm). Dep `CurrentHouseholdId` (`app/core/deps.py`). API `/households/me` (GET/PATCH), `/me/invite-code`, `/join`, `/me/leave`, `/me/members/{id}` (DELETE), `/auth/google`, `PATCH /users/me`. Frontend: `AuthGate` + màn đăng nhập (`SignIn.tsx`), token localStorage `sfg.token` (`src/lib/auth.ts`), 401 → đăng xuất (interceptor trong `providers.tsx`), `SettingsSheet.tsx`.
- Đợt 2: bảng `freshness_events` (UC8), `inventory_entries.freshness_checked_at/custom_category`, `freshness_assessments.predicted_category`; `GET /inventory/entries/{id}/history`, PATCH entry `rechecked`; thông báo `recheck_reminder` (Use soon ≥ 2 ngày chưa kiểm tra); crop UC14 chạy nền khi có consent + có sửa nhãn (`ai_detections.crop_image_url`, thư mục `crops`). Calendar backend đặt Use soon/Spoiled vào hôm nay. Frontend: trạng thái `Unchecked` ("Not checked"), `EntryCheck.tsx` (lịch sử + kiểm tra lại, ảnh mới chỉ gợi ý), Calendar gọi API.
- Đợt 3: bảng `shopping_items`, `barcode_products` (cache Open Food Facts 30 ngày); `/shopping/items` (+ `/buy`, `/suggestions`), `/inventory/report`, `/inventory/report.csv`, `/catalog/barcode/{code}`. Frontend: `ShoppingList.tsx` (segment trong Inventory), `BarcodeAdd.tsx` (segment trong Scanner), `WasteReport.tsx` (dialog từ nút Report của thẻ Consumption), Recipe Wizard "Add N to the shopping list".

### Sự thật đã kiểm chứng (2026-11-20)

- Open Food Facts thật: 3017620422003 → Nutella / Ferrero / "400 g e" / Dry Goods; mã không có → `found=false`.
- Headless Chrome 157: `--user-data-dir` phải là đường dẫn tuyệt đối, nếu không CDP không mở cổng. `BarcodeDetector` không có trong headless Windows → giao diện rơi về nhập tay.
- google-auth `verify_oauth2_token` tải chứng chỉ Google mỗi lần (không cache).
- `pnpx modern-web-guidance` bị bộ phân loại auto mode chặn; `npx.cmd -y modern-web-guidance@latest search` (PowerShell) chạy được. Không có guide cho BarcodeDetector.
- Milk của tài khoản demo bị "consumed" lúc 2026-11-20 03:13 UTC, không phải do script thử (chưa rõ ai bấm; có thể người dùng); Cucumber demo bị script thử đổi thành Use soon.

### Đợt 4 + sự thật đã kiểm chứng thêm (2026-11-20)

- Web Push: `pywebpush` 2.5.0 (sync, chạy `asyncio.to_thread`); khoá raw 32 byte base64url được py_vapid nhận trực tiếp; endpoint chỉ nhận host FCM/Mozilla/Windows/Apple (chống SSRF). Push thật chưa thử (headless không có dịch vụ push; điện thoại cần HTTPS).
- i18n: next-intl phía client (`NextIntlClientProvider` trong `providers.tsx`), không dùng plugin/request config vì `cacheComponents` cấm đọc cookie ngoài Suspense ở layout; R3F v9 chuyển tiếp React context vào `<Canvas>` (nhãn pin dịch được); ngày tương đối dùng `Intl.RelativeTimeFormat(numeric: "auto")`.
- pnpm 11: build script bị bỏ qua là lỗi chặn mọi lệnh `pnpm` cho tới khi khai báo trong `pnpm-workspace.yaml` `allowBuilds` (đã đặt `@parcel/watcher`, `@swc/core` = false).
- Next 16 `next build` không đụng dev server (dev dùng `.next/dev`).
- Bash tool lỗi "unexpected EOF" với heredoc chứa dấu nháy cong hoặc nhiều nháy lồng nhau → ghi script ra file bằng Write rồi chạy (`scratchpad/patch.js`, `addmsg.js`).

### Chưa chốt (mới, 2026-11-20)

- Milk demo bị "consumed" 03:13 UTC (ai bấm?); tên món/công thức tiếng Việt; dịch chữ từ server; ngôn ngữ mặc định; có lưu ảnh "kiểm tra lại" không; `VAPID_SUBJECT` thật; rate limit mã mời/đăng nhập.

### Cuối phiên 2026-11-20 (sau handoff lần 1)

- Google sign-in chạy thật: người dùng tạo OAuth Client ID (Web), dán vào `backend/.env` (`GOOGLE_CLIENT_ID`) và `frontend/.env.local` (`NEXT_PUBLIC_GOOGLE_CLIENT_ID`); đăng nhập tạo tài khoản mới chỉ Google (không mật khẩu), tự có household "<tên>'s kitchen" + 2 storage. Muốn dùng chung dữ liệu demo: Settings → Tham gia căn bếp khác, mã demo `0DB3A9` (mã hex do migration backfill).
- Mã vạch hàng Việt (đầu 893) tra được nếu Open Food Facts có: 8934588232114 → Sting Energy / Pepsi / 320ml / nhóm Other. API tìm kiếm / danh sách theo quốc gia của Open Food Facts (`/api/v2/search`, `/cgi/search.pl`, `/country/vietnam.json` → `/facets/...`) trả 503 lúc 2026-11-20; API tra từng mã vẫn chạy → chưa đếm được số sản phẩm Việt trên OFF.
- Kiểm tra chữ số GS1 không đủ chặn mã gõ dở: đoạn 12 số đầu của 8934588232114 tình cờ là UPC-A hợp lệ (xác suất 1/10) → frontend thêm chờ ngừng gõ 600 ms.
- `BarcodeDetector` chỉ có trên Chromium Android/macOS/ChromeOS và chỉ trong secure context; Chrome Windows không có. Máy dev: IP LAN 192.168.1.191; `CORS_ORIGINS` hiện chỉ `["http://localhost:3000"]`.

### Chưa chốt (thêm cuối phiên 2026-11-20)

- Làm "tự học mã vạch" (lưu tên người dùng gõ cho mã OFF không có) hay ghi vào Hạn chế.

## 2026-11-22

(Công việc của phiên ngày 2026-11-21, chuyển giao ngày 2026-11-22.)

### Quyết định đã chốt (người dùng)

- Hỏi đáp thành chatbot "Trợ lý bếp": 4 chủ đề (bảo quản & an toàn, dinh dưỡng, nấu với đồ trong kho, kho & đi chợ); số liệu dinh dưỡng từ USDA FoodData Central (tải bộ dữ liệu về DB, không dùng API key); an toàn "tách 2 loại" (số liệu phải có nguồn đúng loại, tư vấn chung tự do có nhãn); nhớ cả phiên + hồ sơ cá nhân, tự học có hỏi; lịch sử chat lưu server theo tài khoản; hồ sơ chỉ dị ứng + chế độ + mục tiêu (không tình trạng sức khoẻ); bot chỉ đề xuất ghi dữ liệu, người dùng bấm xác nhận; Gemini SDK + tool calling + streaming (không LangChain).
- Trang thông báo: nhóm theo mức gấp + nút xử lý. Căn bếp là hero ở Overview. Figma làm sau khi xác thực.
- Fridge Preservation Studio thay nội dung tab Inventory (giữ route `/`), giữ bảng màu DESIGN.md v4.2, chỉ dữ liệu thật (không độ ẩm, hạn dùng ghi "USDA FoodKeeper" không ghi AI).
- Milk demo bị "consumed" là do người dùng bấm, giữ nguyên.

### Sự thật đã kiểm chứng

- FastAPI 0.162 có SSE sẵn: `fastapi.sse.EventSourceResponse` + endpoint `yield`, OpenAPI ghi `itemSchema`; hey-api sinh `client.sse.post` và type `ChatEvent`. SSE client của hey-api mặc định thử lại vô hạn khi lỗi (gửi lại POST) → phải đặt `sseMaxRetryAttempts: 1`; lỗi HTTP chỉ còn chuỗi `SSE failed: <status>`.
- 404 không gửi được giữa stream: kiểm tra quyền sở hữu bằng dependency trước khi stream; stream mở session DB riêng.
- `google-genai` 3.6.1: `aio.models.generate_content_stream` + `FunctionDeclaration(parameters_json_schema=...)` + `AutomaticFunctionCallingConfig(disable=True)` chạy với `gemini-3.1-flash-lite`; gửi lại nguyên `parts` của model để giữ thought signature. Lỗi 503 "high demand" là `ServerError.code == 503` (models) hoặc `InternalServerError.status_code == 503` (interactions): `is_overloaded` trong `app/core/gemini.py`. Ngày 2026-11-21 free tier 503 rất thường xuyên.
- Gemini không tuân prompt "không đưa số ngày cho món dùng sớm" (đã ghi "Cucumber: 4-6 ngày") → chặn bằng cách không đưa bản ghi FoodKeeper của món đó. Khi chỉ giữ nguồn được trích phải đánh số lại cả trong chữ (trước đây chip mở nhầm bản ghi).
- FoodData Central: `https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_foundation_food_json_2026-10-29.zip` (0,7 MB, 424 món) và `..._sr_legacy_food_json_2018-04.zip` (13 MB, 7.793 món) tải bằng curl được. Năng lượng: số 208 (kcal), không có thì 958 rồi 957. Tìm bằng `word_similarity` của pg_trgm xếp kém ("banana" ra "Peppers, banana"); regex nguyên từ `\mword(s|es)?\M` + ưu tiên tên bắt đầu bằng từ đầu thì ổn.
- uvicorn `--reload` trên Windows kẹt khi nạp lại (process `spawn_main` cũ giữ cổng 8000, log "Reloading..." mà không có server mới) → chạy không `--reload`, khởi động lại bằng tay.
- Postgres: `FOR UPDATE` không áp được cho phía nullable của outer join → `with_for_update(of=InventoryEntry)`. Không có lock thì 2 request "dùng hết" đồng thời đều 200 (đã tái hiện bằng test).
- next-intl `format.relativeTime(date)` thiếu `now` → console `IntlError: ENVIRONMENT_FALLBACK` (Next hiện "1 Issue"); dùng `useNow({ updateInterval: 60_000 })`.
- drei `<Environment preset="apartment">` tải `lebombo_1k.hdr` (~1,5 MB) từ CDN lúc chạy; thay bằng `<Environment>` + `Lightformer`. R3F v9 tự `invalidate` khi store đổi (kể cả đổi kích thước); OrbitControls của drei cũng tự invalidate; tween GSAP phải gọi `invalidate()` trong `onUpdate`. `gl.compileAsync(scene, camera)` có trong three 0.187.
- Đo headless (SwiftShader, Long Animation Frames): `backdrop-filter: blur(24px)` trên card + transition `flex-basis` của card 3D là nguồn giật chính khi chuyển tab (13 → 7 khung khựng sau khi bỏ).
- React Compiler lint: hàm tên bắt đầu bằng `use` bị coi là hook (`useSome` → `takeSome`); icon động gán vào biến viết hoa bị `react-hooks/static-components` chặn → dùng `createElement`.
- Figma MCP (`plugin:figma:figma`) không kết nối trong phiên Claude Code này dù người dùng nói Figma đang chạy: cần `/mcp` xác thực.
- `match_record` chỉ nối 21/661 bản ghi FoodKeeper với danh mục qua `food_item_id`; món nhập tay (Cake, Apple, Lemon) cần ghép theo tên lúc chạy.
- Thứ tự tin nhắn: hai dòng tạo trong một transaction có cùng `now()` → đặt `created_at` từ Python.

### Chưa chốt (mới)

- Nguồn công thức món Việt (pending); bật billing Gemini; người dùng chưa duyệt giao diện không kính mờ; thumbnail studio dùng icon.
