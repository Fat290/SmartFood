# Graph Report - apps  (2026-12-22)

## Corpus Check
- 504 files · ~551,388 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 60 file(s) not represented in the graph (top: .glb 26, .csv 12, (none) 10)

## Summary
- 4015 nodes · 10048 edges · 416 communities (99 shown, 317 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 431 edges (avg confidence: 0.9)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `88e53765`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AIScanner.tsx
- react-query.gen.ts
- SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router
- AIScanner.tsx
- HouseholdRepository
- generated/index.ts
- test_limits.py
- fixtures/index.ts
- identity/application/use_cases.py
- Advisory / Application
- sdk.gen.ts
- timing_estimate.py
- cook.py
- identity/interfaces/router.py
- recognition/interfaces/schemas.py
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
- sqlalchemy
- Toolbox
- test_plan.py
- send_message
- assistant_ai.py
- 13. Hạn chế và hướng phát triển
- NotificationsSheet.tsx
- UUID
- 2. Kiến trúc hệ thống
- test_vision.py
- confirm_scan
- Identity / Infrastructure
- Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md)
- Identity / Interfaces
- test_assistant_agent.py
- asyncio
- jpeg_with_gps
- WeekPanes.tsx
- 11. Hiệu năng và số liệu đo
- 1. Tổng quan
- test_sign_in_methods.py
- Exception
- 8. Giao diện người dùng
- create_scan
- notifications.py
- domain/sessions.py
- cook_ai.py
- MealLog.tsx
- exceptions.py
- 10. Triển khai
- Chats
- 3. Công nghệ sử dụng
- .__call__
- FakeSmtp
- 14. Phụ lục
- save_body
- 9. Kiểm thử và chất lượng
- Frontend PWA, UX & 3D Rules (`/frontend`)
- KitchenAssistant.tsx
- 4. Cơ sở dữ liệu
- confirm_scan
- time_chat.py
- enrich_recipes.py
- eval_freshness_app.py
- test_recipe_import.py
- AppShell.tsx
- MonkeyPatch
- graphify usage rules
- Profile.tsx
- send_message
- make_figures.py
- Onboarding.tsx
- Identity / Application
- check_freshness
- Limit
- Recognition / Interfaces
- EmailNotVerified
- method_of
- _run
- 7. An toàn thực phẩm và quyền riêng tư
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
7. `Stock` - 32 edges
8. `SqlUserRepository` - 32 edges
9. `SessionRepository` - 31 edges
10. `IdentityRepository` - 31 edges

## Surprising Connections (you probably didn't know these)
- `Tabs` --references--> `Use`  [INFERRED]
  frontend/DESIGN.md → backend/app/modules/advisory/domain/recipes.py
- `Tabs` --references--> `Done`  [INFERRED]
  frontend/DESIGN.md → backend/app/modules/advisory/application/assistant.py
- `6.6 Trợ lý bếp: agent LangGraph + RAG có kiểm soát trích dẫn` --references--> `suggest_recipes()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/application/use_cases.py
- `6.6 Trợ lý bếp: agent LangGraph + RAG có kiểm soát trích dẫn` --references--> `agent()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/infrastructure/assistant_ai.py
- `4.2 Danh sách bảng theo context` --references--> `stock_key()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/cook.py

## Import Cycles
- 2-file cycle: `frontend/src/components/ui/KitchenMeals.tsx -> frontend/src/components/ui/MealLog.tsx -> frontend/src/components/ui/KitchenMeals.tsx`
- 3-file cycle: `frontend/src/components/ui/KitchenMeals.tsx -> frontend/src/components/ui/WeekPanes.tsx -> frontend/src/components/ui/MealLog.tsx -> frontend/src/components/ui/KitchenMeals.tsx`

## Communities (416 total, 317 thin omitted)

### Community 0 - "AIScanner.tsx"
Cohesion: 0.09
Nodes (23): AIScanner(), reset(), start(), startSample(), startTyping(), blankRow(), FoodSuggestions(), fromItem() (+15 more)

### Community 1 - "react-query.gen.ts"
Cohesion: 0.01
Nodes (299): advisoryCalculatePredictions(), advisoryGetCalendar(), advisoryStorageAdvice(), assistantCreateConversation(), assistantDeleteConversation(), authAddPassword(), authForgotPassword(), authGoogleLogin() (+291 more)

### Community 2 - "SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router"
Cohesion: 0.22
Nodes (8): 1. Project Overview, 1b. Current Focus: Fresh Food Vision First (user decision 2026-11-23), 2. Context & Memory Routing (Read ONLY when relevant), 3. Skills & Sub-Agents Mapping, 4. Core Non-Negotiable Rules, 5. Handoff Protocol ("chuyển giao"), graphify, SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router

### Community 3 - "AIScanner.tsx"
Cohesion: 0.07
Nodes (17): Providers(), registered, requestId, responseId, Note(), onVisibility(), Toaster(), TONE (+9 more)

### Community 5 - "generated/index.ts"
Cohesion: 0.01
Nodes (312): advisoryMarkAllNotificationsRead(), assistantGetConversation(), authChangePassword(), cookRemoveMeal(), householdsHouseholdEvents(), mealsCreateMeal(), mealsMealDay(), usersUpdateKitchenProfile() (+304 more)

### Community 6 - "test_limits.py"
Cohesion: 0.08
Nodes (13): max_body(), translate(), bucket(), RateLimitMiddleware, AnyId, test_domain_errors_speak_the_language_asked_for(), test_every_photo_route_takes_a_full_size_photo(), test_oversized_bodies_are_refused_with_413() (+5 more)

### Community 7 - "fixtures/index.ts"
Cohesion: 0.05
Nodes (14): PlanRead, cookDish, cookIdeas, cookLibrary, cookPlan, eaten, FIXTURE_DAY, freshnessCheck (+6 more)

### Community 8 - "identity/application/use_cases.py"
Cohesion: 0.11
Nodes (21): _detach(), get_household(), get_me(), google_login(), join_household(), kitchen_profile(), leave_household(), _new_account() (+13 more)

### Community 10 - "Advisory / Application"
Cohesion: 0.29
Nodes (6): Advisory / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 11 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (208): advisoryMarkNotificationRead(), authConfirmCode(), authConfirmPassword(), authEndSession(), authListSessions(), authOptions(), authRemoveMethod(), cookArrange() (+200 more)

### Community 12 - "timing_estimate.py"
Cohesion: 0.12
Nodes (5): plain(), _vi_target(), main(), prefix(), telex_keys()

### Community 13 - "cook.py"
Cohesion: 0.08
Nodes (22): check(), Checked, choose(), harmful(), Kitchen, allergic(), empty_slots(), fill() (+14 more)

### Community 14 - "identity/interfaces/router.py"
Cohesion: 0.12
Nodes (24): read_stats(), update_kitchen_profile(), AccountDeletion, AddPasswordRequest, AuthOptions, ChangePasswordRequest, DeviceRead, ForgotPasswordRequest (+16 more)

### Community 15 - "recognition/interfaces/schemas.py"
Cohesion: 0.28
Nodes (11): BoxRead, ConfirmItem, ConfirmRequest, ConfirmResponse, FoodSuggestionRead, FreshnessCheckRead, FreshnessFoodsRead, OpinionRead (+3 more)

### Community 16 - "Smart Food Guardian: số liệu, bảng và biểu đồ cho báo cáo"
Cohesion: 0.05
Nodes (40): 10.1 Chi phí cố định (giả định, thay bằng hóa đơn thật) – `doc/data/costs.csv`, hình `05_break_even.png`, 10.2 Chi phí API theo tính năng, 10. Chi phí vận hành, 1. Địa chỉ truy cập, 2.1 Nguồn, 2.2 Số ảnh của 21 loại (bảng `doc/data/freshness44_per_food.csv`, hình `01_freshness44_per_food.png`), 2.3 Lớp "Other" (bảng `doc/data/other_sources.csv`), 2.4 Cách chia tập (hình `02_split.png`) (+32 more)

### Community 17 - "application/sessions.py"
Cohesion: 0.09
Nodes (15): end_device(), end_session(), _expiry(), _hash(), list_devices(), new_code(), new_reset_code(), _new_secret() (+7 more)

### Community 19 - "FreshnessCheck.tsx"
Cohesion: 0.08
Nodes (19): frontend/src/components/ui, Interface, Overview, Side Effects, Verification, DOT, foodKeyOf(), Frame (+11 more)

### Community 21 - "cook_router.py"
Cohesion: 0.07
Nodes (35): stock_key(), get_cook_writer(), _dish(), SqlCookRepository, CookIdea, CookPick, ask_ai(), ask_cook_ideas() (+27 more)

### Community 26 - "fixtures/index.ts"
Cohesion: 0.03
Nodes (24): empty, noBody, body, devices, full, googleOnly, open(), photo() (+16 more)

### Community 29 - "Recognition / Application"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Application, Side Effects, Verification

### Community 30 - "advisory/interfaces/schemas.py"
Cohesion: 0.18
Nodes (16): CalendarDay, CalendarOutcomeRead, CalendarRead, IngredientRead, MealPlanRead, MealPlanRequest, NotificationRead, PlannedDayRead (+8 more)

### Community 32 - "Recognition / Infrastructure / AI"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Infrastructure / AI, Side Effects, Verification

### Community 33 - "mail.py"
Cohesion: 0.15
Nodes (6): available(), configured(), _html(), message(), send(), test_a_mail_without_a_code_shows_no_code_box_and_escapes_its_words()

### Community 36 - "UserAccount"
Cohesion: 0.09
Nodes (18): account_of(), change_password(), main_email(), password_of(), set_password(), use_code(), confirm_password(), link_google() (+10 more)

### Community 37 - "meals_router.py"
Cohesion: 0.05
Nodes (23): SqlMealRepository, MealLog, NutritionFood, add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead (+15 more)

### Community 38 - "typing"
Cohesion: 0.09
Nodes (19): tidy_steps(), StorageWindow, ingredient_json(), ingredients_of(), ChatConversation, ChatMessage, ChatSummary, FoodKnowledgeChunk (+11 more)

### Community 40 - "createInfiniteParams"
Cohesion: 0.07
Nodes (29): advisoryListNotifications(), assistantListConversations(), cookGetPlan(), cookListLibrary(), inventoryListEntries(), mealsMealSummary(), shoppingListItems(), visionListScans() (+21 more)

### Community 42 - "crawl_recipes.py"
Cohesion: 0.12
Nodes (12): bhx_row(), Blocks, crawl_bhx(), crawl_mealdb(), dish_name(), mealdb_row(), minutes(), save() (+4 more)

### Community 43 - "useSceneStore.ts"
Cohesion: 0.08
Nodes (23): PlannedMealRead, Angle, ANGLES, Compartment, COMPARTMENT_IDS, COMPARTMENTS, CookView, FRIDGE_FILTERS (+15 more)

### Community 44 - "test_shopping.py"
Cohesion: 0.07
Nodes (16): _allergic(), clean(), context_text(), Idea, client(), _db_up(), test_health(), test_register_stock_consume_discard_summary() (+8 more)

### Community 45 - "DESIGN.md"
Cohesion: 0.06
Nodes (34): 24 px+, >= 3:1) and deep at the bottom (white small text >= 4.5:1), with a frosted rim: inset 0 0 28px 4px white/25, 3D scene now: the closed kitchen of 2026-12-11 (§ v6 HUD, "3D room v8"). What follows is its history;, 3D scene (v5, 2026-12-05): the user's walk-through kitchen, d:\3d\scenes\kitchen_walkthrough_sfg.blend (a copy of, baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window), chosen segment is #4a4641 so it does not vanish into the track). Light muted #3d3d42, dark muted #c9c3b9, Clearer glass (user decisions 2026-12-09): less fill, the same blur. `card`, `panel` and `glass` are white 30 % in light mode, Dark mode (user decisions 2026-12-09): follows the device, Settings › Appearance (Device / Light / Dark) and a quick, exported to public/models/kitchen_scene_v4.glb with a Cycles light map baked from its three area lights (+26 more)

### Community 46 - "seed_family.py"
Cohesion: 0.07
Nodes (20): User, main(), report(), seed(), accounts(), at(), cart(), main() (+12 more)

### Community 47 - "6. AI / Machine learning"
Cohesion: 0.22
Nodes (9): 6.1 Toàn cảnh: AI nào làm gì trong app hiện tại, 6.2 Model độ tươi rau quả: Freshness44, ResNet18 hai đầu ra (đang dùng), 6.3 Model độ tươi thịt: ViT-B/16 hai đầu ra (vòng 2, đang dùng ở máy dev), 6.4 Các vòng classifier trước (giữ cho báo cáo), 6.5 YOLO (Tier 1 cũ, đã bỏ khỏi app ngày 15/12/2026; giữ số liệu cho báo cáo), 6.7 Gemini, 6.8 Tổng hợp dataset, 6.9 Đánh giá tab Đi chợ (Gemini) (+1 more)

### Community 49 - "CookIdeas.tsx"
Cohesion: 0.11
Nodes (33): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), LibraryCard(), Nutrition(), PEOPLE (+25 more)

### Community 52 - "sqlalchemy"
Cohesion: 0.11
Nodes (7): upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade()

### Community 53 - "Toolbox"
Cohesion: 0.16
Nodes (5): _clean(), Retriever, Toolbox, Cited, describe()

### Community 54 - "test_plan.py"
Cohesion: 0.09
Nodes (20): CookIngredient, Dish, from_recipe(), GeminiCookWriter, _eaten(), dish(), test_ideas_and_saved(), dishes() (+12 more)

### Community 55 - "send_message"
Cohesion: 0.10
Nodes (9): profile_text(), title_of(), create_conversation(), delete_conversation(), get_conversation(), list_conversations(), _owned(), _quota() (+1 more)

### Community 56 - "assistant_ai.py"
Cohesion: 0.10
Nodes (7): get_assistant(), LangChainAssistant, _messages(), State, _text(), _tool(), run()

### Community 57 - "13. Hạn chế và hướng phát triển"
Cohesion: 0.50
Nodes (4): 13.1 Hạn chế kỹ thuật, 13.2 Việc còn lại theo `PLAN.md` (Handoff 20/12/2026), 13.3 Hướng phát triển, 13. Hạn chế và hướng phát triển

### Community 58 - "NotificationsSheet.tsx"
Cohesion: 0.15
Nodes (13): Card, cardsOf(), DOT, Group, groupOf(), GROUPS, nameOf(), NoteCard() (+5 more)

### Community 59 - "UUID"
Cohesion: 0.09
Nodes (4): new_invite_code(), profile_of(), SqlHouseholdRepository, SqlIdentityRepository

### Community 60 - "2. Kiến trúc hệ thống"
Cohesion: 0.25
Nodes (8): 2.1 Bố cục monorepo, 2.2 Kiến trúc tổng thể, 2.3 DDD: 5 bounded context, 2.4 Luồng một request, 2.5 Pipeline AI 1: Quét đi chợ bằng Gemini (tab Quét › Đi chợ), 2.6 Pipeline AI 2: Tab Độ tươi bằng ONNX, 2.7 Pipeline AI 3: Trợ lý bếp (agent LangGraph + RAG), 2. Kiến trúc hệ thống

### Community 61 - "test_vision.py"
Cohesion: 0.09
Nodes (3): _match(), test_scanned_names_find_their_catalogue_food(), test_the_freshness_model_on_a_real_photo()

### Community 62 - "confirm_scan"
Cohesion: 0.20
Nodes (6): Interface, _after_store(), confirm_scan(), _keep_crops(), store_by_hand(), _stored()

### Community 63 - "Identity / Infrastructure"
Cohesion: 0.29
Nodes (6): Identity / Infrastructure, Interface, Invariants, Overview, Side Effects, Verification

### Community 66 - "Identity / Interfaces"
Cohesion: 0.29
Nodes (6): Identity / Interfaces, Interface, Invariants, Overview, Side Effects, Verification

### Community 67 - "test_assistant_agent.py"
Cohesion: 0.07
Nodes (21): Asker, Leaker, NoStock, Recorder, Talker, test_a_reply_that_starts_with_reasoning_is_asked_again_once(), events(), go() (+13 more)

### Community 68 - "asyncio"
Cohesion: 0.13
Nodes (6): _avatar(), delete_avatar(), _drop_photos(), upload_avatar(), dropped(), delete()

### Community 69 - "jpeg_with_gps"
Cohesion: 0.15
Nodes (8): FakeClassifier, jpeg_with_gps(), test_clean_image_drops_exif_and_applies_rotation(), test_items_typed_by_hand(), test_merged_detections_become_one_entry(), test_scan_review_confirm(), test_the_analysis_does_not_wait_for_the_upload(), test_the_freshness_tab()

### Community 70 - "WeekPanes.tsx"
Cohesion: 0.05
Nodes (66): Day(), DOT, ExpiryCalendar(), Gone(), Key(), NOTHING, ACT_KIND, ActionCard() (+58 more)

### Community 71 - "11. Hiệu năng và số liệu đo"
Cohesion: 0.29
Nodes (7): 11.1 Model, 11.2 Gemini, 11.3 Trợ lý bếp (đo 20/12/2026 trên máy dev), 11.4 Ứng dụng, 11.5 Nhập 10 món: gõ tay và chụp ảnh, 11.6 Chi phí vận hành, 11. Hiệu năng và số liệu đo

### Community 72 - "1. Tổng quan"
Cohesion: 0.29
Nodes (7): 1.1 Bài toán, 1.2 Mục tiêu, 1.3 Người dùng, 1.4 Phạm vi, 1.5 Tính năng chính và mã use case, 1.6 Quy mô mã nguồn (đếm ngày 20/12/2026), 1. Tổng quan

### Community 73 - "test_sign_in_methods.py"
Cohesion: 0.15
Nodes (16): GoogleIdentity, code_for(), confirm(), sign_up(), address(), claims(), emails(), exists() (+8 more)

### Community 74 - "Exception"
Cohesion: 0.17
Nodes (8): domain_error_handler(), _message(), payload_too_large_handler(), validation_error_handler(), _gemini_with(), _Overloaded, _RateLimited, test_gemini_retries_only_when_overloaded()

### Community 75 - "8. Giao diện người dùng"
Cohesion: 0.29
Nodes (7): 8.1 Bố cục chung, 8.2 Các tab và màn hình, 8.3 Căn bếp 3D, 8.4 Hệ thống thiết kế (`frontend/DESIGN.md`), 8.5 Đa ngôn ngữ, PWA, thông báo, 8.6 Lấy dữ liệu và kiểu, 8. Giao diện người dùng

### Community 76 - "create_scan"
Cohesion: 0.14
Nodes (8): get_scan(), create_scan(), find_food_names(), get_scan(), list_freshness_foods(), list_scans(), _read(), ScanRead

### Community 78 - "notifications.py"
Cohesion: 0.15
Nodes (12): digest(), Due, due(), just_reached(), with_meal(), system_prompt(), 2. Engineering, Privacy & Cloud-Ready Rules, Backend DDD & AI Serving Rules (`/backend`) (+4 more)

### Community 79 - "domain/sessions.py"
Cohesion: 0.14
Nodes (6): Device, _first(), PendingSignup, ResetCode, Session, test_a_device_is_named_from_its_user_agent()

### Community 80 - "cook_ai.py"
Cohesion: 0.26
Nodes (6): DishGuess, DishList, IngredientGuess, kitchen_text(), Pick, PickList

### Community 81 - "MealLog.tsx"
Cohesion: 0.09
Nodes (27): amount(), MACROS, Macros(), MealLog(), MealRow(), newId(), Nutrients, Part (+19 more)

### Community 82 - "exceptions.py"
Cohesion: 0.22
Nodes (8): Conflict, DomainError, Forbidden, InvalidInput, NotFound, TooManyRequests, Unauthorized, Unavailable

### Community 83 - "10. Triển khai"
Cohesion: 0.33
Nodes (6): 10.1 Hạ tầng, 10.2 Container (`docker-compose.prod.yml`), 10.3 CI/CD (`.github/workflows/ci.yml`), 10.4 Biến môi trường (chỉ tên), 10.5 Dữ liệu cần nạp khi dựng mới, 10. Triển khai

### Community 85 - "3. Công nghệ sử dụng"
Cohesion: 0.33
Nodes (6): 3.1 Backend, 3.2 Frontend, 3.3 AI / ML, 3.4 Cơ sở dữ liệu, 3.5 Triển khai, 3. Công nghệ sử dụng

### Community 86 - ".__call__"
Cohesion: 0.21
Nodes (4): BodyLimitMiddleware, counted(), _refuse(), PayloadTooLarge

### Community 88 - "14. Phụ lục"
Cohesion: 0.22
Nodes (8): 12.1 Các quyết định lớn đã đảo chiều (đáng thảo luận trong báo cáo), 12. Lịch sử phát triển và các quyết định, 14. Phụ lục, Phụ lục A. Toàn bộ API (104 operation), Phụ lục B. Danh sách bảng cơ sở dữ liệu, Phụ lục C. Cây thư mục (độ sâu 3, file trong git), Phụ lục D. Thuật ngữ, Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp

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
Cohesion: 0.09
Nodes (32): Action(), run(), Block, blocksOf(), KitchenAssistant(), select(), send(), Pending (+24 more)

### Community 93 - "4. Cơ sở dữ liệu"
Cohesion: 0.50
Nodes (4): 4.1 Tổng quan, 4.3 Migration (Alembic, 26 bản), 4.4 Dữ liệu nạp sẵn (đếm trên DB dev ngày 20/12/2026), 4. Cơ sở dữ liệu

### Community 95 - "confirm_scan"
Cohesion: 0.27
Nodes (3): confirm_scan(), _new_entry(), store_by_hand()

### Community 97 - "enrich_recipes.py"
Cohesion: 0.23
Nodes (12): ask(), bhx_prompt(), Dish, Dishes, enrich(), generate(), Ingredient, load() (+4 more)

### Community 101 - "eval_freshness_app.py"
Cohesion: 0.16
Nodes (5): test_photos_are_resized_to_1920(), f1(), main(), raw_top(), summary()

### Community 102 - "test_recipe_import.py"
Cohesion: 0.13
Nodes (12): catalogue_of(), load(), main(), merged(), nutrition(), same_row(), serving_facts(), _row() (+4 more)

### Community 103 - "AppShell.tsx"
Cohesion: 0.05
Nodes (41): v6 Simple HUD (user decision 2026-12-05, Figma page "v6 — Simple HUD"), ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton() (+33 more)

### Community 104 - "MonkeyPatch"
Cohesion: 0.24
Nodes (4): client(), _FakeSession, test_each_group_loads_its_own_model(), test_the_two_output_model_names_the_food_or_other()

### Community 110 - "Profile.tsx"
Cohesion: 0.05
Nodes (64): CSP, nextConfig, SECURITY_HEADERS, DeleteAccount(), CodeStep(), mainEmail(), useSendCode(), Privacy() (+56 more)

### Community 112 - "send_message"
Cohesion: 0.11
Nodes (10): answer(), AssistantModel, ChatStore, Done, history_of(), NutritionSearch, refresh_summary(), ShoppingList (+2 more)

### Community 117 - "Onboarding.tsx"
Cohesion: 0.11
Nodes (25): ACTIVITY, ALLERGIES, ART, BodyStep(), Choices(), Cluster(), DIETS, Figure() (+17 more)

### Community 118 - "Identity / Application"
Cohesion: 0.29
Nodes (6): Identity / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 124 - "Recognition / Interfaces"
Cohesion: 0.33
Nodes (5): Invariants, Overview, Recognition / Interfaces, Side Effects, Verification

### Community 135 - "7. An toàn thực phẩm và quyền riêng tư"
Cohesion: 0.50
Nodes (4): 7.1 Luật an toàn thực phẩm (quy tắc 4.1 của dự án), 7.2 Human-in-the-loop, 7.3 Quyền riêng tư và bảo mật, 7. An toàn thực phẩm và quyền riêng tư

### Community 153 - "Advisory / Domain"
Cohesion: 0.29
Nodes (6): Advisory / Domain, Interface, Invariants, Overview, Side Effects, Verification

### Community 157 - "test_profile.py"
Cohesion: 0.08
Nodes (21): Household, PendingSignupRow, delete_accounts(), _delete(), _id(), test_alone_everything_goes(), test_shared_kitchen_keeps_its_food(), test_the_shared_demo_account_cannot_be_deleted() (+13 more)

### Community 160 - "post"
Cohesion: 0.10
Nodes (19): add_password(), confirm_code(), delete_me(), forgot_password(), google_login(), _language(), login(), logout() (+11 more)

### Community 173 - "advisory/application/use_cases.py"
Cohesion: 0.05
Nodes (35): AdvisoryRepository, browse_recipes(), calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read() (+27 more)

### Community 175 - "get"
Cohesion: 0.15
Nodes (6): current_id(), change_password(), household_events(), list_sessions(), options(), get()

### Community 186 - "SFG Setup & Run Guide"
Cohesion: 0.06
Nodes (20): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, freshness_routing.json (7 routed classes), Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), USDA FoodData Central, USDA FoodKeeper (+12 more)

### Community 200 - "recipes.py"
Cohesion: 0.10
Nodes (29): clean(), usable(), _best_first(), browse(), _fits(), Ingredient, _match(), name_key() (+21 more)

### Community 201 - "test_assistant_rules.py"
Cohesion: 0.11
Nodes (19): check_reply(), is_thinking(), _keeps(), _kinds(), plain_history(), Reply, _split_citations(), visible_so_far() (+11 more)

### Community 215 - "use_cases.py"
Cohesion: 0.13
Nodes (5): analyse(), list_scans(), run_scan(), start_scan(), store_crops()

### Community 240 - "Smart Food Guardian Blueprint"
Cohesion: 0.25
Nodes (7): Global Invariants, Global Side Effects, Local Interface & Invariants, Smart Food Guardian Blueprint, Subdirectories & System Boundaries, System Overview, System Verification

### Community 262 - "plan_router.py"
Cohesion: 0.07
Nodes (37): PlannedMeal, meal_of(), SqlPlanRepository, CookIngredientRead, ingredient_read(), AiDishRequest, Allergic, _allergies() (+29 more)

### Community 274 - "recognition/interfaces/router.py"
Cohesion: 0.05
Nodes (5): _message(), client(), events(), FakeAssistant, test_shelf_life_calendar_reminders_recipes_assistant()

### Community 400 - "SqlUserRepository"
Cohesion: 0.15
Nodes (9): SqlUserRepository, _to_entity(), confirm_password(), link_google(), read_me(), remove_method(), update_me(), _user() (+1 more)

### Community 507 - "test_food_just_added_or_changed_is_told_at_once"
Cohesion: 0.18
Nodes (3): pushed(), test_food_just_added_or_changed_is_told_at_once(), test_push_subscriptions_and_reminders()

### Community 512 - "test_sessions.py"
Cohesion: 0.10
Nodes (21): AuthSession, PasswordReset, unverify(), age(), browser(), email(), google(), renew() (+13 more)

### Community 601 - "SessionDep"
Cohesion: 0.19
Nodes (11): end_session(), _household(), join_household(), leave_household(), read_household(), read_kitchen_profile(), regenerate_invite_code(), remove_member() (+3 more)

## Knowledge Gaps
- **14 isolated node(s):** `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)`, `freshness_assessments table`, `freshness_routing.json (7 routed classes)` (+9 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1425 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **317 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window)` connect `DESIGN.md` to `useSceneStore.ts`, `AppShell.tsx`?**
  _High betweenness centrality (0.396) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `UserAccount` (e.g. with `confirm_password()` and `_detach()`) actually correct?**
  _`UserAccount` has 14 INFERRED edges - model-reasoned connections that need verification._
- **What connects `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)` to the rest of the system?**
  _14 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AIScanner.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.0873440285204991 - nodes in this community are weakly interconnected._
- **Why does `Tabs` connect `DESIGN.md` to `send_message`, `recipes.py`?**
  _High betweenness centrality (0.388) - this node is a cross-community bridge._
- **Should `react-query.gen.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.007929125138427464 - nodes in this community are weakly interconnected._
- **Why does `panelOf()` connect `useSceneStore.ts` to `DESIGN.md`, `AppShell.tsx`?**
  _High betweenness centrality (0.386) - this node is a cross-community bridge._