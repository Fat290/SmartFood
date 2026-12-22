# Graph Report - apps  (2026-12-22)

## Corpus Check
- 500 files · ~545,908 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 60 file(s) not represented in the graph (top: .glb 26, .csv 12, (none) 10)

## Summary
- 3887 nodes · 9642 edges · 424 communities (91 shown, 333 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 457 edges (avg confidence: 0.9)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `22f27d0a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AIScanner.tsx
- react-query.gen.ts
- SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router
- AIScanner.tsx
- HouseholdRepository
- generated/index.ts
- asyncio
- plan_router.py
- identity/application/use_cases.py
- Advisory / Application
- SqlMealRepository
- timing_estimate.py
- plan_repository.py
- identity/interfaces/router.py
- recognition/interfaces/router.py
- Smart Food Guardian: số liệu, bảng và biểu đồ cho báo cáo
- application/sessions.py
- FreshnessCheck.tsx
- cook_router.py
- fixtures/index.ts
- Recognition / Application
- advisory/interfaces/schemas.py
- Recognition / Infrastructure / AI
- mail.py
- InstantMock
- UserAccount
- meals_router.py
- assistant_router.py
- save_body
- crawl_recipes.py
- useSceneStore.ts
- test_shopping.py
- DESIGN.md
- seed_demo.py
- 6. AI / Machine learning
- CookIdeas.tsx
- sqlalchemy
- Toolbox
- cook.py
- dropped
- assistant_ai.py
- 13. Hạn chế và hướng phát triển
- email
- UUID
- 2. Kiến trúc hệ thống
- test_vision.py
- confirm_scan
- Identity / Infrastructure
- Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md)
- Identity / Interfaces
- test_assistant_agent.py
- asyncio
- WeekPanes.tsx
- 11. Hiệu năng và số liệu đo
- 1. Tổng quan
- test_sign_in_methods.py
- 5. Từng module backend
- 8. Giao diện người dùng
- create_scan
- _match
- domain/sessions.py
- MealLog.tsx
- 10. Triển khai
- Chats
- 3. Công nghệ sử dụng
- answer
- FakeSmtp
- 14. Phụ lục
- 9. Kiểm thử và chất lượng
- Frontend PWA, UX & 3D Rules (`/frontend`)
- KitchenAssistant.tsx
- Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp
- 4. Cơ sở dữ liệu
- time_chat.py
- enrich_recipes.py
- eval_freshness_app.py
- test_recipe_import.py
- AppShell.tsx
- graphify usage rules
- Profile.tsx
- refresh_summary
- make_figures.py
- Onboarding.tsx
- Identity / Application
- Recognition / Interfaces
- test_semantic_fallback_needs_a_close_foodkeeper_chunk
- CLAUDE
- Advisory / Domain
- test_profile.py
- post
- advisory/application/use_cases.py
- get
- SFG Setup & Run Guide
- recipes.py
- test_assistant_rules.py
- use_cases.py
- Smart Food Guardian Blueprint
- SqlPlanRepository
- assistant_router.py
- put_meal
- ideas_router.py
- remove_method
- test_sessions.py
- SessionDep

## God Nodes (most connected - your core abstractions)
1. `createQueryKey()` - 49 edges
2. `useSceneStore` - 44 edges
3. `UserAccount` - 39 edges
4. `SqlUserRepository` - 35 edges
5. `SqlAdvisoryRepository` - 34 edges
6. `UserRepository` - 34 edges
7. `SqlMealRepository` - 33 edges
8. `Stock` - 32 edges
9. `SessionRepository` - 31 edges
10. `IdentityRepository` - 31 edges

## Surprising Connections (you probably didn't know these)
- `Tabs` --references--> `Use`  [INFERRED]
  frontend/DESIGN.md → backend/app/modules/advisory/domain/recipes.py
- `5.4 Advisory (tư vấn: hạn dùng, nhắc nhở, trợ lý, bữa ăn, nấu ăn)` --references--> `suggest_zone()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/shelf_life.py
- `6.6 Trợ lý bếp: agent LangGraph + RAG có kiểm soát trích dẫn` --references--> `suggest_recipes()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/application/use_cases.py
- `4.2 Danh sách bảng theo context` --references--> `stock_key()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/cook.py
- `5.4 Advisory (tư vấn: hạn dùng, nhắc nhở, trợ lý, bữa ăn, nấu ăn)` --references--> `stock_key()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/cook.py

## Import Cycles
- 2-file cycle: `frontend/src/components/ui/KitchenMeals.tsx -> frontend/src/components/ui/MealLog.tsx -> frontend/src/components/ui/KitchenMeals.tsx`
- 3-file cycle: `frontend/src/components/ui/KitchenMeals.tsx -> frontend/src/components/ui/WeekPanes.tsx -> frontend/src/components/ui/MealLog.tsx -> frontend/src/components/ui/KitchenMeals.tsx`

## Communities (424 total, 333 thin omitted)

### Community 0 - "AIScanner.tsx"
Cohesion: 0.10
Nodes (19): AIScanner(), reset(), start(), startSample(), startTyping(), blankRow(), FoodSuggestions(), fromItem() (+11 more)

### Community 1 - "react-query.gen.ts"
Cohesion: 0.01
Nodes (350): advisoryCalculatePredictions(), advisoryGetCalendar(), advisoryListNotifications(), advisoryMarkAllNotificationsRead(), advisoryMarkNotificationRead(), advisoryStorageAdvice(), assistantDeleteConversation(), assistantGetConversation() (+342 more)

### Community 2 - "SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router"
Cohesion: 0.22
Nodes (8): 1. Project Overview, 1b. Current Focus: Fresh Food Vision First (user decision 2026-11-23), 2. Context & Memory Routing (Read ONLY when relevant), 3. Skills & Sub-Agents Mapping, 4. Core Non-Negotiable Rules, 5. Handoff Protocol ("chuyển giao"), graphify, SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router

### Community 3 - "AIScanner.tsx"
Cohesion: 0.06
Nodes (17): Providers(), registered, requestId, responseId, Note(), onVisibility(), Toaster(), TONE (+9 more)

### Community 4 - "HouseholdRepository"
Cohesion: 0.13
Nodes (3): ShoppingList, delete_account(), AccountData

### Community 5 - "generated/index.ts"
Cohesion: 0.01
Nodes (523): assistantCreateConversation(), authAddPassword(), authChangePassword(), authConfirmCode(), authConfirmPassword(), authEndSession(), authLinkGoogle(), authListSessions() (+515 more)

### Community 6 - "asyncio"
Cohesion: 0.09
Nodes (10): available(), _identity(), SqlIdentityRepository, add_password(), confirm_code(), forgot_password(), _mail(), _mail_reset_code() (+2 more)

### Community 7 - "plan_router.py"
Cohesion: 0.13
Nodes (14): CookIngredientRead, ingredient_read(), AllergyRead, arrange(), ArrangedRead, ArrangeRequest, AteRequest, FoodUse (+6 more)

### Community 8 - "identity/application/use_cases.py"
Cohesion: 0.13
Nodes (20): _detach(), get_household(), get_me(), join_household(), kitchen_profile(), leave_household(), _new_account(), _owner() (+12 more)

### Community 10 - "Advisory / Application"
Cohesion: 0.29
Nodes (6): Advisory / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 11 - "SqlMealRepository"
Cohesion: 0.14
Nodes (4): SqlMealRepository, MealLog, with_usda(), add_meal()

### Community 13 - "plan_repository.py"
Cohesion: 0.07
Nodes (32): check(), Checked, Kitchen, allergic(), empty_slots(), fill(), late(), lay() (+24 more)

### Community 14 - "identity/interfaces/router.py"
Cohesion: 0.15
Nodes (23): AccountDeletion, AddPasswordRequest, AuthOptions, ChangePasswordRequest, DeviceRead, ForgotPasswordRequest, GoogleLoginRequest, HouseholdUpdate (+15 more)

### Community 15 - "recognition/interfaces/router.py"
Cohesion: 0.13
Nodes (11): suggest_zone(), find_food_names(), list_freshness_foods(), BoxRead, ConfirmItem, FoodSuggestionRead, FreshnessFoodsRead, OpinionRead (+3 more)

### Community 16 - "Smart Food Guardian: số liệu, bảng và biểu đồ cho báo cáo"
Cohesion: 0.05
Nodes (40): 10.1 Chi phí cố định (giả định, thay bằng hóa đơn thật) – `doc/data/costs.csv`, hình `05_break_even.png`, 10.2 Chi phí API theo tính năng, 10. Chi phí vận hành, 1. Địa chỉ truy cập, 2.1 Nguồn, 2.2 Số ảnh của 21 loại (bảng `doc/data/freshness44_per_food.csv`, hình `01_freshness44_per_food.png`), 2.3 Lớp "Other" (bảng `doc/data/other_sources.csv`), 2.4 Cách chia tập (hình `02_split.png`) (+32 more)

### Community 17 - "application/sessions.py"
Cohesion: 0.08
Nodes (17): change_password(), end_device(), end_session(), _expiry(), _hash(), list_devices(), new_code(), new_reset_code() (+9 more)

### Community 19 - "FreshnessCheck.tsx"
Cohesion: 0.08
Nodes (17): frontend/src/components/ui, Interface, Overview, Side Effects, Verification, DOT, foodKeyOf(), Frame (+9 more)

### Community 21 - "cook_router.py"
Cohesion: 0.07
Nodes (35): stock_key(), get_cook_writer(), _dish(), ingredient_json(), SqlCookRepository, CookIdea, CookPick, ask_ai() (+27 more)

### Community 26 - "fixtures/index.ts"
Cohesion: 0.02
Nodes (35): empty, noBody, body, devices, full, googleOnly, open(), photo() (+27 more)

### Community 29 - "Recognition / Application"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Application, Side Effects, Verification

### Community 30 - "advisory/interfaces/schemas.py"
Cohesion: 0.19
Nodes (16): CalendarDay, CalendarOutcomeRead, CalendarRead, IngredientRead, MealPlanRead, MealPlanRequest, NotificationRead, PlannedDayRead (+8 more)

### Community 32 - "Recognition / Infrastructure / AI"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Infrastructure / AI, Side Effects, Verification

### Community 33 - "mail.py"
Cohesion: 0.14
Nodes (6): configured(), _html(), message(), send(), test_a_mail_without_a_code_shows_no_code_box_and_escapes_its_words(), test_mail_goes_out_over_tls_or_to_the_log_outside_production()

### Community 36 - "UserAccount"
Cohesion: 0.10
Nodes (16): account_of(), main_email(), password_of(), set_password(), confirm_password(), google_login(), link_google(), login() (+8 more)

### Community 37 - "meals_router.py"
Cohesion: 0.11
Nodes (10): analyze_meal(), create_meal(), delete_meal(), _drop_photo(), _food(), meal_day(), meal_summary(), _read() (+2 more)

### Community 38 - "assistant_router.py"
Cohesion: 0.04
Nodes (18): system_prompt(), ChatConversation, ChatMessage, ChatSummary, FoodKnowledgeChunk, NutritionFood, PlannedMeal, Recipe (+10 more)

### Community 40 - "save_body"
Cohesion: 0.21
Nodes (6): _body(), preview_kcal(), read_body(), save_body(), BodyProfileIn, BodyProfileRead

### Community 42 - "crawl_recipes.py"
Cohesion: 0.12
Nodes (12): bhx_row(), Blocks, crawl_bhx(), crawl_mealdb(), dish_name(), mealdb_row(), minutes(), save() (+4 more)

### Community 43 - "useSceneStore.ts"
Cohesion: 0.08
Nodes (22): Angle, ANGLES, Compartment, COMPARTMENT_IDS, COMPARTMENTS, CookView, FRIDGE_FILTERS, FridgeFilter (+14 more)

### Community 44 - "test_shopping.py"
Cohesion: 0.12
Nodes (9): _allergic(), clean(), Idea, test_register_stock_consume_discard_summary(), _row(), test_ai_ideas_once_a_day_then_added_or_dismissed(), ideas(), test_clean_ideas_drops_allergens_duplicates_and_figures() (+1 more)

### Community 45 - "DESIGN.md"
Cohesion: 0.06
Nodes (33): 24 px+, >= 3:1) and deep at the bottom (white small text >= 4.5:1), with a frosted rim: inset 0 0 28px 4px white/25, 3D scene now: the closed kitchen of 2026-12-11 (§ v6 HUD, "3D room v8"). What follows is its history;, 3D scene (v5, 2026-12-05): the user's walk-through kitchen, d:\3d\scenes\kitchen_walkthrough_sfg.blend (a copy of, baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window), chosen segment is #4a4641 so it does not vanish into the track). Light muted #3d3d42, dark muted #c9c3b9, Clearer glass (user decisions 2026-12-09): less fill, the same blur. `card`, `panel` and `glass` are white 30 % in light mode, Dark mode (user decisions 2026-12-09): follows the device, Settings › Appearance (Device / Light / Dark) and a quick, exported to public/models/kitchen_scene_v4.glb with a Cycles light map baked from its three area lights (+25 more)

### Community 46 - "seed_demo.py"
Cohesion: 0.05
Nodes (24): plain(), catalogue_of(), load(), main(), merged(), nutrition(), serving_facts(), main() (+16 more)

### Community 47 - "6. AI / Machine learning"
Cohesion: 0.22
Nodes (9): 6.1 Toàn cảnh: AI nào làm gì trong app hiện tại, 6.2 Model độ tươi rau quả: Freshness44, ResNet18 hai đầu ra (đang dùng), 6.3 Model độ tươi thịt: ViT-B/16 hai đầu ra (vòng 2, đang dùng ở máy dev), 6.4 Các vòng classifier trước (giữ cho báo cáo), 6.5 YOLO (Tier 1 cũ, đã bỏ khỏi app ngày 15/12/2026; giữ số liệu cho báo cáo), 6.7 Gemini, 6.8 Tổng hợp dataset, 6.9 Đánh giá tab Đi chợ (Gemini) (+1 more)

### Community 49 - "CookIdeas.tsx"
Cohesion: 0.10
Nodes (31): CookDone(), CookIdeas(), DishArt(), DishCard(), LibraryCard(), Nutrition(), PEOPLE, PickNote() (+23 more)

### Community 52 - "sqlalchemy"
Cohesion: 0.12
Nodes (7): upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade()

### Community 53 - "Toolbox"
Cohesion: 0.15
Nodes (6): _clean(), NutritionSearch, Retriever, Toolbox, Cited, describe()

### Community 54 - "cook.py"
Cohesion: 0.06
Nodes (22): choose(), clean(), CookIngredient, Dish, from_recipe(), harmful(), context_text(), DishGuess (+14 more)

### Community 56 - "assistant_ai.py"
Cohesion: 0.10
Nodes (7): get_assistant(), LangChainAssistant, _messages(), State, _text(), _tool(), run()

### Community 57 - "13. Hạn chế và hướng phát triển"
Cohesion: 0.50
Nodes (4): 13.1 Hạn chế kỹ thuật, 13.2 Việc còn lại theo `PLAN.md` (Handoff 20/12/2026), 13.3 Hướng phát triển, 13. Hạn chế và hướng phát triển

### Community 59 - "UUID"
Cohesion: 0.11
Nodes (6): Member, new_invite_code(), profile_of(), SqlHouseholdRepository, SqlUserRepository, _to_entity()

### Community 60 - "2. Kiến trúc hệ thống"
Cohesion: 0.25
Nodes (8): 2.1 Bố cục monorepo, 2.2 Kiến trúc tổng thể, 2.3 DDD: 5 bounded context, 2.4 Luồng một request, 2.5 Pipeline AI 1: Quét đi chợ bằng Gemini (tab Quét › Đi chợ), 2.6 Pipeline AI 2: Tab Độ tươi bằng ONNX, 2.7 Pipeline AI 3: Trợ lý bếp (agent LangGraph + RAG), 2. Kiến trúc hệ thống

### Community 61 - "test_vision.py"
Cohesion: 0.05
Nodes (20): client(), FakePicker, test_shopping_flow_report_and_barcode(), client(), FakeClassifier, _FakeSession, _gemini_with(), jpeg_with_gps() (+12 more)

### Community 62 - "confirm_scan"
Cohesion: 0.16
Nodes (8): _after_store(), confirm_scan(), _keep_crops(), _run(), store_by_hand(), _stored(), ConfirmRequest, ConfirmResponse

### Community 63 - "Identity / Infrastructure"
Cohesion: 0.29
Nodes (6): Identity / Infrastructure, Interface, Invariants, Overview, Side Effects, Verification

### Community 66 - "Identity / Interfaces"
Cohesion: 0.29
Nodes (6): Identity / Interfaces, Interface, Invariants, Overview, Side Effects, Verification

### Community 67 - "test_assistant_agent.py"
Cohesion: 0.06
Nodes (21): Asker, Leaker, NoStock, Recorder, Talker, test_a_reply_that_starts_with_reasoning_is_asked_again_once(), events(), go() (+13 more)

### Community 68 - "asyncio"
Cohesion: 0.12
Nodes (7): _avatar(), confirm_password(), delete_me(), _drop_photos(), link_google(), upload_avatar(), _user()

### Community 70 - "WeekPanes.tsx"
Cohesion: 0.06
Nodes (55): DishDetail(), Day(), DOT, ExpiryCalendar(), Gone(), Key(), NOTHING, TodayMeals() (+47 more)

### Community 71 - "11. Hiệu năng và số liệu đo"
Cohesion: 0.29
Nodes (7): 11.1 Model, 11.2 Gemini, 11.3 Trợ lý bếp (đo 20/12/2026 trên máy dev), 11.4 Ứng dụng, 11.5 Nhập 10 món: gõ tay và chụp ảnh, 11.6 Chi phí vận hành, 11. Hiệu năng và số liệu đo

### Community 72 - "1. Tổng quan"
Cohesion: 0.29
Nodes (7): 1.1 Bài toán, 1.2 Mục tiêu, 1.3 Người dùng, 1.4 Phạm vi, 1.5 Tính năng chính và mã use case, 1.6 Quy mô mã nguồn (đếm ngày 20/12/2026), 1. Tổng quan

### Community 73 - "test_sign_in_methods.py"
Cohesion: 0.12
Nodes (16): GoogleIdentity, code_for(), confirm(), sign_up(), address(), claims(), emails(), exists() (+8 more)

### Community 74 - "5. Từng module backend"
Cohesion: 0.29
Nodes (7): 5.0 Hệ thống, 5.1 Identity (tài khoản, phiên, bếp chung, hồ sơ), 5.2 Recognition (nhận diện), 5.3 Inventory (kho, giỏ đi chợ), 5.5 Notification, 5.6 Giới hạn tốc độ và hạn mức, 5. Từng module backend

### Community 75 - "8. Giao diện người dùng"
Cohesion: 0.29
Nodes (7): 8.1 Bố cục chung, 8.2 Các tab và màn hình, 8.3 Căn bếp 3D, 8.4 Hệ thống thiết kế (`frontend/DESIGN.md`), 8.5 Đa ngôn ngữ, PWA, thông báo, 8.6 Lấy dữ liệu và kiểu, 8. Giao diện người dùng

### Community 76 - "create_scan"
Cohesion: 0.12
Nodes (9): get_scan(), check_freshness(), create_scan(), get_scan(), list_scans(), _photo(), _read(), FreshnessCheckRead (+1 more)

### Community 79 - "domain/sessions.py"
Cohesion: 0.11
Nodes (8): Identity, method_of(), Device, _first(), PendingSignup, ResetCode, Session, test_a_device_is_named_from_its_user_agent()

### Community 81 - "MealLog.tsx"
Cohesion: 0.11
Nodes (24): amount(), DayRing(), MACROS, Macros(), MealLog(), MealRow(), newId(), Nutrients (+16 more)

### Community 83 - "10. Triển khai"
Cohesion: 0.33
Nodes (6): 10.1 Hạ tầng, 10.2 Container (`docker-compose.prod.yml`), 10.3 CI/CD (`.github/workflows/ci.yml`), 10.4 Biến môi trường (chỉ tên), 10.5 Dữ liệu cần nạp khi dựng mới, 10. Triển khai

### Community 85 - "3. Công nghệ sử dụng"
Cohesion: 0.33
Nodes (6): 3.1 Backend, 3.2 Frontend, 3.3 AI / ML, 3.4 Cơ sở dữ liệu, 3.5 Triển khai, 3. Công nghệ sử dụng

### Community 86 - "answer"
Cohesion: 0.17
Nodes (6): answer(), AssistantModel, Done, with_context(), without_shopping_question(), Tabs

### Community 88 - "14. Phụ lục"
Cohesion: 0.40
Nodes (5): 14. Phụ lục, Phụ lục A. Toàn bộ API (104 operation), Phụ lục B. Danh sách bảng cơ sở dữ liệu, Phụ lục C. Cây thư mục (độ sâu 3, file trong git), Phụ lục D. Thuật ngữ

### Community 90 - "9. Kiểm thử và chất lượng"
Cohesion: 0.40
Nodes (5): 9.1 Quy tắc, 9.2 Kết quả đo ngày 20/12/2026 (lần soạn tài liệu này tự chạy), 9.3 Các file test, 9.4 Kiểm thử khác, 9. Kiểm thử và chất lượng

### Community 91 - "Frontend PWA, UX & 3D Rules (`/frontend`)"
Cohesion: 0.40
Nodes (4): 1. Tech Stack & Design System, 2. Scanning & Human-in-the-Loop UX (UC1, UC11), 3. Three.js (R3F) & GSAP Performance Rules, Frontend PWA, UX & 3D Rules (`/frontend`)

### Community 92 - "KitchenAssistant.tsx"
Cohesion: 0.16
Nodes (18): Block, blocksOf(), KitchenAssistant(), select(), send(), Pending, readActive(), Reply() (+10 more)

### Community 93 - "Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp"
Cohesion: 0.25
Nodes (7): 12.1 Các quyết định lớn đã đảo chiều (đáng thảo luận trong báo cáo), 12. Lịch sử phát triển và các quyết định, 7.1 Luật an toàn thực phẩm (quy tắc 4.1 của dự án), 7.2 Human-in-the-loop, 7.3 Quyền riêng tư và bảo mật, 7. An toàn thực phẩm và quyền riêng tư, Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp

### Community 95 - "4. Cơ sở dữ liệu"
Cohesion: 0.50
Nodes (4): 4.1 Tổng quan, 4.3 Migration (Alembic, 26 bản), 4.4 Dữ liệu nạp sẵn (đếm trên DB dev ngày 20/12/2026), 4. Cơ sở dữ liệu

### Community 97 - "enrich_recipes.py"
Cohesion: 0.22
Nodes (12): ask(), bhx_prompt(), Dish, Dishes, enrich(), generate(), Ingredient, load() (+4 more)

### Community 101 - "eval_freshness_app.py"
Cohesion: 0.17
Nodes (4): f1(), main(), raw_top(), summary()

### Community 102 - "test_recipe_import.py"
Cohesion: 0.22
Nodes (6): same_row(), _row(), test_bhx_article_keeps_the_first_recipe_only(), test_ingredients_tie_to_the_catalogue_by_vietnamese_name(), test_serving_facts_only_when_the_figures_hold(), test_usda_rows_must_name_the_same_food()

### Community 103 - "AppShell.tsx"
Cohesion: 0.05
Nodes (51): v6 Simple HUD (user decision 2026-12-05, Figma page "v6 — Simple HUD"), ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton() (+43 more)

### Community 110 - "Profile.tsx"
Cohesion: 0.05
Nodes (65): CSP, nextConfig, SECURITY_HEADERS, DeleteAccount(), Action(), run(), CodeStep(), mainEmail() (+57 more)

### Community 112 - "refresh_summary"
Cohesion: 0.36
Nodes (3): ChatStore, history_of(), refresh_summary()

### Community 117 - "Onboarding.tsx"
Cohesion: 0.09
Nodes (31): ACTIVITY, ALLERGIES, ART, BodyStep(), Choices(), Cluster(), DIETS, Figure() (+23 more)

### Community 118 - "Identity / Application"
Cohesion: 0.29
Nodes (6): Identity / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 124 - "Recognition / Interfaces"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Interfaces, Side Effects, Verification

### Community 153 - "Advisory / Domain"
Cohesion: 0.29
Nodes (6): Advisory / Domain, Interface, Invariants, Overview, Side Effects, Verification

### Community 157 - "test_profile.py"
Cohesion: 0.09
Nodes (19): delete_accounts(), _delete(), _id(), test_alone_everything_goes(), test_shared_kitchen_keeps_its_food(), test_the_shared_demo_account_cannot_be_deleted(), body(), me() (+11 more)

### Community 160 - "post"
Cohesion: 0.15
Nodes (12): EmailNotVerified, google_login(), _language(), login(), logout(), refresh(), reset_password(), _set_cookies() (+4 more)

### Community 173 - "advisory/application/use_cases.py"
Cohesion: 0.07
Nodes (26): AdvisoryRepository, browse_recipes(), calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read() (+18 more)

### Community 175 - "get"
Cohesion: 0.18
Nodes (5): household_events(), options(), read_kitchen_profile(), read_me(), get()

### Community 186 - "SFG Setup & Run Guide"
Cohesion: 0.06
Nodes (20): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, freshness_routing.json (7 routed classes), Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), USDA FoodData Central, USDA FoodKeeper (+12 more)

### Community 200 - "recipes.py"
Cohesion: 0.11
Nodes (26): usable(), _best_first(), browse(), _fits(), Ingredient, _match(), name_key(), plan_week() (+18 more)

### Community 201 - "test_assistant_rules.py"
Cohesion: 0.11
Nodes (19): check_reply(), is_thinking(), _keeps(), _kinds(), plain_history(), Reply, _split_citations(), visible_so_far() (+11 more)

### Community 215 - "use_cases.py"
Cohesion: 0.11
Nodes (8): analyse(), confirm_scan(), list_scans(), _new_entry(), run_scan(), start_scan(), store_by_hand(), store_crops()

### Community 240 - "Smart Food Guardian Blueprint"
Cohesion: 0.25
Nodes (7): Global Invariants, Global Side Effects, Local Interface & Invariants, Smart Food Guardian Blueprint, Subdirectories & System Boundaries, System Overview, System Verification

### Community 262 - "SqlPlanRepository"
Cohesion: 0.14
Nodes (12): SqlPlanRepository, CookedRequest, _everyone(), _log_portion(), meal_cooked(), meal_eaten(), move_meal(), _people() (+4 more)

### Community 274 - "assistant_router.py"
Cohesion: 0.10
Nodes (9): profile_text(), title_of(), create_conversation(), delete_conversation(), get_conversation(), list_conversations(), _owned(), _quota() (+1 more)

### Community 353 - "put_meal"
Cohesion: 0.09
Nodes (11): scaled(), AiDishRequest, Allergic, _allergies(), ask_one_dish(), _eaten(), EatenDishRead, get_plan() (+3 more)

### Community 372 - "ideas_router.py"
Cohesion: 0.11
Nodes (8): add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead, list_ideas(), _read()

### Community 400 - "remove_method"
Cohesion: 0.24
Nodes (4): current_id(), change_password(), list_sessions(), remove_method()

### Community 512 - "test_sessions.py"
Cohesion: 0.11
Nodes (24): AuthIdentity, AuthSession, BodyRow, Household, PasswordReset, PendingSignupRow, User, unverify() (+16 more)

### Community 601 - "SessionDep"
Cohesion: 0.14
Nodes (15): delete_avatar(), end_session(), _household(), join_household(), leave_household(), read_household(), read_stats(), regenerate_invite_code() (+7 more)

## Knowledge Gaps
- **14 isolated node(s):** `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)`, `freshness_assessments table`, `freshness_routing.json (7 routed classes)` (+9 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1386 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **333 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window)` connect `DESIGN.md` to `useSceneStore.ts`, `answer`, `AppShell.tsx`?**
  _High betweenness centrality (0.388) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `UserAccount` (e.g. with `confirm_password()` and `_detach()`) actually correct?**
  _`UserAccount` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)` to the rest of the system?**
  _14 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AIScanner.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.09885057471264368 - nodes in this community are weakly interconnected._
- **Why does `Tabs` connect `answer` to `recipes.py`, `DESIGN.md`?**
  _High betweenness centrality (0.373) - this node is a cross-community bridge._
- **Should `react-query.gen.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.007960927960927962 - nodes in this community are weakly interconnected._
- **Why does `panelOf()` connect `useSceneStore.ts` to `DESIGN.md`, `AppShell.tsx`?**
  _High betweenness centrality (0.369) - this node is a cross-community bridge._