# Graph Report - apps  (2026-12-20)

## Corpus Check
- 495 files · ~537,867 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 60 file(s) not represented in the graph (top: .glb 26, .csv 12, (none) 10)

## Summary
- 3176 nodes · 6692 edges · 577 communities (94 shown, 483 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 183 edges (avg confidence: 0.91)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `89c2d24c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- KitchenAssistant
- react-query.gen.ts
- SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router
- AIScanner.tsx
- notificationsSubscribe
- generated/index.ts
- test_advisory_api.py
- Advisory / Application
- cook_router.py
- timing_estimate.py
- test_assistant_agent.py
- BaseModel
- confirm_scan
- Smart Food Guardian: số liệu, bảng và biểu đồ cho báo cáo
- assistant_ai.py
- asyncio
- screens.test.tsx
- Recognition / Application
- models.py
- Recognition / Infrastructure / AI
- InstantMock
- SessionDep
- index.ts
- sdk.gen.ts
- crawl_recipes.py
- useSceneStore.ts
- refresh_summary
- DESIGN.md
- FreshnessCheck.tsx
- 6. AI / Machine learning
- CookIdeas.tsx
- sqlalchemy
- Toolbox
- SettingsSheet.tsx
- Retriever
- Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp
- cook_ai.py
- SqlUserRepository
- 2. Kiến trúc hệ thống
- recognition/interfaces/router.py
- Identity / Infrastructure
- Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md)
- Identity / Interfaces
- answer
- advisoryCalculatePredictions
- advisory/application/use_cases.py
- authForgotPassword
- 11. Hiệu năng và số liệu đo
- 1. Tổng quan
- authChangePassword
- 5. Từng module backend
- 8. Giao diện người dùng
- createInfiniteParams
- authGoogleLogin
- authLinkGoogle
- authLogin
- extras.test.tsx
- authRefresh
- 10. Triển khai
- authRegister
- 3. Công nghệ sử dụng
- authResetPassword
- authVerifyEmail
- 14. Phụ lục
- cookAskCookIdeas
- 9. Kiểm thử và chất lượng
- Frontend PWA, UX & 3D Rules (`/frontend`)
- KitchenAssistant.tsx
- cookPutMeal
- 7. An toàn thực phẩm và quyền riêng tư
- time_chat.py
- enrich_recipes.py
- householdsJoinHousehold
- householdsRegenerateInviteCode
- recipesPlanWeek
- eval_freshness_app.py
- test_recipe_import.py
- AppShell.tsx
- inventoryCreateEntry
- graphify usage rules
- householdsRemoveMember
- mealsAnalyzeMeal
- createQueryKey
- usersDeleteAvatar
- advisoryMarkAllNotificationsRead
- make_figures.py
- notificationsUnsubscribe
- recipesSuggest
- Onboarding.tsx
- cook.py
- shoppingDeleteItem
- shoppingDismissIdea
- advisoryMarkNotificationRead
- 4. Cơ sở dữ liệu
- usersUploadAvatar
- CLAUDE
- Advisory / Domain
- test_vision.py
- inventoryListEntries
- seed_demo.py
- AdvisoryRepository
- mealsMealSummary
- visionListScans
- SFG Setup & Run Guide
- household_events
- recipes.py
- test_assistant_rules.py
- cookArrange
- advisoryStorageAdvice
- authListSessions
- use_cases.py
- catalogListCategories
- catalogListItems
- cookListEaten
- householdsReadHousehold
- inventoryEntryHistory
- cookAskOneDish
- cookMoveMeal
- inventoryGetSummary
- Smart Food Guardian Blueprint
- inventoryKitchenActivity
- inventoryWasteReport
- cookRemoveMeal
- inventoryWasteReportCsv
- householdsLeaveHousehold
- Chats
- mealsSearchFoods
- notificationsPushStatus
- authEndSession
- householdsRenameHousehold
- advisory/interfaces/schemas.py
- shoppingListIdeas
- systemHealth
- SessionDep
- identity/interfaces/router.py
- authRemoveMethod
- inventoryDeleteEntry
- inventoryDiscardEntry
- mealsDeleteMeal
- shoppingAddIdea
- inventoryUpdateEntry
- save_body
- mealsCreateMeal
- mealsUploadMealPhoto
- shoppingAskIdeas
- shoppingUpdateItem
- usersDeleteMe

## God Nodes (most connected - your core abstractions)
1. `createQueryKey()` - 49 edges
2. `SqlUserRepository` - 30 edges
3. `SqlAdvisoryRepository` - 28 edges
4. `Stock` - 27 edges
5. `AdvisoryRepository` - 25 edges
6. `SqlIdentityRepository` - 25 edges
7. `useSceneStore` - 25 edges
8. `SqlCookRepository` - 22 edges
9. `AppShell()` - 21 edges
10. `ask_cook_ideas()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Tabs` --references--> `Use`  [INFERRED]
  frontend/DESIGN.md → backend/app/modules/advisory/domain/recipes.py
- `4.2 Danh sách bảng theo context` --references--> `stock_key()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/cook.py
- `5.4 Advisory (tư vấn: hạn dùng, nhắc nhở, trợ lý, bữa ăn, nấu ăn)` --references--> `stock_key()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/domain/cook.py
- `6.6 Trợ lý bếp: agent LangGraph + RAG có kiểm soát trích dẫn` --references--> `suggest_recipes()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/application/use_cases.py
- `6.6 Trợ lý bếp: agent LangGraph + RAG có kiểm soát trích dẫn` --references--> `agent()`  [INFERRED]
  doc/BAO_CAO_TONG_HOP.md → backend/app/modules/advisory/infrastructure/assistant_ai.py

## Import Cycles
- None detected.

## Communities (577 total, 483 thin omitted)

### Community 0 - "KitchenAssistant"
Cohesion: 0.23
Nodes (13): KitchenAssistant(), select(), send(), writeActive(), assistantGetConversation(), assistantSendMessage(), mealsMealDay(), assistantGetConversationOptions() (+5 more)

### Community 1 - "react-query.gen.ts"
Cohesion: 0.01
Nodes (169): cookCookMealDraft(), cookListCookIdeas(), cookOpenLibraryRecipe(), cookPickCookDishes(), Options, shoppingListSuggestions(), usersReadKitchenProfile(), usersReadMe() (+161 more)

### Community 2 - "SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router"
Cohesion: 0.22
Nodes (8): 1. Project Overview, 1b. Current Focus: Fresh Food Vision First (user decision 2026-11-23), 2. Context & Memory Routing (Read ONLY when relevant), 3. Skills & Sub-Agents Mapping, 4. Core Non-Negotiable Rules, 5. Handoff Protocol ("chuyển giao"), graphify, SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router

### Community 3 - "AIScanner.tsx"
Cohesion: 0.07
Nodes (29): AIScanner(), reset(), start(), startSample(), startTyping(), blankRow(), FoodSuggestions(), fromItem() (+21 more)

### Community 5 - "generated/index.ts"
Cohesion: 0.01
Nodes (303): cookUploadCookPhoto(), visionConfirmScan(), AccountDeletion, ActivityRead, AdvisoryCalculatePredictionsErrors, AdvisoryCalculatePredictionsResponses, AdvisoryGetCalendarResponse, AdvisoryListNotificationsData (+295 more)

### Community 6 - "test_advisory_api.py"
Cohesion: 0.05
Nodes (6): State, system_prompt(), SqlAdvisoryRepository, events(), FakeAssistant, test_shelf_life_calendar_reminders_recipes_assistant()

### Community 10 - "Advisory / Application"
Cohesion: 0.29
Nodes (6): Advisory / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 11 - "cook_router.py"
Cohesion: 0.09
Nodes (18): CookPick, _browse(), _card(), CookAsk, CookIngredientRead, CookSave, ingredient_read(), _kcal() (+10 more)

### Community 12 - "timing_estimate.py"
Cohesion: 0.09
Nodes (12): plain(), catalogue_of(), load(), main(), merged(), nutrition(), serving_facts(), test_ingredients_tie_to_the_catalogue_by_vietnamese_name() (+4 more)

### Community 13 - "test_assistant_agent.py"
Cohesion: 0.10
Nodes (8): Asker, Leaker, Recorder, Talker, test_agent_runs_tools_and_answers_after_the_last_round(), call(), go(), ToolHappyLLM

### Community 14 - "BaseModel"
Cohesion: 0.08
Nodes (25): options(), read_stats(), AccountDeletion, AuthOptions, ChangePasswordRequest, DeviceRead, HouseholdUpdate, JoinRequest (+17 more)

### Community 15 - "confirm_scan"
Cohesion: 0.14
Nodes (13): Interface, Invariants, Overview, Recognition / Interfaces, Side Effects, Verification, _after_store(), confirm_scan() (+5 more)

### Community 16 - "Smart Food Guardian: số liệu, bảng và biểu đồ cho báo cáo"
Cohesion: 0.05
Nodes (40): 10.1 Chi phí cố định (giả định, thay bằng hóa đơn thật) – `doc/data/costs.csv`, hình `05_break_even.png`, 10.2 Chi phí API theo tính năng, 10. Chi phí vận hành, 1. Địa chỉ truy cập, 2.1 Nguồn, 2.2 Số ảnh của 21 loại (bảng `doc/data/freshness44_per_food.csv`, hình `01_freshness44_per_food.png`), 2.3 Lớp "Other" (bảng `doc/data/other_sources.csv`), 2.4 Cách chia tập (hình `02_split.png`) (+32 more)

### Community 19 - "assistant_ai.py"
Cohesion: 0.14
Nodes (6): get_assistant(), LangChainAssistant, _messages(), _text(), _tool(), run()

### Community 21 - "asyncio"
Cohesion: 0.10
Nodes (10): analyse(), run_scan(), check_freshness(), create_scan(), list_freshness_foods(), _photo(), _run(), FreshnessCheckRead (+2 more)

### Community 26 - "screens.test.tsx"
Cohesion: 0.05
Nodes (14): empty, noBody, open(), photo(), recheck(), SettingsSheet(), EntryRead, allRoutes() (+6 more)

### Community 29 - "Recognition / Application"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Application, Side Effects, Verification

### Community 30 - "models.py"
Cohesion: 0.08
Nodes (18): ChatConversation, ChatMessage, ChatSummary, FoodKnowledgeChunk, MealLog, NutritionFood, PlannedMeal, Recipe (+10 more)

### Community 32 - "Recognition / Infrastructure / AI"
Cohesion: 0.29
Nodes (6): Interface, Invariants, Overview, Recognition / Infrastructure / AI, Side Effects, Verification

### Community 37 - "SessionDep"
Cohesion: 0.10
Nodes (17): _dish(), SqlCookRepository, CookIdea, ask_ai(), ask_cook_ideas(), cook_meal_draft(), CookDishRead, CookIdeasRead (+9 more)

### Community 38 - "index.ts"
Cohesion: 0.05
Nodes (15): CookIngredientRead, PlanRead, cookDish, cookIdeas, cookLibrary, cookPlan, eaten, FIXTURE_DAY (+7 more)

### Community 40 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (177): assistantCreateConversation(), assistantDeleteConversation(), cookListCookPicks(), cookMealCooked(), cookSaveCookIdea(), householdsHouseholdEvents(), storageListLocations(), usersReadBody() (+169 more)

### Community 42 - "crawl_recipes.py"
Cohesion: 0.14
Nodes (9): bhx_row(), Blocks, crawl_bhx(), crawl_mealdb(), mealdb_row(), minutes(), save(), steps_of() (+1 more)

### Community 43 - "useSceneStore.ts"
Cohesion: 0.06
Nodes (30): baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window), Mobile (primary audience), Motion, Responsive (user decisions 2026-12-11), UX laws, DishDraftRead, PlannedMealRead, Angle (+22 more)

### Community 44 - "refresh_summary"
Cohesion: 0.36
Nodes (3): ChatStore, history_of(), refresh_summary()

### Community 45 - "DESIGN.md"
Cohesion: 0.07
Nodes (28): 24 px+, >= 3:1) and deep at the bottom (white small text >= 4.5:1), with a frosted rim: inset 0 0 28px 4px white/25, 3D scene now: the closed kitchen of 2026-12-11 (§ v6 HUD, "3D room v8"). What follows is its history;, 3D scene (v5, 2026-12-05): the user's walk-through kitchen, d:\3d\scenes\kitchen_walkthrough_sfg.blend (a copy of, chosen segment is #4a4641 so it does not vanish into the track). Light muted #3d3d42, dark muted #c9c3b9, Clearer glass (user decisions 2026-12-09): less fill, the same blur. `card`, `panel` and `glass` are white 30 % in light mode, Dark mode (user decisions 2026-12-09): follows the device, Settings › Appearance (Device / Light / Dark) and a quick, exported to public/models/kitchen_scene_v4.glb with a Cycles light map baked from its three area lights, #f1dda6, floor checker and gingham sage; a pantry cabinet over the fridge and a pin board on the back wall added), (+20 more)

### Community 46 - "FreshnessCheck.tsx"
Cohesion: 0.07
Nodes (17): DOT, foodKeyOf(), Frame, FreshnessCheck(), pick(), FreshnessResult(), Group, HANDLES (+9 more)

### Community 47 - "6. AI / Machine learning"
Cohesion: 0.22
Nodes (9): 6.1 Toàn cảnh: AI nào làm gì trong app hiện tại, 6.2 Model độ tươi rau quả: Freshness44, ResNet18 hai đầu ra (đang dùng), 6.3 Model độ tươi thịt: ViT-B/16 hai đầu ra (vòng 2, đang dùng ở máy dev), 6.4 Các vòng classifier trước (giữ cho báo cáo), 6.5 YOLO (Tier 1 cũ, đã bỏ khỏi app ngày 15/12/2026; giữ số liệu cho báo cáo), 6.7 Gemini, 6.8 Tổng hợp dataset, 6.9 Đánh giá tab Đi chợ (Gemini) (+1 more)

### Community 49 - "CookIdeas.tsx"
Cohesion: 0.06
Nodes (43): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), LibraryCard(), Nutrition(), PEOPLE (+35 more)

### Community 52 - "sqlalchemy"
Cohesion: 0.23
Nodes (5): upgrade(), upgrade(), upgrade(), downgrade(), upgrade()

### Community 53 - "Toolbox"
Cohesion: 0.20
Nodes (4): _clean(), profile_text(), Toolbox, Cited

### Community 55 - "SettingsSheet.tsx"
Cohesion: 0.07
Nodes (23): CSP, nextConfig, SECURITY_HEADERS, Account(), Appearance(), Failure(), Group, GroupBody() (+15 more)

### Community 56 - "Retriever"
Cohesion: 0.25
Nodes (3): NutritionSearch, Retriever, ShoppingList

### Community 57 - "Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp"
Cohesion: 0.25
Nodes (7): 12.1 Các quyết định lớn đã đảo chiều (đáng thảo luận trong báo cáo), 12. Lịch sử phát triển và các quyết định, 13.1 Hạn chế kỹ thuật, 13.2 Việc còn lại theo `PLAN.md` (Handoff 20/12/2026), 13.3 Hướng phát triển, 13. Hạn chế và hướng phát triển, Smart Food Guardian (SFG): tài liệu tổng hợp làm dữ liệu viết báo cáo đồ án tốt nghiệp

### Community 58 - "cook_ai.py"
Cohesion: 0.16
Nodes (8): DishGuess, DishList, GeminiCookWriter, get_cook_writer(), IngredientGuess, kitchen_text(), Pick, PickList

### Community 59 - "SqlUserRepository"
Cohesion: 0.06
Nodes (12): GoogleIdentity, Household, Identity, Member, method_of(), new_invite_code(), UserAccount, Household (+4 more)

### Community 60 - "2. Kiến trúc hệ thống"
Cohesion: 0.25
Nodes (8): 2.1 Bố cục monorepo, 2.2 Kiến trúc tổng thể, 2.3 DDD: 5 bounded context, 2.4 Luồng một request, 2.5 Pipeline AI 1: Quét đi chợ bằng Gemini (tab Quét › Đi chợ), 2.6 Pipeline AI 2: Tab Độ tươi bằng ONNX, 2.7 Pipeline AI 3: Trợ lý bếp (agent LangGraph + RAG), 2. Kiến trúc hệ thống

### Community 61 - "recognition/interfaces/router.py"
Cohesion: 0.05
Nodes (12): find_foods(), find_food_names(), _match(), FoodSuggestionRead, FakePicker, _gemini_with(), _Overloaded, _RateLimited (+4 more)

### Community 63 - "Identity / Infrastructure"
Cohesion: 0.29
Nodes (6): Identity / Infrastructure, Interface, Invariants, Overview, Side Effects, Verification

### Community 66 - "Identity / Interfaces"
Cohesion: 0.29
Nodes (6): Identity / Interfaces, Interface, Invariants, Overview, Side Effects, Verification

### Community 67 - "answer"
Cohesion: 0.08
Nodes (19): answer(), AssistantModel, Done, with_context(), without_shopping_question(), NoStock, test_a_reply_that_starts_with_reasoning_is_asked_again_once(), events() (+11 more)

### Community 69 - "advisory/application/use_cases.py"
Cohesion: 0.07
Nodes (21): calculate_predictions(), find_record(), storage_advice(), describe(), FoodKeeperRecord, match_record(), predict(), Prediction (+13 more)

### Community 71 - "11. Hiệu năng và số liệu đo"
Cohesion: 0.29
Nodes (7): 11.1 Model, 11.2 Gemini, 11.3 Trợ lý bếp (đo 20/12/2026 trên máy dev), 11.4 Ứng dụng, 11.5 Nhập 10 món: gõ tay và chụp ảnh, 11.6 Chi phí vận hành, 11. Hiệu năng và số liệu đo

### Community 72 - "1. Tổng quan"
Cohesion: 0.29
Nodes (7): 1.1 Bài toán, 1.2 Mục tiêu, 1.3 Người dùng, 1.4 Phạm vi, 1.5 Tính năng chính và mã use case, 1.6 Quy mô mã nguồn (đếm ngày 20/12/2026), 1. Tổng quan

### Community 74 - "5. Từng module backend"
Cohesion: 0.29
Nodes (7): 5.0 Hệ thống, 5.1 Identity (tài khoản, phiên, bếp chung, hồ sơ), 5.2 Recognition (nhận diện), 5.3 Inventory (kho, giỏ đi chợ), 5.5 Notification, 5.6 Giới hạn tốc độ và hạn mức, 5. Từng module backend

### Community 75 - "8. Giao diện người dùng"
Cohesion: 0.29
Nodes (7): 8.1 Bố cục chung, 8.2 Các tab và màn hình, 8.3 Căn bếp 3D, 8.4 Hệ thống thiết kế (`frontend/DESIGN.md`), 8.5 Đa ngôn ngữ, PWA, thông báo, 8.6 Lấy dữ liệu và kiểu, 8. Giao diện người dùng

### Community 76 - "createInfiniteParams"
Cohesion: 0.11
Nodes (18): advisoryListNotifications(), assistantListConversations(), cookGetPlan(), cookListLibrary(), shoppingListItems(), advisoryListNotificationsInfiniteOptions(), advisoryListNotificationsInfiniteQueryKey(), assistantListConversationsInfiniteOptions() (+10 more)

### Community 81 - "extras.test.tsx"
Cohesion: 0.07
Nodes (6): Note(), onVisibility(), Toaster(), TONE, topModal(), useHidden()

### Community 83 - "10. Triển khai"
Cohesion: 0.33
Nodes (6): 10.1 Hạ tầng, 10.2 Container (`docker-compose.prod.yml`), 10.3 CI/CD (`.github/workflows/ci.yml`), 10.4 Biến môi trường (chỉ tên), 10.5 Dữ liệu cần nạp khi dựng mới, 10. Triển khai

### Community 85 - "3. Công nghệ sử dụng"
Cohesion: 0.33
Nodes (6): 3.1 Backend, 3.2 Frontend, 3.3 AI / ML, 3.4 Cơ sở dữ liệu, 3.5 Triển khai, 3. Công nghệ sử dụng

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
Cohesion: 0.07
Nodes (19): Action(), run(), Block, blocksOf(), Pending, readActive(), Reply(), ReplyText() (+11 more)

### Community 95 - "7. An toàn thực phẩm và quyền riêng tư"
Cohesion: 0.50
Nodes (4): 7.1 Luật an toàn thực phẩm (quy tắc 4.1 của dự án), 7.2 Human-in-the-loop, 7.3 Quyền riêng tư và bảo mật, 7. An toàn thực phẩm và quyền riêng tư

### Community 97 - "enrich_recipes.py"
Cohesion: 0.23
Nodes (12): ask(), bhx_prompt(), Dish, Dishes, enrich(), generate(), Ingredient, load() (+4 more)

### Community 101 - "eval_freshness_app.py"
Cohesion: 0.18
Nodes (4): f1(), main(), raw_top(), summary()

### Community 102 - "test_recipe_import.py"
Cohesion: 0.19
Nodes (7): dish_name(), same_row(), _row(), test_bhx_article_keeps_the_first_recipe_only(), test_dish_name_from_heading_or_title(), test_serving_facts_only_when_the_figures_hold(), test_usda_rows_must_name_the_same_food()

### Community 103 - "AppShell.tsx"
Cohesion: 0.05
Nodes (45): v6 Simple HUD (user decision 2026-12-05, Figma page "v6 — Simple HUD"), ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton() (+37 more)

### Community 110 - "createQueryKey"
Cohesion: 0.15
Nodes (13): advisoryGetCalendar(), authOptions(), catalogLookupBarcode(), usersReadStats(), advisoryGetCalendarOptions(), advisoryGetCalendarQueryKey(), authOptionsOptions(), authOptionsQueryKey() (+5 more)

### Community 117 - "Onboarding.tsx"
Cohesion: 0.09
Nodes (30): ACTIVITY, ALLERGIES, ART, BodyStep(), Choices(), Cluster(), DIETS, Figure() (+22 more)

### Community 118 - "cook.py"
Cohesion: 0.09
Nodes (18): check(), Checked, choose(), clean(), CookIngredient, Dish, from_recipe(), harmful() (+10 more)

### Community 124 - "4. Cơ sở dữ liệu"
Cohesion: 0.40
Nodes (5): 4.1 Tổng quan, 4.2 Danh sách bảng theo context, 4.3 Migration (Alembic, 26 bản), 4.4 Dữ liệu nạp sẵn (đếm trên DB dev ngày 20/12/2026), 4. Cơ sở dữ liệu

### Community 153 - "Advisory / Domain"
Cohesion: 0.29
Nodes (6): Advisory / Domain, Interface, Invariants, Overview, Side Effects, Verification

### Community 157 - "test_vision.py"
Cohesion: 0.05
Nodes (28): client(), test_ai_picks_from_the_library(), body(), me(), test_a_deleted_photo_leaves_the_delivery_cache_too(), test_a_device_is_named_from_its_user_agent(), test_a_new_account_is_asked_its_profile_once(), test_avatar_is_a_small_square_without_metadata() (+20 more)

### Community 160 - "inventoryListEntries"
Cohesion: 0.40
Nodes (5): inventoryListEntries(), inventoryListEntriesInfiniteOptions(), inventoryListEntriesInfiniteQueryKey(), inventoryListEntriesOptions(), inventoryListEntriesQueryKey()

### Community 172 - "seed_demo.py"
Cohesion: 0.09
Nodes (9): main(), report(), seed(), accounts(), at(), main(), stock(), through_api() (+1 more)

### Community 173 - "AdvisoryRepository"
Cohesion: 0.13
Nodes (13): AdvisoryRepository, browse_recipes(), calendar(), generate_notifications(), list_notifications(), mark_all_read(), mark_read(), plan_meals() (+5 more)

### Community 175 - "mealsMealSummary"
Cohesion: 0.40
Nodes (5): mealsMealSummary(), mealsMealSummaryInfiniteOptions(), mealsMealSummaryInfiniteQueryKey(), mealsMealSummaryOptions(), mealsMealSummaryQueryKey()

### Community 177 - "visionListScans"
Cohesion: 0.40
Nodes (5): visionListScans(), visionListScansInfiniteOptions(), visionListScansInfiniteQueryKey(), visionListScansOptions(), visionListScansQueryKey()

### Community 186 - "SFG Setup & Run Guide"
Cohesion: 0.06
Nodes (20): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, freshness_routing.json (7 routed classes), Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), USDA FoodData Central, USDA FoodKeeper (+12 more)

### Community 200 - "recipes.py"
Cohesion: 0.13
Nodes (23): _best_first(), browse(), _fits(), Ingredient, _match(), name_key(), plan_week(), _plannable() (+15 more)

### Community 201 - "test_assistant_rules.py"
Cohesion: 0.11
Nodes (19): check_reply(), is_thinking(), _keeps(), _kinds(), plain_history(), Reply, _split_citations(), visible_so_far() (+11 more)

### Community 204 - "advisoryStorageAdvice"
Cohesion: 0.67
Nodes (3): advisoryStorageAdvice(), advisoryStorageAdviceOptions(), advisoryStorageAdviceQueryKey()

### Community 214 - "authListSessions"
Cohesion: 0.67
Nodes (3): authListSessions(), authListSessionsOptions(), authListSessionsQueryKey()

### Community 215 - "use_cases.py"
Cohesion: 0.11
Nodes (8): confirm_scan(), get_scan(), list_scans(), _new_entry(), start_scan(), store_by_hand(), store_crops(), list_scans()

### Community 219 - "catalogListCategories"
Cohesion: 0.67
Nodes (3): catalogListCategories(), catalogListCategoriesOptions(), catalogListCategoriesQueryKey()

### Community 224 - "catalogListItems"
Cohesion: 0.67
Nodes (3): catalogListItems(), catalogListItemsOptions(), catalogListItemsQueryKey()

### Community 229 - "cookListEaten"
Cohesion: 0.67
Nodes (3): cookListEaten(), cookListEatenOptions(), cookListEatenQueryKey()

### Community 232 - "householdsReadHousehold"
Cohesion: 0.67
Nodes (3): householdsReadHousehold(), householdsReadHouseholdOptions(), householdsReadHouseholdQueryKey()

### Community 233 - "inventoryEntryHistory"
Cohesion: 0.67
Nodes (3): inventoryEntryHistory(), inventoryEntryHistoryOptions(), inventoryEntryHistoryQueryKey()

### Community 239 - "inventoryGetSummary"
Cohesion: 0.67
Nodes (3): inventoryGetSummary(), inventoryGetSummaryOptions(), inventoryGetSummaryQueryKey()

### Community 240 - "Smart Food Guardian Blueprint"
Cohesion: 0.25
Nodes (7): Global Invariants, Global Side Effects, Local Interface & Invariants, Smart Food Guardian Blueprint, Subdirectories & System Boundaries, System Overview, System Verification

### Community 260 - "inventoryKitchenActivity"
Cohesion: 0.67
Nodes (3): inventoryKitchenActivity(), inventoryKitchenActivityOptions(), inventoryKitchenActivityQueryKey()

### Community 266 - "inventoryWasteReport"
Cohesion: 0.67
Nodes (3): inventoryWasteReport(), inventoryWasteReportOptions(), inventoryWasteReportQueryKey()

### Community 272 - "inventoryWasteReportCsv"
Cohesion: 0.67
Nodes (3): inventoryWasteReportCsv(), inventoryWasteReportCsvOptions(), inventoryWasteReportCsvQueryKey()

### Community 306 - "mealsSearchFoods"
Cohesion: 0.67
Nodes (3): mealsSearchFoods(), mealsSearchFoodsOptions(), mealsSearchFoodsQueryKey()

### Community 317 - "notificationsPushStatus"
Cohesion: 0.67
Nodes (3): notificationsPushStatus(), notificationsPushStatusOptions(), notificationsPushStatusQueryKey()

### Community 372 - "advisory/interfaces/schemas.py"
Cohesion: 0.19
Nodes (16): CalendarDay, CalendarOutcomeRead, CalendarRead, IngredientRead, MealPlanRead, MealPlanRequest, NotificationRead, PlannedDayRead (+8 more)

### Community 377 - "shoppingListIdeas"
Cohesion: 0.67
Nodes (3): shoppingListIdeas(), shoppingListIdeasOptions(), shoppingListIdeasQueryKey()

### Community 378 - "systemHealth"
Cohesion: 0.67
Nodes (3): systemHealth(), systemHealthOptions(), systemHealthQueryKey()

### Community 400 - "SessionDep"
Cohesion: 0.09
Nodes (26): SqlUserRepository, change_password(), delete_avatar(), _drop_photos(), end_session(), _household(), join_household(), leave_household() (+18 more)

### Community 401 - "identity/interfaces/router.py"
Cohesion: 0.08
Nodes (22): _avatar(), delete_me(), forgot_password(), google_login(), _language(), login(), logout(), _mail() (+14 more)

### Community 576 - "save_body"
Cohesion: 0.24
Nodes (5): _body(), preview_kcal(), save_body(), BodyProfileIn, BodyProfileRead

## Knowledge Gaps
- **14 isolated node(s):** `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)`, `freshness_assessments table`, `freshness_routing.json (7 routed classes)` (+9 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1265 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **483 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window)` connect `useSceneStore.ts` to `answer`, `DESIGN.md`, `AppShell.tsx`?**
  _High betweenness centrality (0.366) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `SqlUserRepository` (e.g. with `UserAccount` and `BodyRow`) actually correct?**
  _`SqlUserRepository` has 3 INFERRED edges - model-reasoned connections that need verification._
- **What connects `graphify usage rules`, `Skills & Sub-Agents Mapping (ponytail, gsap-react, sfg-cv-mapping, data-auditor, ddd-rag-reviewer)`, `AgriFreshNET (vegetable / fruit branch)` to the rest of the system?**
  _14 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `react-query.gen.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.011695906432748537 - nodes in this community are weakly interconnected._
- **Why does `Tabs` connect `answer` to `recipes.py`, `useSceneStore.ts`?**
  _High betweenness centrality (0.361) - this node is a cross-community bridge._
- **Should `AIScanner.tsx` be split into smaller, more focused modules?**
  _Cohesion score 0.07051282051282051 - nodes in this community are weakly interconnected._
- **Why does `panelOf()` connect `useSceneStore.ts` to `AppShell.tsx`?**
  _High betweenness centrality (0.360) - this node is a cross-community bridge._