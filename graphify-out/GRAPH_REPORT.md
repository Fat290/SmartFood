# Graph Report - apps  (2026-12-24)

## Corpus Check
- 504 files · ~551,407 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 60 file(s) not represented in the graph (top: .glb 26, .csv 12, (none) 10)

## Summary
- 4015 nodes · 10048 edges · 412 communities (94 shown, 318 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 431 edges (avg confidence: 0.9)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `b5b9ef30`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AIScanner.tsx
- react-query.gen.ts
- SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router
- AIScanner.tsx
- HouseholdRepository
- generated/index.ts
- rate_limit.py
- refresh_summary
- identity/application/use_cases.py
- Advisory / Application
- end_session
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
- register
- InstantMock
- UserAccount
- meals_router.py
- typing
- Blocks
- crawl_recipes.py
- useSceneStore.ts
- test_shopping.py
- DESIGN.md
- seed_family.py
- 6. AI / Machine learning
- CookIdeas.tsx
- 5. Từng module backend
- Toolbox
- test_plan.py
- send_message
- assistant_ai.py
- 13. Hạn chế và hướng phát triển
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
- 8. Giao diện người dùng
- create_scan
- notifications.py
- Device
- cook_ai.py
- MealLog.tsx
- exceptions.py
- 10. Triển khai
- Any
- 3. Công nghệ sử dụng
- .__call__
- FakeSmtp
- 14. Phụ lục
- save_body
- 9. Kiểm thử và chất lượng
- Frontend PWA, UX & 3D Rules (`/frontend`)
- KitchenAssistant.tsx
- 4. Cơ sở dữ liệu
- time_chat.py
- enrich_recipes.py
- eval_freshness_app.py
- test_recipe_import.py
- AppShell.tsx
- graphify usage rules
- Profile.tsx
- answer
- make_figures.py
- Onboarding.tsx
- Identity / Application
- check_freshness
- Recognition / Interfaces
- EmailNotVerified
- method_of
- Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp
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
- SqlAdvisoryRepository
- recognition/interfaces/router.py
- SqlUserRepository
- test_food_just_added_or_changed_is_told_at_once
- test_sessions.py
- SessionDep

## God Nodes (most connected - your core abstractions)
1. `createQueryKey()` - 49 edges
2. `useSceneStore` - 46 edges
3. `UserAccount` - 38 edges
4. `SqlAdvisoryRepository` - 35 edges
5. `SqlMealRepository` - 35 edges
6. `UserRepository` - 34 edges
7. `SqlUserRepository` - 32 edges
8. `Stock` - 32 edges
9. `SessionRepository` - 31 edges
10. `IdentityRepository` - 31 edges

## Surprising Connections (you probably didn't know these)
- `6.6 Trợ lý bếp: agent LangGraph + RAG có kiểm soát trích dẫn` --references--> `agent()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/infrastructure/assistant_ai.py
- `Tabs` --references--> `Use`  [INFERRED]
  frontend/DESIGN.md → backend/app/modules/advisory/domain/recipes.py
- `6.6 Trợ lý bếp: agent LangGraph + RAG có kiểm soát trích dẫn` --references--> `suggest_recipes()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/application/use_cases.py
- `4.2 Danh sách bảng theo context` --references--> `stock_key()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/cook.py
- `5.4 Advisory (tư vấn: hạn dùng, nhắc nhở, trợ lý, bữa ăn, nấu ăn)` --references--> `stock_key()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/cook.py

## Import Cycles
- 2-file cycle: `frontend/src/components/ui/KitchenMeals.tsx -> frontend/src/components/ui/MealLog.tsx -> frontend/src/components/ui/KitchenMeals.tsx`
- 3-file cycle: `frontend/src/components/ui/KitchenMeals.tsx -> frontend/src/components/ui/WeekPanes.tsx -> frontend/src/components/ui/MealLog.tsx -> frontend/src/components/ui/KitchenMeals.tsx`

## Communities (412 total, 318 thin omitted)

### Community 0 - "AIScanner.tsx"
Cohesion: 0.10
Nodes (16): AIScanner(), reset(), start(), startSample(), startTyping(), blankRow(), fromItem(), groupItems() (+8 more)

### Community 1 - "react-query.gen.ts"
Cohesion: 0.01
Nodes (353): FoodSuggestions(), advisoryCalculatePredictions(), advisoryGetCalendar(), advisoryListNotifications(), advisoryMarkNotificationRead(), advisoryStorageAdvice(), assistantCreateConversation(), assistantDeleteConversation() (+345 more)

### Community 2 - "SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router"
Cohesion: 0.22
Nodes (8): 1. Project Overview, 1b. Current Focus: Fresh Food Vision First (user decision 2026-11-23), 2. Context & Memory Routing (Read ONLY when relevant), 3. Skills & Sub-Agents Mapping, 4. Core Non-Negotiable Rules, 5. Handoff Protocol ("chuyển giao"), graphify, SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router

### Community 3 - "AIScanner.tsx"
Cohesion: 0.05
Nodes (20): Providers(), registered, requestId, responseId, Note(), onVisibility(), Toaster(), TONE (+12 more)

### Community 4 - "HouseholdRepository"
Cohesion: 0.11
Nodes (3): ShoppingList, delete_account(), AccountData

### Community 5 - "generated/index.ts"
Cohesion: 0.01
Nodes (522): advisoryMarkAllNotificationsRead(), assistantGetConversation(), authAddPassword(), authChangePassword(), authConfirmPassword(), authEndSession(), authLinkGoogle(), authListSessions() (+514 more)

### Community 6 - "rate_limit.py"
Cohesion: 0.17
Nodes (4): TooManyRequests, bucket(), Limit, RateLimitMiddleware

### Community 7 - "refresh_summary"
Cohesion: 0.36
Nodes (3): ChatStore, history_of(), refresh_summary()

### Community 8 - "identity/application/use_cases.py"
Cohesion: 0.13
Nodes (18): _detach(), get_household(), join_household(), kitchen_profile(), leave_household(), _owner(), regenerate_invite_code(), remove_member() (+10 more)

### Community 10 - "Advisory / Application"
Cohesion: 0.29
Nodes (6): Advisory / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 11 - "end_session"
Cohesion: 0.25
Nodes (3): end_session(), dropped(), delete()

### Community 12 - "timing_estimate.py"
Cohesion: 0.13
Nodes (4): plain(), main(), prefix(), telex_keys()

### Community 13 - "cook.py"
Cohesion: 0.10
Nodes (19): check(), Checked, Kitchen, allergic(), empty_slots(), fill(), late(), lay() (+11 more)

### Community 14 - "identity/interfaces/router.py"
Cohesion: 0.13
Nodes (23): update_kitchen_profile(), AccountDeletion, AddPasswordRequest, AuthOptions, ChangePasswordRequest, DeviceRead, ForgotPasswordRequest, GoogleLoginRequest (+15 more)

### Community 15 - "recognition/interfaces/router.py"
Cohesion: 0.13
Nodes (11): _match(), _read(), BoxRead, ConfirmItem, ConfirmRequest, FreshnessCheckRead, OpinionRead, ScanItemRead (+3 more)

### Community 16 - "Smart Food Guardian: số liệu, bảng và biểu đồ cho báo cáo"
Cohesion: 0.05
Nodes (40): 10.1 Chi phí cố định (giả định, thay bằng hóa đơn thật) – `doc/data/costs.csv`, hình `05_break_even.png`, 10.2 Chi phí API theo tính năng, 10. Chi phí vận hành, 1. Địa chỉ truy cập, 2.1 Nguồn, 2.2 Số ảnh của 21 loại (bảng `doc/data/freshness44_per_food.csv`, hình `01_freshness44_per_food.png`), 2.3 Lớp "Other" (bảng `doc/data/other_sources.csv`), 2.4 Cách chia tập (hình `02_split.png`) (+32 more)

### Community 17 - "application/sessions.py"
Cohesion: 0.08
Nodes (17): change_password(), end_device(), end_session(), _expiry(), _hash(), list_devices(), new_code(), _new_secret() (+9 more)

### Community 19 - "FreshnessCheck.tsx"
Cohesion: 0.09
Nodes (17): frontend/src/components/ui, Interface, Overview, Side Effects, Verification, DOT, foodKeyOf(), Frame (+9 more)

### Community 21 - "cook_router.py"
Cohesion: 0.07
Nodes (36): stock_key(), get_cook_writer(), _dish(), SqlCookRepository, CookIdea, CookPick, ask_ai(), ask_cook_ideas() (+28 more)

### Community 26 - "fixtures/index.ts"
Cohesion: 0.03
Nodes (36): Onboarding(), empty, noBody, open(), body, devices, full, googleOnly (+28 more)

### Community 29 - "Recognition / Application"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Application, Side Effects, Verification

### Community 30 - "advisory/interfaces/schemas.py"
Cohesion: 0.18
Nodes (16): CalendarDay, CalendarOutcomeRead, CalendarRead, IngredientRead, MealPlanRead, MealPlanRequest, NotificationRead, PlannedDayRead (+8 more)

### Community 32 - "Recognition / Infrastructure / AI"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Infrastructure / AI, Side Effects, Verification

### Community 33 - "register"
Cohesion: 0.29
Nodes (4): available(), _mail_signup(), options(), register()

### Community 36 - "UserAccount"
Cohesion: 0.09
Nodes (19): account_of(), main_email(), new_reset_code(), password_of(), set_password(), confirm_password(), google_login(), link_google() (+11 more)

### Community 37 - "meals_router.py"
Cohesion: 0.05
Nodes (23): SqlMealRepository, MealLog, NutritionFood, add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead (+15 more)

### Community 38 - "typing"
Cohesion: 0.06
Nodes (20): upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade(), tidy_steps() (+12 more)

### Community 42 - "crawl_recipes.py"
Cohesion: 0.12
Nodes (16): bhx_row(), crawl_bhx(), crawl_mealdb(), dish_name(), mealdb_row(), minutes(), save(), steps_of() (+8 more)

### Community 43 - "useSceneStore.ts"
Cohesion: 0.08
Nodes (22): Angle, ANGLES, Compartment, COMPARTMENT_IDS, COMPARTMENTS, CookView, FRIDGE_FILTERS, FridgeFilter (+14 more)

### Community 44 - "test_shopping.py"
Cohesion: 0.08
Nodes (13): _allergic(), clean(), context_text(), Idea, client(), _db_up(), test_health(), test_register_stock_consume_discard_summary() (+5 more)

### Community 45 - "DESIGN.md"
Cohesion: 0.06
Nodes (34): 24 px+, >= 3:1) and deep at the bottom (white small text >= 4.5:1), with a frosted rim: inset 0 0 28px 4px white/25, 3D scene now: the closed kitchen of 2026-12-11 (§ v6 HUD, "3D room v8"). What follows is its history;, 3D scene (v5, 2026-12-05): the user's walk-through kitchen, d:\3d\scenes\kitchen_walkthrough_sfg.blend (a copy of, baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window), chosen segment is #4a4641 so it does not vanish into the track). Light muted #3d3d42, dark muted #c9c3b9, Clearer glass (user decisions 2026-12-09): less fill, the same blur. `card`, `panel` and `glass` are white 30 % in light mode, Dark mode (user decisions 2026-12-09): follows the device, Settings › Appearance (Device / Light / Dark) and a quick, exported to public/models/kitchen_scene_v4.glb with a Cycles light map baked from its three area lights (+26 more)

### Community 46 - "seed_family.py"
Cohesion: 0.07
Nodes (20): ingredient_json(), main(), report(), seed(), accounts(), at(), cart(), main() (+12 more)

### Community 47 - "6. AI / Machine learning"
Cohesion: 0.22
Nodes (9): 6.1 Toàn cảnh: AI nào làm gì trong app hiện tại, 6.2 Model độ tươi rau quả: Freshness44, ResNet18 hai đầu ra (đang dùng), 6.3 Model độ tươi thịt: ViT-B/16 hai đầu ra (vòng 2, đang dùng ở máy dev), 6.4 Các vòng classifier trước (giữ cho báo cáo), 6.5 YOLO (Tier 1 cũ, đã bỏ khỏi app ngày 15/12/2026; giữ số liệu cho báo cáo), 6.7 Gemini, 6.8 Tổng hợp dataset, 6.9 Đánh giá tab Đi chợ (Gemini) (+1 more)

### Community 49 - "CookIdeas.tsx"
Cohesion: 0.10
Nodes (36): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), LibraryCard(), Nutrition(), PEOPLE (+28 more)

### Community 52 - "5. Từng module backend"
Cohesion: 0.29
Nodes (7): 5.0 Hệ thống, 5.1 Identity (tài khoản, phiên, bếp chung, hồ sơ), 5.2 Recognition (nhận diện), 5.3 Inventory (kho, giỏ đi chợ), 5.5 Notification, 5.6 Giới hạn tốc độ và hạn mức, 5. Từng module backend

### Community 53 - "Toolbox"
Cohesion: 0.15
Nodes (6): _clean(), NutritionSearch, Retriever, Toolbox, Cited, describe()

### Community 54 - "test_plan.py"
Cohesion: 0.09
Nodes (21): CookIngredient, Dish, from_recipe(), GeminiCookWriter, _eaten(), dish(), test_ideas_and_saved(), dishes() (+13 more)

### Community 55 - "send_message"
Cohesion: 0.09
Nodes (10): profile_text(), title_of(), create_conversation(), delete_conversation(), get_conversation(), list_conversations(), _message(), _owned() (+2 more)

### Community 56 - "assistant_ai.py"
Cohesion: 0.08
Nodes (8): get_assistant(), LangChainAssistant, _messages(), State, _text(), _tool(), run(), FakeAssistant

### Community 57 - "13. Hạn chế và hướng phát triển"
Cohesion: 0.50
Nodes (4): 13.1 Hạn chế kỹ thuật, 13.2 Việc còn lại theo `PLAN.md` (Handoff 20/12/2026), 13.3 Hướng phát triển, 13. Hạn chế và hướng phát triển

### Community 59 - "UUID"
Cohesion: 0.09
Nodes (9): Member, new_invite_code(), PendingSignup, ResetCode, _identity(), profile_of(), SqlHouseholdRepository, _to_entity() (+1 more)

### Community 60 - "2. Kiến trúc hệ thống"
Cohesion: 0.25
Nodes (8): 2.1 Bố cục monorepo, 2.2 Kiến trúc tổng thể, 2.3 DDD: 5 bounded context, 2.4 Luồng một request, 2.5 Pipeline AI 1: Quét đi chợ bằng Gemini (tab Quét › Đi chợ), 2.6 Pipeline AI 2: Tab Độ tươi bằng ONNX, 2.7 Pipeline AI 3: Trợ lý bếp (agent LangGraph + RAG), 2. Kiến trúc hệ thống

### Community 61 - "test_vision.py"
Cohesion: 0.05
Nodes (18): test_shopping_flow_report_and_barcode(), client(), FakeClassifier, _FakeSession, _gemini_with(), jpeg_with_gps(), _Overloaded, _RateLimited (+10 more)

### Community 62 - "confirm_scan"
Cohesion: 0.22
Nodes (6): _after_store(), confirm_scan(), _keep_crops(), store_by_hand(), _stored(), ConfirmResponse

### Community 63 - "Identity / Infrastructure"
Cohesion: 0.29
Nodes (6): Identity / Infrastructure, Interface, Invariants, Overview, Side Effects, Verification

### Community 66 - "Identity / Interfaces"
Cohesion: 0.29
Nodes (6): Identity / Interfaces, Interface, Invariants, Overview, Side Effects, Verification

### Community 67 - "test_assistant_agent.py"
Cohesion: 0.08
Nodes (25): Ingredient, Asker, Leaker, NoStock, Recorder, Talker, test_a_reply_that_starts_with_reasoning_is_asked_again_once(), events() (+17 more)

### Community 68 - "asyncio"
Cohesion: 0.20
Nodes (4): _avatar(), delete_avatar(), _drop_photos(), upload_avatar()

### Community 70 - "WeekPanes.tsx"
Cohesion: 0.05
Nodes (61): Day(), DOT, ExpiryCalendar(), Gone(), Key(), NOTHING, TodayMeals(), KitchenMeal() (+53 more)

### Community 71 - "11. Hiệu năng và số liệu đo"
Cohesion: 0.29
Nodes (7): 11.1 Model, 11.2 Gemini, 11.3 Trợ lý bếp (đo 20/12/2026 trên máy dev), 11.4 Ứng dụng, 11.5 Nhập 10 món: gõ tay và chụp ảnh, 11.6 Chi phí vận hành, 11. Hiệu năng và số liệu đo

### Community 72 - "1. Tổng quan"
Cohesion: 0.29
Nodes (7): 1.1 Bài toán, 1.2 Mục tiêu, 1.3 Người dùng, 1.4 Phạm vi, 1.5 Tính năng chính và mã use case, 1.6 Quy mô mã nguồn (đếm ngày 20/12/2026), 1. Tổng quan

### Community 73 - "test_sign_in_methods.py"
Cohesion: 0.14
Nodes (16): GoogleIdentity, code_for(), confirm(), sign_up(), address(), claims(), emails(), exists() (+8 more)

### Community 75 - "8. Giao diện người dùng"
Cohesion: 0.29
Nodes (7): 8.1 Bố cục chung, 8.2 Các tab và màn hình, 8.3 Căn bếp 3D, 8.4 Hệ thống thiết kế (`frontend/DESIGN.md`), 8.5 Đa ngôn ngữ, PWA, thông báo, 8.6 Lấy dữ liệu và kiểu, 8. Giao diện người dùng

### Community 76 - "create_scan"
Cohesion: 0.17
Nodes (6): find_food_names(), get_scan(), list_freshness_foods(), list_scans(), FoodSuggestionRead, FreshnessFoodsRead

### Community 78 - "notifications.py"
Cohesion: 0.15
Nodes (12): digest(), Due, due(), just_reached(), with_meal(), system_prompt(), 2. Engineering, Privacy & Cloud-Ready Rules, Backend DDD & AI Serving Rules (`/backend`) (+4 more)

### Community 79 - "Device"
Cohesion: 0.43
Nodes (3): Device, _first(), test_a_device_is_named_from_its_user_agent()

### Community 80 - "cook_ai.py"
Cohesion: 0.26
Nodes (6): DishGuess, DishList, IngredientGuess, kitchen_text(), Pick, PickList

### Community 81 - "MealLog.tsx"
Cohesion: 0.13
Nodes (23): amount(), MACROS, Macros(), MealLog(), MealRow(), newId(), Nutrients, Part (+15 more)

### Community 82 - "exceptions.py"
Cohesion: 0.13
Nodes (12): Conflict, domain_error_handler(), DomainError, Forbidden, InvalidInput, _message(), NotFound, payload_too_large_handler() (+4 more)

### Community 83 - "10. Triển khai"
Cohesion: 0.33
Nodes (6): 10.1 Hạ tầng, 10.2 Container (`docker-compose.prod.yml`), 10.3 CI/CD (`.github/workflows/ci.yml`), 10.4 Biến môi trường (chỉ tên), 10.5 Dữ liệu cần nạp khi dựng mới, 10. Triển khai

### Community 85 - "3. Công nghệ sử dụng"
Cohesion: 0.33
Nodes (6): 3.1 Backend, 3.2 Frontend, 3.3 AI / ML, 3.4 Cơ sở dữ liệu, 3.5 Triển khai, 3. Công nghệ sử dụng

### Community 86 - ".__call__"
Cohesion: 0.12
Nodes (7): BodyLimitMiddleware, counted(), max_body(), _refuse(), PayloadTooLarge, AnyId, test_every_photo_route_takes_a_full_size_photo()

### Community 88 - "14. Phụ lục"
Cohesion: 0.40
Nodes (5): 14. Phụ lục, Phụ lục A. Toàn bộ API (104 operation), Phụ lục B. Danh sách bảng cơ sở dữ liệu, Phụ lục C. Cây thư mục (độ sâu 3, file trong git), Phụ lục D. Thuật ngữ

### Community 89 - "save_body"
Cohesion: 0.21
Nodes (6): _body(), preview_kcal(), read_body(), save_body(), BodyProfileIn, BodyProfileRead

### Community 90 - "9. Kiểm thử và chất lượng"
Cohesion: 0.40
Nodes (5): 9.1 Quy tắc, 9.2 Kết quả đo ngày 20/12/2026 (lần soạn tài liệu này tự chạy), 9.3 Các file test, 9.4 Kiểm thử khác, 9. Kiểm thử và chất lượng

### Community 91 - "Frontend PWA, UX & 3D Rules (`/frontend`)"
Cohesion: 0.40
Nodes (4): 1. Tech Stack & Design System, 2. Scanning & Human-in-the-Loop UX (UC1, UC11), 3. Three.js (R3F) & GSAP Performance Rules, Frontend PWA, UX & 3D Rules (`/frontend`)

### Community 92 - "KitchenAssistant.tsx"
Cohesion: 0.17
Nodes (19): Block, blocksOf(), KitchenAssistant(), select(), send(), Pending, readActive(), Reply() (+11 more)

### Community 93 - "4. Cơ sở dữ liệu"
Cohesion: 0.50
Nodes (4): 4.1 Tổng quan, 4.3 Migration (Alembic, 26 bản), 4.4 Dữ liệu nạp sẵn (đếm trên DB dev ngày 20/12/2026), 4. Cơ sở dữ liệu

### Community 97 - "enrich_recipes.py"
Cohesion: 0.23
Nodes (12): ask(), bhx_prompt(), Dish, Dishes, enrich(), generate(), Ingredient, load() (+4 more)

### Community 101 - "eval_freshness_app.py"
Cohesion: 0.08
Nodes (12): test_domain_errors_speak_the_language_asked_for(), test_oversized_bodies_are_refused_with_413(), test_photos_are_resized_to_1920(), test_rate_limit_answers_429_per_ip(), test_rate_limit_buckets(), test_unit_whitelist_matches_the_database_check(), test_units_quantities_and_paging(), test_validation_errors_are_readable_and_never_echo_the_input() (+4 more)

### Community 102 - "test_recipe_import.py"
Cohesion: 0.21
Nodes (7): catalogue_of(), load(), main(), merged(), nutrition(), serving_facts(), test_ingredients_tie_to_the_catalogue_by_vietnamese_name()

### Community 103 - "AppShell.tsx"
Cohesion: 0.05
Nodes (52): ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton(), MealsPanel() (+44 more)

### Community 110 - "Profile.tsx"
Cohesion: 0.05
Nodes (66): CSP, nextConfig, SECURITY_HEADERS, DeleteAccount(), Action(), run(), CodeStep(), mainEmail() (+58 more)

### Community 112 - "answer"
Cohesion: 0.17
Nodes (6): answer(), AssistantModel, Done, with_context(), without_shopping_question(), Tabs

### Community 117 - "Onboarding.tsx"
Cohesion: 0.11
Nodes (25): ACTIVITY, ALLERGIES, ART, BodyStep(), Choices(), Cluster(), DIETS, Figure() (+17 more)

### Community 118 - "Identity / Application"
Cohesion: 0.29
Nodes (6): Identity / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 121 - "check_freshness"
Cohesion: 0.14
Nodes (5): check_freshness(), create_scan(), _photo(), _run(), StateProbabilityRead

### Community 124 - "Recognition / Interfaces"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Interfaces, Side Effects, Verification

### Community 135 - "Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp"
Cohesion: 0.25
Nodes (7): 12.1 Các quyết định lớn đã đảo chiều (đáng thảo luận trong báo cáo), 12. Lịch sử phát triển và các quyết định, 7.1 Luật an toàn thực phẩm (quy tắc 4.1 của dự án), 7.2 Human-in-the-loop, 7.3 Quyền riêng tư và bảo mật, 7. An toàn thực phẩm và quyền riêng tư, Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp

### Community 153 - "Advisory / Domain"
Cohesion: 0.29
Nodes (6): Advisory / Domain, Interface, Invariants, Overview, Side Effects, Verification

### Community 157 - "test_profile.py"
Cohesion: 0.07
Nodes (26): AuthIdentity, BodyRow, Household, PasswordReset, PendingSignupRow, User, delete_accounts(), unverify() (+18 more)

### Community 160 - "post"
Cohesion: 0.12
Nodes (15): delete_me(), google_login(), _language(), login(), logout(), refresh(), remove_method(), reset_password() (+7 more)

### Community 173 - "advisory/application/use_cases.py"
Cohesion: 0.05
Nodes (36): AdvisoryRepository, browse_recipes(), calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read() (+28 more)

### Community 186 - "SFG Setup & Run Guide"
Cohesion: 0.06
Nodes (20): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, freshness_routing.json (7 routed classes), Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), USDA FoodData Central, USDA FoodKeeper (+12 more)

### Community 200 - "recipes.py"
Cohesion: 0.12
Nodes (22): choose(), clean(), harmful(), usable(), _best_first(), browse(), _fits(), _match() (+14 more)

### Community 201 - "test_assistant_rules.py"
Cohesion: 0.11
Nodes (19): check_reply(), is_thinking(), _keeps(), _kinds(), plain_history(), Reply, _split_citations(), visible_so_far() (+11 more)

### Community 215 - "use_cases.py"
Cohesion: 0.10
Nodes (9): analyse(), confirm_scan(), get_scan(), list_scans(), _new_entry(), run_scan(), start_scan(), store_by_hand() (+1 more)

### Community 240 - "Smart Food Guardian Blueprint"
Cohesion: 0.25
Nodes (7): Global Invariants, Global Side Effects, Local Interface & Invariants, Smart Food Guardian Blueprint, Subdirectories & System Boundaries, System Overview, System Verification

### Community 262 - "plan_router.py"
Cohesion: 0.07
Nodes (36): PlannedMeal, meal_of(), SqlPlanRepository, with_usda(), AiDishRequest, Allergic, _allergies(), AllergyRead (+28 more)

### Community 274 - "recognition/interfaces/router.py"
Cohesion: 0.06
Nodes (3): client(), events(), test_shelf_life_calendar_reminders_recipes_assistant()

### Community 400 - "SqlUserRepository"
Cohesion: 0.08
Nodes (13): current_id(), get_me(), SqlIdentityRepository, SqlUserRepository, add_password(), change_password(), confirm_code(), confirm_password() (+5 more)

### Community 507 - "test_food_just_added_or_changed_is_told_at_once"
Cohesion: 0.18
Nodes (3): pushed(), test_food_just_added_or_changed_is_told_at_once(), test_push_subscriptions_and_reminders()

### Community 512 - "test_sessions.py"
Cohesion: 0.07
Nodes (24): configured(), _html(), message(), send(), AuthSession, age(), browser(), email() (+16 more)

### Community 601 - "SessionDep"
Cohesion: 0.16
Nodes (14): _household(), join_household(), leave_household(), list_sessions(), read_household(), read_kitchen_profile(), read_stats(), regenerate_invite_code() (+6 more)

## Knowledge Gaps
- **14 isolated node(s):** `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)`, `freshness_assessments table`, `freshness_routing.json (7 routed classes)` (+9 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1427 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **318 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window)` connect `DESIGN.md` to `answer`, `useSceneStore.ts`?**
  _High betweenness centrality (0.391) - this node is a cross-community bridge._
- **What connects `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)` to the rest of the system?**
  _14 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AIScanner.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.10317460317460317 - nodes in this community are weakly interconnected._
- **Why does `Tabs` connect `answer` to `recipes.py`, `DESIGN.md`?**
  _High betweenness centrality (0.380) - this node is a cross-community bridge._
- **Should `react-query.gen.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.007845945730882469 - nodes in this community are weakly interconnected._
- **Why does `panelOf()` connect `useSceneStore.ts` to `DESIGN.md`, `AppShell.tsx`?**
  _High betweenness centrality (0.376) - this node is a cross-community bridge._
- **Should `AIScanner.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.045183290707587385 - nodes in this community are weakly interconnected._