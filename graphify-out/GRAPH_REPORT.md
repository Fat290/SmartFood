# Graph Report - apps  (2026-12-22)

## Corpus Check
- 502 files · ~550,811 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 60 file(s) not represented in the graph (top: .glb 26, .csv 12, (none) 10)

## Summary
- 4003 nodes · 10037 edges · 417 communities (99 shown, 318 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 459 edges (avg confidence: 0.9)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `b3e8129c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AIScanner.tsx
- react-query.gen.ts
- SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router
- AIScanner.tsx
- HouseholdRepository
- generated/index.ts
- exceptions.py
- identity/application/use_cases.py
- Advisory / Application
- sdk.gen.ts
- timing_estimate.py
- cook.py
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
- typing
- createInfiniteParams
- crawl_recipes.py
- useSceneStore.ts
- test_shopping.py
- DESIGN.md
- seed_family.py
- 6. AI / Machine learning
- CookIdeas.tsx
- plan_repository.py
- sqlalchemy
- Toolbox
- test_plan.py
- identity/infrastructure/repository.py
- ._graph
- 13. Hạn chế và hướng phát triển
- SqlCookRepository
- UUID
- 2. Kiến trúc hệ thống
- test_vision.py
- confirm_scan
- Identity / Infrastructure
- Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md)
- Identity / Interfaces
- toolbox
- asyncio
- test_cook.py
- WeekPanes.tsx
- 11. Hiệu năng và số liệu đo
- 1. Tổng quan
- test_sign_in_methods.py
- 5. Từng module backend
- 8. Giao diện người dùng
- create_scan
- notifications.py
- domain/sessions.py
- cook_ai.py
- MealLog.tsx
- assistant_ai.py
- 10. Triển khai
- Chats
- 3. Công nghệ sử dụng
- UserAccount
- FakeSmtp
- 14. Phụ lục
- Recorder
- 9. Kiểm thử và chất lượng
- Frontend PWA, UX & 3D Rules (`/frontend`)
- KitchenAssistant.tsx
- Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp
- Leaker
- time_chat.py
- enrich_recipes.py
- eval_freshness_app.py
- test_recipe_import.py
- AppShell.tsx
- graphify usage rules
- Profile.tsx
- send_message
- make_figures.py
- Onboarding.tsx
- Identity / Application
- Any
- Blocks
- Recognition / Interfaces
- application/assistant.py
- Talker
- _run
- 7. An toàn thực phẩm và quyền riêng tư
- CLAUDE
- Advisory / Domain
- test_profile.py
- post
- advisory/application/use_cases.py
- household_events
- SFG Setup & Run Guide
- recipes.py
- test_assistant_rules.py
- use_cases.py
- Smart Food Guardian Blueprint
- plan_router.py
- assistant_router.py
- Allergic
- ideas_router.py
- SqlUserRepository
- test_food_just_added_or_changed_is_told_at_once
- test_sessions.py
- max_body
- SessionDep

## God Nodes (most connected - your core abstractions)
1. `createQueryKey()` - 49 edges
2. `useSceneStore` - 46 edges
3. `UserAccount` - 39 edges
4. `SqlAdvisoryRepository` - 39 edges
5. `SqlMealRepository` - 35 edges
6. `SqlUserRepository` - 35 edges
7. `UserRepository` - 34 edges
8. `Stock` - 32 edges
9. `User` - 32 edges
10. `SessionRepository` - 31 edges

## Surprising Connections (you probably didn't know these)
- `Tabs` --references--> `Use`  [INFERRED]
  frontend/DESIGN.md → backend/app/modules/advisory/domain/recipes.py
- `Tabs` --references--> `Done`  [INFERRED]
  frontend/DESIGN.md → backend/app/modules/advisory/application/assistant.py
- `5.4 Advisory (tư vấn: hạn dùng, nhắc nhở, trợ lý, bữa ăn, nấu ăn)` --references--> `predict()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/shelf_life.py
- `5.4 Advisory (tư vấn: hạn dùng, nhắc nhở, trợ lý, bữa ăn, nấu ăn)` --references--> `suggest_zone()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/shelf_life.py
- `6.6 Trợ lý bếp: agent LangGraph + RAG có kiểm soát trích dẫn` --references--> `suggest_recipes()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/application/use_cases.py

## Import Cycles
- 2-file cycle: `frontend/src/components/ui/KitchenMeals.tsx -> frontend/src/components/ui/MealLog.tsx -> frontend/src/components/ui/KitchenMeals.tsx`
- 3-file cycle: `frontend/src/components/ui/KitchenMeals.tsx -> frontend/src/components/ui/WeekPanes.tsx -> frontend/src/components/ui/MealLog.tsx -> frontend/src/components/ui/KitchenMeals.tsx`

## Communities (417 total, 318 thin omitted)

### Community 0 - "AIScanner.tsx"
Cohesion: 0.08
Nodes (23): AIScanner(), reset(), start(), startSample(), startTyping(), blankRow(), FoodSuggestions(), fromItem() (+15 more)

### Community 1 - "react-query.gen.ts"
Cohesion: 0.01
Nodes (302): advisoryCalculatePredictions(), advisoryGetCalendar(), advisoryMarkNotificationRead(), advisoryStorageAdvice(), assistantCreateConversation(), assistantDeleteConversation(), assistantGetConversation(), authChangePassword() (+294 more)

### Community 2 - "SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router"
Cohesion: 0.22
Nodes (8): 1. Project Overview, 1b. Current Focus: Fresh Food Vision First (user decision 2026-11-23), 2. Context & Memory Routing (Read ONLY when relevant), 3. Skills & Sub-Agents Mapping, 4. Core Non-Negotiable Rules, 5. Handoff Protocol ("chuyển giao"), graphify, SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router

### Community 3 - "AIScanner.tsx"
Cohesion: 0.05
Nodes (24): Providers(), registered, requestId, responseId, ACT_KIND, FRESH_GROUPS, STEPS, Task (+16 more)

### Community 5 - "generated/index.ts"
Cohesion: 0.01
Nodes (309): authAddPassword(), authConfirmPassword(), cookMealCooked(), cookMealEaten(), householdsHouseholdEvents(), mealsAnalyzeMeal(), mealsMealDay(), usersSaveBody() (+301 more)

### Community 6 - "exceptions.py"
Cohesion: 0.06
Nodes (20): BodyLimitMiddleware, counted(), _refuse(), Conflict, domain_error_handler(), DomainError, Forbidden, InvalidInput (+12 more)

### Community 8 - "identity/application/use_cases.py"
Cohesion: 0.12
Nodes (20): _detach(), get_household(), get_me(), join_household(), kitchen_profile(), leave_household(), _new_account(), _owner() (+12 more)

### Community 10 - "Advisory / Application"
Cohesion: 0.29
Nodes (6): Advisory / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 11 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (209): advisoryMarkAllNotificationsRead(), authConfirmCode(), authLinkGoogle(), authOptions(), authRemoveMethod(), cookArrange(), cookAskOneDish(), cookCookMealDraft() (+201 more)

### Community 12 - "timing_estimate.py"
Cohesion: 0.14
Nodes (3): main(), prefix(), telex_keys()

### Community 13 - "cook.py"
Cohesion: 0.11
Nodes (15): check(), Checked, harmful(), Kitchen, usable(), allergic(), empty_slots(), fill() (+7 more)

### Community 14 - "identity/interfaces/router.py"
Cohesion: 0.12
Nodes (27): _body(), preview_kcal(), read_body(), save_body(), AccountDeletion, AddPasswordRequest, AuthOptions, BodyProfileIn (+19 more)

### Community 15 - "recognition/interfaces/router.py"
Cohesion: 0.14
Nodes (15): suggest_zone(), _match(), _read(), BoxRead, ConfirmItem, ConfirmRequest, FoodSuggestionRead, FreshnessCheckRead (+7 more)

### Community 16 - "Smart Food Guardian: số liệu, bảng và biểu đồ cho báo cáo"
Cohesion: 0.05
Nodes (40): 10.1 Chi phí cố định (giả định, thay bằng hóa đơn thật) – `doc/data/costs.csv`, hình `05_break_even.png`, 10.2 Chi phí API theo tính năng, 10. Chi phí vận hành, 1. Địa chỉ truy cập, 2.1 Nguồn, 2.2 Số ảnh của 21 loại (bảng `doc/data/freshness44_per_food.csv`, hình `01_freshness44_per_food.png`), 2.3 Lớp "Other" (bảng `doc/data/other_sources.csv`), 2.4 Cách chia tập (hình `02_split.png`) (+32 more)

### Community 17 - "application/sessions.py"
Cohesion: 0.08
Nodes (16): end_device(), end_session(), _expiry(), _hash(), list_devices(), new_code(), _new_secret(), _read() (+8 more)

### Community 19 - "FreshnessCheck.tsx"
Cohesion: 0.06
Nodes (32): frontend/src/components/ui, Interface, Overview, Side Effects, Verification, DOT, foodKeyOf(), Frame (+24 more)

### Community 21 - "cook_router.py"
Cohesion: 0.08
Nodes (34): stock_key(), get_cook_writer(), CookPick, ask_ai(), ask_cook_ideas(), _browse(), _card(), CookAsk (+26 more)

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
Cohesion: 0.11
Nodes (9): available(), configured(), _html(), message(), send(), add_password(), confirm_code(), options() (+1 more)

### Community 36 - "UserAccount"
Cohesion: 0.10
Nodes (14): change_password(), main_email(), password_of(), set_password(), confirm_password(), google_login(), link_google(), login() (+6 more)

### Community 37 - "meals_router.py"
Cohesion: 0.06
Nodes (15): SqlMealRepository, MealLog, with_usda(), add_meal(), analyze_meal(), create_meal(), delete_meal(), _drop_photo() (+7 more)

### Community 38 - "typing"
Cohesion: 0.08
Nodes (12): ingredients_of(), ChatConversation, ChatMessage, ChatSummary, FoodKnowledgeChunk, NutritionFood, Recipe, RecipeIngredient (+4 more)

### Community 40 - "createInfiniteParams"
Cohesion: 0.07
Nodes (29): advisoryListNotifications(), assistantListConversations(), cookGetPlan(), cookListLibrary(), inventoryListEntries(), mealsMealSummary(), shoppingListItems(), visionListScans() (+21 more)

### Community 42 - "crawl_recipes.py"
Cohesion: 0.18
Nodes (11): bhx_row(), crawl_bhx(), crawl_mealdb(), dish_name(), mealdb_row(), minutes(), save(), steps_of() (+3 more)

### Community 43 - "useSceneStore.ts"
Cohesion: 0.08
Nodes (23): PlannedMealRead, Angle, ANGLES, Compartment, COMPARTMENT_IDS, COMPARTMENTS, CookView, FRIDGE_FILTERS (+15 more)

### Community 44 - "test_shopping.py"
Cohesion: 0.10
Nodes (9): _allergic(), clean(), context_text(), Idea, _row(), test_ai_ideas_once_a_day_then_added_or_dismissed(), ideas(), test_clean_ideas_drops_allergens_duplicates_and_figures() (+1 more)

### Community 45 - "DESIGN.md"
Cohesion: 0.06
Nodes (35): 24 px+, >= 3:1) and deep at the bottom (white small text >= 4.5:1), with a frosted rim: inset 0 0 28px 4px white/25, 3D scene now: the closed kitchen of 2026-12-11 (§ v6 HUD, "3D room v8"). What follows is its history;, 3D scene (v5, 2026-12-05): the user's walk-through kitchen, d:\3d\scenes\kitchen_walkthrough_sfg.blend (a copy of, baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window), chosen segment is #4a4641 so it does not vanish into the track). Light muted #3d3d42, dark muted #c9c3b9, Clearer glass (user decisions 2026-12-09): less fill, the same blur. `card`, `panel` and `glass` are white 30 % in light mode, Dark mode (user decisions 2026-12-09): follows the device, Settings › Appearance (Device / Light / Dark) and a quick, exported to public/models/kitchen_scene_v4.glb with a Cycles light map baked from its three area lights (+27 more)

### Community 46 - "seed_family.py"
Cohesion: 0.07
Nodes (20): ingredient_json(), main(), report(), seed(), accounts(), at(), cart(), main() (+12 more)

### Community 47 - "6. AI / Machine learning"
Cohesion: 0.22
Nodes (9): 6.1 Toàn cảnh: AI nào làm gì trong app hiện tại, 6.2 Model độ tươi rau quả: Freshness44, ResNet18 hai đầu ra (đang dùng), 6.3 Model độ tươi thịt: ViT-B/16 hai đầu ra (vòng 2, đang dùng ở máy dev), 6.4 Các vòng classifier trước (giữ cho báo cáo), 6.5 YOLO (Tier 1 cũ, đã bỏ khỏi app ngày 15/12/2026; giữ số liệu cho báo cáo), 6.7 Gemini, 6.8 Tổng hợp dataset, 6.9 Đánh giá tab Đi chợ (Gemini) (+1 more)

### Community 49 - "CookIdeas.tsx"
Cohesion: 0.09
Nodes (38): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), LibraryCard(), Nutrition(), PEOPLE (+30 more)

### Community 50 - "plan_repository.py"
Cohesion: 0.14
Nodes (8): Meal, PlannedMeal, _coming(), kitchen_of(), meal_of(), meals_of_food(), menu_of(), SqlPlanRepository

### Community 52 - "sqlalchemy"
Cohesion: 0.12
Nodes (7): upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade()

### Community 53 - "Toolbox"
Cohesion: 0.16
Nodes (5): _clean(), NutritionSearch, Retriever, Toolbox, Cited

### Community 54 - "test_plan.py"
Cohesion: 0.09
Nodes (20): CookIngredient, Dish, from_recipe(), GeminiCookWriter, _eaten(), test_ideas_and_saved(), dishes(), dish() (+12 more)

### Community 55 - "identity/infrastructure/repository.py"
Cohesion: 0.13
Nodes (11): AuthIdentity, AuthSession, BodyRow, Household, PasswordReset, User, _identity(), _delete() (+3 more)

### Community 56 - "._graph"
Cohesion: 0.19
Nodes (4): _messages(), _text(), _tool(), run()

### Community 57 - "13. Hạn chế và hướng phát triển"
Cohesion: 0.50
Nodes (4): 13.1 Hạn chế kỹ thuật, 13.2 Việc còn lại theo `PLAN.md` (Handoff 20/12/2026), 13.3 Hướng phát triển, 13. Hạn chế và hướng phát triển

### Community 58 - "SqlCookRepository"
Cohesion: 0.17
Nodes (4): _dish(), SqlCookRepository, CookIdea, cook_meal_draft()

### Community 59 - "UUID"
Cohesion: 0.10
Nodes (4): Member, new_invite_code(), SqlHouseholdRepository, SqlIdentityRepository

### Community 60 - "2. Kiến trúc hệ thống"
Cohesion: 0.25
Nodes (8): 2.1 Bố cục monorepo, 2.2 Kiến trúc tổng thể, 2.3 DDD: 5 bounded context, 2.4 Luồng một request, 2.5 Pipeline AI 1: Quét đi chợ bằng Gemini (tab Quét › Đi chợ), 2.6 Pipeline AI 2: Tab Độ tươi bằng ONNX, 2.7 Pipeline AI 3: Trợ lý bếp (agent LangGraph + RAG), 2. Kiến trúc hệ thống

### Community 61 - "test_vision.py"
Cohesion: 0.05
Nodes (20): find_foods(), test_shopping_flow_report_and_barcode(), client(), FakeClassifier, _FakeSession, _gemini_with(), jpeg_with_gps(), _Overloaded (+12 more)

### Community 62 - "confirm_scan"
Cohesion: 0.23
Nodes (6): _after_store(), confirm_scan(), _keep_crops(), store_by_hand(), _stored(), ConfirmResponse

### Community 63 - "Identity / Infrastructure"
Cohesion: 0.29
Nodes (6): Identity / Infrastructure, Interface, Invariants, Overview, Side Effects, Verification

### Community 66 - "Identity / Interfaces"
Cohesion: 0.29
Nodes (6): Identity / Interfaces, Interface, Invariants, Overview, Side Effects, Verification

### Community 67 - "toolbox"
Cohesion: 0.20
Nodes (8): NoStock, test_a_shopping_question_needs_its_button(), reply(), go(), test_kitchen_and_summary_reach_the_prompt_before_the_question(), go(), test_week_menu_is_part_of_the_kitchen_source(), toolbox()

### Community 68 - "asyncio"
Cohesion: 0.09
Nodes (11): _avatar(), delete_avatar(), _drop_photos(), forgot_password(), _mail(), _mail_reset_code(), _mail_signup(), register() (+3 more)

### Community 69 - "test_cook.py"
Cohesion: 0.13
Nodes (8): choose(), clean(), dish(), FakePicker, test_ai_picks_from_the_library(), test_choose_keeps_valid_picks_drops_figures_and_fills_by_code(), test_recipe_library_and_copies(), test_spoiled_food_is_never_an_ingredient()

### Community 70 - "WeekPanes.tsx"
Cohesion: 0.06
Nodes (60): Day(), DOT, ExpiryCalendar(), Gone(), Key(), NOTHING, ActionCard(), Actions() (+52 more)

### Community 71 - "11. Hiệu năng và số liệu đo"
Cohesion: 0.29
Nodes (7): 11.1 Model, 11.2 Gemini, 11.3 Trợ lý bếp (đo 20/12/2026 trên máy dev), 11.4 Ứng dụng, 11.5 Nhập 10 món: gõ tay và chụp ảnh, 11.6 Chi phí vận hành, 11. Hiệu năng và số liệu đo

### Community 72 - "1. Tổng quan"
Cohesion: 0.29
Nodes (7): 1.1 Bài toán, 1.2 Mục tiêu, 1.3 Người dùng, 1.4 Phạm vi, 1.5 Tính năng chính và mã use case, 1.6 Quy mô mã nguồn (đếm ngày 20/12/2026), 1. Tổng quan

### Community 73 - "test_sign_in_methods.py"
Cohesion: 0.06
Nodes (33): GoogleIdentity, PendingSignupRow, code_for(), confirm(), delete_accounts(), sign_up(), unverify(), test_shelf_life_calendar_reminders_recipes_assistant() (+25 more)

### Community 74 - "5. Từng module backend"
Cohesion: 0.25
Nodes (8): 5.0 Hệ thống, 5.1 Identity (tài khoản, phiên, bếp chung, hồ sơ), 5.2 Recognition (nhận diện), 5.3 Inventory (kho, giỏ đi chợ), 5.4 Advisory (tư vấn: hạn dùng, nhắc nhở, trợ lý, bữa ăn, nấu ăn), 5.5 Notification, 5.6 Giới hạn tốc độ và hạn mức, 5. Từng module backend

### Community 75 - "8. Giao diện người dùng"
Cohesion: 0.29
Nodes (7): 8.1 Bố cục chung, 8.2 Các tab và màn hình, 8.3 Căn bếp 3D, 8.4 Hệ thống thiết kế (`frontend/DESIGN.md`), 8.5 Đa ngôn ngữ, PWA, thông báo, 8.6 Lấy dữ liệu và kiểu, 8. Giao diện người dùng

### Community 76 - "create_scan"
Cohesion: 0.11
Nodes (7): check_freshness(), create_scan(), find_food_names(), get_scan(), list_freshness_foods(), list_scans(), _photo()

### Community 78 - "notifications.py"
Cohesion: 0.15
Nodes (12): digest(), Due, due(), just_reached(), with_meal(), system_prompt(), 2. Engineering, Privacy & Cloud-Ready Rules, Backend DDD & AI Serving Rules (`/backend`) (+4 more)

### Community 79 - "domain/sessions.py"
Cohesion: 0.15
Nodes (6): method_of(), Device, _first(), PendingSignup, ResetCode, test_a_device_is_named_from_its_user_agent()

### Community 80 - "cook_ai.py"
Cohesion: 0.21
Nodes (6): DishGuess, DishList, IngredientGuess, kitchen_text(), Pick, PickList

### Community 81 - "MealLog.tsx"
Cohesion: 0.09
Nodes (27): amount(), MACROS, Macros(), MealLog(), MealRow(), newId(), Nutrients, Part (+19 more)

### Community 82 - "assistant_ai.py"
Cohesion: 0.15
Nodes (3): get_assistant(), LangChainAssistant, State

### Community 83 - "10. Triển khai"
Cohesion: 0.33
Nodes (6): 10.1 Hạ tầng, 10.2 Container (`docker-compose.prod.yml`), 10.3 CI/CD (`.github/workflows/ci.yml`), 10.4 Biến môi trường (chỉ tên), 10.5 Dữ liệu cần nạp khi dựng mới, 10. Triển khai

### Community 85 - "3. Công nghệ sử dụng"
Cohesion: 0.33
Nodes (6): 3.1 Backend, 3.2 Frontend, 3.3 AI / ML, 3.4 Cơ sở dữ liệu, 3.5 Triển khai, 3. Công nghệ sử dụng

### Community 86 - "UserAccount"
Cohesion: 0.21
Nodes (6): account_of(), new_reset_code(), start_password(), UserAccount, _to_entity(), test_the_demo_account_adds_no_password()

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
Cohesion: 0.12
Nodes (23): Block, blocksOf(), KitchenAssistant(), select(), send(), Pending, readActive(), Reply() (+15 more)

### Community 93 - "Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp"
Cohesion: 0.25
Nodes (7): 12.1 Các quyết định lớn đã đảo chiều (đáng thảo luận trong báo cáo), 12. Lịch sử phát triển và các quyết định, 4.1 Tổng quan, 4.3 Migration (Alembic, 26 bản), 4.4 Dữ liệu nạp sẵn (đếm trên DB dev ngày 20/12/2026), 4. Cơ sở dữ liệu, Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp

### Community 95 - "Leaker"
Cohesion: 0.25
Nodes (7): Leaker, test_a_reply_that_starts_with_reasoning_is_asked_again_once(), events(), go(), test_agent_runs_tools_and_answers_after_the_last_round(), call(), go()

### Community 97 - "enrich_recipes.py"
Cohesion: 0.23
Nodes (12): ask(), bhx_prompt(), Dish, Dishes, enrich(), generate(), Ingredient, load() (+4 more)

### Community 101 - "eval_freshness_app.py"
Cohesion: 0.20
Nodes (4): f1(), main(), raw_top(), summary()

### Community 102 - "test_recipe_import.py"
Cohesion: 0.12
Nodes (13): plain(), catalogue_of(), load(), main(), merged(), nutrition(), same_row(), serving_facts() (+5 more)

### Community 103 - "AppShell.tsx"
Cohesion: 0.06
Nodes (38): ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton(), MealsPanel() (+30 more)

### Community 110 - "Profile.tsx"
Cohesion: 0.05
Nodes (67): CSP, nextConfig, SECURITY_HEADERS, DeleteAccount(), Action(), run(), CodeStep(), mainEmail() (+59 more)

### Community 112 - "send_message"
Cohesion: 0.12
Nodes (7): AssistantModel, ChatStore, history_of(), profile_text(), refresh_summary(), title_of(), send_message()

### Community 117 - "Onboarding.tsx"
Cohesion: 0.10
Nodes (27): ACTIVITY, ALLERGIES, ART, BodyStep(), Choices(), Cluster(), DIETS, Figure() (+19 more)

### Community 118 - "Identity / Application"
Cohesion: 0.29
Nodes (6): Identity / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 124 - "Recognition / Interfaces"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Interfaces, Side Effects, Verification

### Community 126 - "application/assistant.py"
Cohesion: 0.08
Nodes (16): ShoppingList, describe(), FoodKeeperRecord, match_record(), predict(), StorageWindow, to_days(), _vi_target() (+8 more)

### Community 133 - "Talker"
Cohesion: 0.40
Nodes (3): Talker, test_the_stream_never_sends_an_unchecked_figure(), go()

### Community 135 - "7. An toàn thực phẩm và quyền riêng tư"
Cohesion: 0.50
Nodes (4): 7.1 Luật an toàn thực phẩm (quy tắc 4.1 của dự án), 7.2 Human-in-the-loop, 7.3 Quyền riêng tư và bảo mật, 7. An toàn thực phẩm và quyền riêng tư

### Community 153 - "Advisory / Domain"
Cohesion: 0.29
Nodes (6): Advisory / Domain, Interface, Invariants, Overview, Side Effects, Verification

### Community 157 - "test_profile.py"
Cohesion: 0.11
Nodes (14): _id(), body(), me(), test_a_deleted_photo_leaves_the_delivery_cache_too(), test_a_new_account_is_asked_its_profile_once(), test_avatar_is_a_small_square_without_metadata(), test_body_data_is_kept_for_its_owner_alone(), test_changing_the_password_signs_the_other_devices_out() (+6 more)

### Community 160 - "post"
Cohesion: 0.14
Nodes (13): EmailNotVerified, delete_me(), google_login(), _language(), login(), logout(), refresh(), reset_password() (+5 more)

### Community 173 - "advisory/application/use_cases.py"
Cohesion: 0.11
Nodes (15): AdvisoryRepository, browse_recipes(), calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read() (+7 more)

### Community 186 - "SFG Setup & Run Guide"
Cohesion: 0.06
Nodes (20): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, freshness_routing.json (7 routed classes), Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), USDA FoodData Central, USDA FoodKeeper (+12 more)

### Community 200 - "recipes.py"
Cohesion: 0.14
Nodes (23): _best_first(), browse(), _fits(), Ingredient, _match(), name_key(), plan_week(), _plannable() (+15 more)

### Community 201 - "test_assistant_rules.py"
Cohesion: 0.09
Nodes (23): answer(), Done, with_context(), check_reply(), is_thinking(), _keeps(), _kinds(), plain_history() (+15 more)

### Community 215 - "use_cases.py"
Cohesion: 0.10
Nodes (9): analyse(), confirm_scan(), get_scan(), list_scans(), _new_entry(), run_scan(), start_scan(), store_by_hand() (+1 more)

### Community 240 - "Smart Food Guardian Blueprint"
Cohesion: 0.25
Nodes (7): Global Invariants, Global Side Effects, Local Interface & Invariants, Smart Food Guardian Blueprint, Subdirectories & System Boundaries, System Overview, System Verification

### Community 262 - "plan_router.py"
Cohesion: 0.08
Nodes (31): AiDishRequest, _allergies(), AllergyRead, arrange(), ArrangedRead, ArrangeRequest, ask_one_dish(), AteRequest (+23 more)

### Community 274 - "assistant_router.py"
Cohesion: 0.07
Nodes (10): create_conversation(), delete_conversation(), get_conversation(), list_conversations(), _message(), _owned(), _quota(), client() (+2 more)

### Community 372 - "ideas_router.py"
Cohesion: 0.11
Nodes (8): add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead, list_ideas(), _read()

### Community 400 - "SqlUserRepository"
Cohesion: 0.12
Nodes (11): current_id(), SqlUserRepository, change_password(), confirm_password(), link_google(), list_sessions(), read_me(), remove_method() (+3 more)

### Community 512 - "test_sessions.py"
Cohesion: 0.12
Nodes (18): age(), browser(), email(), google(), renew(), reset(), sessions_of(), test_a_used_token_ends_the_session_for_everyone() (+10 more)

### Community 542 - "max_body"
Cohesion: 0.33
Nodes (3): max_body(), AnyId, test_every_photo_route_takes_a_full_size_photo()

### Community 601 - "SessionDep"
Cohesion: 0.15
Nodes (14): end_session(), _household(), join_household(), leave_household(), read_household(), read_kitchen_profile(), read_stats(), regenerate_invite_code() (+6 more)

## Knowledge Gaps
- **14 isolated node(s):** `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)`, `freshness_assessments table`, `freshness_routing.json (7 routed classes)` (+9 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1421 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **318 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window)` connect `DESIGN.md` to `useSceneStore.ts`?**
  _High betweenness centrality (0.389) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `UserAccount` (e.g. with `confirm_password()` and `_detach()`) actually correct?**
  _`UserAccount` has 15 INFERRED edges - model-reasoned connections that need verification._
- **What connects `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)` to the rest of the system?**
  _14 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AIScanner.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.08403361344537816 - nodes in this community are weakly interconnected._
- **Why does `Tabs` connect `DESIGN.md` to `recipes.py`, `test_assistant_rules.py`?**
  _High betweenness centrality (0.381) - this node is a cross-community bridge._
- **Should `react-query.gen.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.007881709223553935 - nodes in this community are weakly interconnected._
- **Why does `panelOf()` connect `useSceneStore.ts` to `DESIGN.md`, `AppShell.tsx`?**
  _High betweenness centrality (0.378) - this node is a cross-community bridge._