# Graph Report - apps  (2026-12-13)

## Corpus Check
- 470 files · ~460,491 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 48 file(s) not represented in the graph (top: .glb 26, (none) 10, .blend 4)

## Summary
- 5367 nodes · 14533 edges · 307 communities (150 shown, 157 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 772 edges (avg confidence: 0.89)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `b67cc90c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- react-query.gen.ts
- draco_wasm_wrapper.js
- build_kitchen_scene.py
- SettingsSheet.tsx
- MealLog.tsx
- answer
- plan_router.py
- Identity Use Cases
- advisory/interfaces/router.py
- onnx.py
- recognition/interfaces/router.py
- SqlShoppingRepository
- cook.py
- React Best Practices Skill
- test_vision.py
- application/sessions.py
- sqlalchemy
- Recorder
- inventory/application/use_cases.py
- inventory/domain/rules.py
- core/gemini.py
- lookup_barcode
- KitchenAssistant.tsx
- recognition/application/use_cases.py
- WeekPanes.tsx
- Cited
- UUID
- API Body Serializers
- cabinets
- API Client Types
- test_sessions.py
- test_shelf_life_calendar_reminders_recipes_assistant
- environment
- ideas_router.py
- seed_demo.py
- fixtures/index.ts
- notification/interfaces/router.py
- application/shopping_ideas.py
- test_food_just_added_or_changed_is_told_at_once
- assistant_schemas.py
- API Client Runtime
- SqlScanRepository
- FridgeFoods.tsx
- useFoodStore.ts
- Part
- sqlalchemy
- AGENTS
- SqlRecordRepository
- application/shopping.py
- tsconfig
- domain/assistant.py
- docker-compose
- AGENTS
- package.json
- Part
- UserAccount
- KitchenScene.tsx
- Analysis
- identity/interfaces/router.py
- AGENTS
- SFG-Bento-3D-Studio-Mesh design system (v4.3)
- test_shopping.py
- linear
- assistant_ai.py
- params.gen
- SettingsSheet.tsx
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- summary
- AGENTS
- YoloDetector
- rag.py
- AppShell.tsx
- scripts
- AGENTS
- server-cache-lru
- inventory/interfaces/schemas.py
- AdvisoryRepository
- SFG Setup & Run Guide
- with
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- Inventory / Application
- foodModels.ts
- services
- pnpm-workspace
- setup.ts
- rendering-resource-hints
- scan-sample
- rendering-hoist-jsx
- rendering-svg-precision
- Advisory / Application
- cook_router.py
- badge-96
- icon-512
- SqlSessionRepository
- CLAUDE
- household_events
- health
- file
- icon-192
- icon-maskable-512
- next
- apple-icon
- advisory/application/use_cases.py
- CLAUDE
- globe
- vercel
- window
- pyproject
- backend
- Chats
- test_plan.py
- test_profile.py
- open_shelves
- steps
- gen_vapid.py
- meals_router.py
- Part
- bodySerializer.gen.ts
- fridge
- get_current_user_id
- SqlAssistantRepository
- 2-Tier AI Architecture for Fresh Food
- bake_lightmap
- build_kitchen_scene_v3.py
- upload_avatar
- make_icons.py
- eslint.config.mjs
- frontend/src/app/privacy
- UUID
- d24a95d8b665_backfill_shopping_aisles.py
- Settings
- frontend/src/components/fridge
- list_scans
- FakeAssistant
- noise
- dependencies
- FakeSmtp
- FakeReader
- linear
- generated/client.gen.ts
- cabinets
- identity/EGM.md
- streak
- Recognition / Domain
- modules/EGM.md
- Notification / Infrastructure
- frontend/src/components/fridge
- main.py
- dropped
- .nutrition
- bake_lightmap
- Alembic (migration environment)
- Recognition / Infrastructure / AI
- Smart Food Guardian Blueprint
- b3
- frontend/src/app
- postgres
- pantry
- caddy
- frontend/src/lib/api
- ci.yml
- operation_id
- get_session
- with_usda
- Dish
- frontend/src/app/version
- frontend/src/components/canvas
- Advisory / Domain
- Identity / Domain
- Advisory / Infrastructure
- Identity / Application
- Inventory / Domain
- Inventory / Infrastructure
- Recognition / Application
- Deploy Smart Food Guardian lên VPS
- env
- deploy
- postgres
- Scripts
- deploy
- frontend
- frontend
- env
- frontend/src/store
- setup_vps.sh

## God Nodes (most connected - your core abstractions)
1. `useSceneStore` - 57 edges
2. `react` - 52 edges
3. `SqlEntryRepository` - 50 edges
4. `delete_accounts()` - 46 edges
5. `motionDuration()` - 45 edges
6. `NotFound` - 44 edges
7. `createQueryKey()` - 44 edges
8. `useFoodStore()` - 44 edges
9. `Base` - 42 edges
10. `SqlAdvisoryRepository` - 42 edges

## Surprising Connections (you probably didn't know these)
- `3. Gemini hỏng mà không ai biết, kể cả trong bảng đo` --references--> `TieredVisionInference`  [INFERRED]
  concepts_brief.md → backend/app/modules/recognition/infrastructure/ai/tiered.py
- `Interface` --references--> `Theme`  [INFERRED]
  frontend/src/lib/EGM.md → frontend/src/lib/theme.ts
- `Invariants` --references--> `watchVersion()`  [INFERRED]
  frontend/src/app/version/EGM.md → frontend/src/lib/pwa.ts
- `Overview` --references--> `useFoodStore()`  [INFERRED]
  frontend/src/components/ui/EGM.md → frontend/src/store/useFoodStore.ts
- `Overview` --references--> `useFoodStore()`  [INFERRED]
  frontend/src/store/EGM.md → frontend/src/store/useFoodStore.ts

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Five backend DDD bounded contexts** — backend_claude_identity_context, backend_claude_recognition_context, backend_claude_inventory_context, backend_claude_advisory_context, backend_claude_notification_context [EXTRACTED 1.00]
- **2-tier fresh-food scan flow (detect, route, assess, persist)** — claude_tier1_yolo11s_detection, claude_tier2_freshness_assessment, claude_ai_detections_table, claude_freshness_assessments_table, claude_vision_scans_api, backend_claude_recognition_context [EXTRACTED 1.00]
- **useEffectEvent stable-callback pattern** — _claude_skills_vercel_react_best_practices_rules_advanced_effect_event_deps_useeffectevent, _claude_skills_vercel_react_best_practices_rules_advanced_effect_event_deps_no_effect_events_in_deps, _claude_skills_vercel_react_best_practices_rules_advanced_event_handler_refs_store_event_handlers_in_refs, _claude_skills_vercel_react_best_practices_rules_advanced_use_latest_useeffectevent_stable_callback [EXTRACTED 1.00]
- **Waterfall elimination rule set (async-*)** — _claude_skills_vercel_react_best_practices_rules_async_api_routes_prevent_waterfall_api_routes, _claude_skills_vercel_react_best_practices_rules_async_cheap_condition_before_await_cheap_condition_before_async_flag, _claude_skills_vercel_react_best_practices_rules_async_defer_await_defer_await_until_needed, _claude_skills_vercel_react_best_practices_rules_async_dependencies_dependency_based_parallelization, _claude_skills_vercel_react_best_practices_rules_async_parallel_promise_all_independent_operations, _claude_skills_vercel_react_best_practices_rules_async_suspense_boundaries_strategic_suspense_boundaries, _claude_skills_vercel_react_best_practices_rules__sections_async_section [EXTRACTED 1.00]
- **Keep UI responsive under frequent updates** — _claude_skills_vercel_react_best_practices_rules_rerender_transitions_use_transitions_for_non_urgent_updates, _claude_skills_vercel_react_best_practices_rules_rerender_use_deferred_value_use_usedeferredvalue_for_expensive_derived_renders, _claude_skills_vercel_react_best_practices_rules_rerender_use_ref_transient_values_use_useref_for_transient_values [INFERRED 0.75]
- **Avoid unnecessary or misplaced useEffect work** — _claude_skills_vercel_react_best_practices_rules_rerender_dependencies_narrow_effect_dependencies, _claude_skills_vercel_react_best_practices_rules_rerender_derived_state_no_effect_calculate_derived_state_during_rendering, _claude_skills_vercel_react_best_practices_rules_rerender_move_effect_to_event_put_interaction_logic_in_event_handlers, _claude_skills_vercel_react_best_practices_rules_rerender_split_combined_hooks_split_combined_hook_computations [INFERRED 0.85]
- **Food safety guardrail enforced across rules, backend and UI** — claude_food_safety_guardrail, claude_hard_coded_advice, claude_human_in_the_loop, backend_claude_assistant_guardrail, frontend_design_ui_food_safety_rule, frontend_claude_scanning_hitl_ux [INFERRED 0.85]
- **Lazy/deferred module loading to shrink initial bundle** — _claude_skills_vercel_react_best_practices_rules_bundle_conditional_conditional_module_loading, _claude_skills_vercel_react_best_practices_rules_bundle_defer_third_party_defer_non_critical_third_party, _claude_skills_vercel_react_best_practices_rules_bundle_dynamic_imports_dynamic_imports_heavy_components, _claude_skills_vercel_react_best_practices_rules_bundle_preload_preload_on_user_intent [INFERRED 0.85]
- **Parallel async / waterfall-elimination patterns** — _claude_skills_vercel_react_best_practices_agents_promise_all_independent_ops, _claude_skills_vercel_react_best_practices_agents_dependency_based_parallelization, _claude_skills_vercel_react_best_practices_agents_prevent_waterfall_chains_api_routes, _claude_skills_vercel_react_best_practices_agents_parallel_nested_fetching, _claude_skills_vercel_react_best_practices_agents_parallel_fetching_composition [INFERRED 0.85]
- **Server caching layers: React.cache, LRU, module-level hoisting** — _claude_skills_vercel_react_best_practices_agents_react_cache_dedup, _claude_skills_vercel_react_best_practices_agents_cross_request_lru_caching, _claude_skills_vercel_react_best_practices_agents_hoist_static_io, _claude_skills_vercel_react_best_practices_agents_fluid_compute [INFERRED 0.85]
- **Stable callback / effect-dependency patterns** — _claude_skills_vercel_react_best_practices_agents_functional_setstate, _claude_skills_vercel_react_best_practices_agents_store_event_handlers_in_refs, _claude_skills_vercel_react_best_practices_agents_useeffectevent_stable_callback, _claude_skills_vercel_react_best_practices_agents_effect_events_not_in_deps, _claude_skills_vercel_react_best_practices_agents_useeffectevent_api [INFERRED 0.85]
- **Server-side caching scopes: per-request, cross-request, module-level** — _claude_skills_vercel_react_best_practices_rules_server_cache_react_per_request_deduplication_with_react_cache, _claude_skills_vercel_react_best_practices_rules_server_cache_lru_cross_request_lru_caching, _claude_skills_vercel_react_best_practices_rules_server_hoist_static_io_hoist_static_io_to_module_level, _claude_skills_vercel_react_best_practices_rules_server_no_shared_module_state_avoid_shared_module_state_for_request_data [INFERRED 0.85]
- **Map/Set-based caching and O(1) lookup rules** — _claude_skills_vercel_react_best_practices_rules_js_cache_function_results_cache_repeated_function_calls, _claude_skills_vercel_react_best_practices_rules_js_cache_storage_cache_storage_api_calls, _claude_skills_vercel_react_best_practices_rules_js_index_maps_build_index_maps, _claude_skills_vercel_react_best_practices_rules_js_set_map_lookups_set_map_o1_lookups [INFERRED 0.85]
- **Single-pass array processing rules** — _claude_skills_vercel_react_best_practices_rules_js_combine_iterations_combine_multiple_array_iterations, _claude_skills_vercel_react_best_practices_rules_js_flatmap_filter_flatmap_map_and_filter, _claude_skills_vercel_react_best_practices_rules_js_min_max_loop_loop_for_min_max [INFERRED 0.85]

## Communities (307 total, 157 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.01
Nodes (462): client, advisoryCalculatePredictions(), advisoryMarkAllNotificationsRead(), advisoryMarkNotificationRead(), advisoryStorageAdvice(), assistantCreateConversation(), catalogListItems(), catalogLookupBarcode() (+454 more)

### Community 1 - "react-query.gen.ts"
Cohesion: 0.01
Nodes (271): UsedUp(), advisoryGetCalendar(), advisoryListNotifications(), assistantDeleteConversation(), assistantGetConversation(), assistantListConversations(), authChangePassword(), authEndSession() (+263 more)

### Community 2 - "draco_wasm_wrapper.js"
Cohesion: 0.07
Nodes (26): A(), B(), C(), D(), E(), f(), e(), G() (+18 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.15
Nodes (15): bin_(), board(), build(), cabinets(), corner_plant(), floor(), fridge(), handle() (+7 more)

### Community 4 - "SettingsSheet.tsx"
Cohesion: 0.05
Nodes (80): registered, requestId, responseId, DeleteAccount(), EmptyKitchen(), InstallApp(), InstallCard(), wasHidden() (+72 more)

### Community 5 - "MealLog.tsx"
Cohesion: 0.05
Nodes (82): metadata, NotFoundPage(), rgb(), RGB, STOPS, AIScanner(), reset(), start() (+74 more)

### Community 6 - "answer"
Cohesion: 0.11
Nodes (9): answer(), AssistantModel, ChatStore, Done, NutritionSearch, refresh_summary(), Retriever, ShoppingList (+1 more)

### Community 7 - "plan_router.py"
Cohesion: 0.07
Nodes (28): publish(), InvalidInput, SqlPlanRepository, AiDishRequest, arrange(), ArrangedRead, ArrangeRequest, ask_one_dish() (+20 more)

### Community 8 - "Identity Use Cases"
Cohesion: 0.10
Nodes (25): Conflict, delete_account(), _detach(), get_household(), get_me(), google_login(), join_household(), leave_household() (+17 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.04
Nodes (49): scale(), get_embedder(), SqlAdvisoryRepository, remind_now(), calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read() (+41 more)

### Community 10 - "onnx.py"
Cohesion: 0.12
Nodes (12): candidates(), choose(), decode(), letterbox(), merge_views(), nms(), probabilities(), touches_inner_edge() (+4 more)

### Community 11 - "recognition/interfaces/router.py"
Cohesion: 0.07
Nodes (21): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), stream(), ReviewedItem, _keep_crops(), BoxRead (+13 more)

### Community 12 - "SqlShoppingRepository"
Cohesion: 0.14
Nodes (7): _shopping(), SqlShoppingRepository, ShoppingItemRead, add_item(), item_read(), _read_all(), update_item()

### Community 13 - "cook.py"
Cohesion: 0.18
Nodes (16): _best_first(), _fits(), Ingredient, _match(), plan_week(), _plannable(), Recipe, Stock (+8 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "test_vision.py"
Cohesion: 0.03
Nodes (58): analyse(), Box, DetectedFood, Opinion, FreshnessClassifier, ObjectDetector, VisionInference, is_correction() (+50 more)

### Community 17 - "application/sessions.py"
Cohesion: 0.07
Nodes (21): DomainError, Forbidden, Unauthorized, hash_password(), verify_password(), change_password(), current_id(), end_device() (+13 more)

### Community 18 - "sqlalchemy"
Cohesion: 0.04
Nodes (18): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade() (+10 more)

### Community 19 - "Recorder"
Cohesion: 0.10
Nodes (10): NoStock, Recorder, Talker, test_agent_runs_tools_and_answers_after_the_last_round(), call(), go(), go(), go() (+2 more)

### Community 20 - "inventory/application/use_cases.py"
Cohesion: 0.09
Nodes (22): NotFound, _check_section(), create_entry(), delete_entry(), history(), list_catalog_items(), list_categories(), list_entries() (+14 more)

### Community 21 - "inventory/domain/rules.py"
Cohesion: 0.18
Nodes (10): advice(), take(), main(), report(), seed(), entry(), test_expiring_soon_window(), test_no_day_count_for_semi_fresh_or_rotten() (+2 more)

### Community 22 - "core/gemini.py"
Cohesion: 0.06
Nodes (17): ask_json(), client(), shrink(), GeminiEmbedder, DishGuess, DishList, GeminiCookWriter, IngredientGuess (+9 more)

### Community 23 - "lookup_barcode"
Cohesion: 0.10
Nodes (3): SqlBarcodeCache, lookup_barcode(), _now()

### Community 24 - "KitchenAssistant.tsx"
Cohesion: 0.22
Nodes (19): Action(), run(), KitchenAssistant(), select(), send(), Pending, readActive(), Reply() (+11 more)

### Community 25 - "recognition/application/use_cases.py"
Cohesion: 0.13
Nodes (11): NewEntry, confirm_scan(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), Scan (+3 more)

### Community 26 - "WeekPanes.tsx"
Cohesion: 0.05
Nodes (113): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), PEOPLE, round2(), SaveButton() (+105 more)

### Community 27 - "Cited"
Cohesion: 0.24
Nodes (4): _clean(), Toolbox, Cited, run()

### Community 28 - "UUID"
Cohesion: 0.10
Nodes (10): activity(), add_item(), clear_bought(), delete_item(), _item(), list_items(), update_item(), MemberActivity (+2 more)

### Community 29 - "API Body Serializers"
Cohesion: 0.20
Nodes (18): createQuerySerializer(), ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode(), separatorObjectExplode(), serializeArrayParam() (+10 more)

### Community 30 - "cabinets"
Cohesion: 0.14
Nodes (11): bottle(), broccoli(), cabinets(), can(), carton(), fridge(), glass_jar(), handle() (+3 more)

### Community 32 - "API Client Types"
Cohesion: 0.17
Nodes (19): BuildUrlFn, Client, ClientOptions, Config, CreateClientConfig, MethodFn, OmitKeys, Options (+11 more)

### Community 33 - "test_sessions.py"
Cohesion: 0.10
Nodes (22): available(), configured(), send_reset_code(), AuthSession, PasswordReset, age(), browser(), email() (+14 more)

### Community 34 - "test_shelf_life_calendar_reminders_recipes_assistant"
Cohesion: 0.29
Nodes (3): client(), events(), test_shelf_life_calendar_reminders_recipes_assistant()

### Community 35 - "environment"
Cohesion: 0.22
Nodes (9): environment, AUTH_DEV_FALLBACK, CORS_ORIGINS, DATABASE_URL, ENV, FORWARDED_ALLOW_IPS, ONNX_MODELS_DIR, PUBLIC_BASE_URL (+1 more)

### Community 36 - "ideas_router.py"
Cohesion: 0.12
Nodes (10): add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead, list_ideas(), _read() (+2 more)

### Community 37 - "seed_demo.py"
Cohesion: 0.10
Nodes (15): digest(), Due, due(), with_meal(), accounts(), at(), main(), stock() (+7 more)

### Community 38 - "fixtures/index.ts"
Cohesion: 0.04
Nodes (44): Providers(), LiquidBackdrop(), paletteAt(), body, devices, full, open(), photo() (+36 more)

### Community 39 - "notification/interfaces/router.py"
Cohesion: 0.10
Nodes (9): enabled(), SqlPushSubscriptions, push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe() (+1 more)

### Community 40 - "application/shopping_ideas.py"
Cohesion: 0.12
Nodes (7): add_idea(), ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), context_text(), SqlIdeaRepository

### Community 42 - "assistant_schemas.py"
Cohesion: 0.23
Nodes (9): ActionRead, ChatEvent, ConversationDetail, ConversationRead, MessageCreate, MessageRead, NoticeRead, ProfileChanges (+1 more)

### Community 43 - "API Client Runtime"
Cohesion: 0.17
Nodes (20): createClient(), ReqInit, buildUrl(), checkForExistence(), createConfig(), createInterceptors(), defaultHeaders, defaultQuerySerializer (+12 more)

### Community 44 - "SqlScanRepository"
Cohesion: 0.13
Nodes (8): ScanItem, AIDetection, AIModelVersion, AIScan, AssessmentCorrection, FreshnessAssessment, _opinion(), SqlScanRepository

### Community 45 - "FridgeFoods.tsx"
Cohesion: 0.40
Nodes (8): kitchenParts(), Part, partName(), partOf(), pieceOf(), STANDS_FOR, room(), three

### Community 46 - "useFoodStore.ts"
Cohesion: 0.04
Nodes (124): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), itemsIn(), sectionForZone(), sectionOf() (+116 more)

### Community 47 - "Part"
Cohesion: 0.27
Nodes (10): bin_(), board(), build(), corner_plant(), floor(), island(), Part, room() (+2 more)

### Community 48 - "sqlalchemy"
Cohesion: 0.06
Nodes (35): downgrade(), upgrade(), Base, created_at(), one_of(), UUIDPk, Idea, ingredient_json() (+27 more)

### Community 50 - "SqlRecordRepository"
Cohesion: 0.13
Nodes (9): SqlRecordRepository, _cell(), delete_item(), kitchen_activity(), list_items(), list_suggestions(), waste_report(), waste_report_csv() (+1 more)

### Community 51 - "application/shopping.py"
Cohesion: 0.09
Nodes (17): suggestions(), waste_report(), Activity, CategoryOutcome, Finished, MemberOutcome, OutcomeRow, WastedFood (+9 more)

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.11
Nodes (16): check_reply(), _keeps(), _kinds(), plain_history(), Reply, visible_so_far(), nutrients_of(), parse() (+8 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "package.json"
Cohesion: 0.08
Nodes (30): devDependencies, @hey-api/openapi-ts@^0.99.0, jsdom@^26.1.0, tailwindcss@^4, @tailwindcss/turbopack@^4, @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.14, @types/node@^22.20.7 (+22 more)

### Community 59 - "UserAccount"
Cohesion: 0.08
Nodes (14): set_body(), BodyProfile, KcalSuggestion, suggest_kcal(), Member, new_invite_code(), SqlHouseholdRepository, SqlUserRepository (+6 more)

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.05
Nodes (55): DRACO, Food(), FridgeFoods(), Action, actionOf(), aim, BAKED_LIGHT, CameraRig() (+47 more)

### Community 61 - "Analysis"
Cohesion: 0.12
Nodes (16): 1. Nghiêm trọng nhất: phép đo ở bước 1 không trả lời được câu hỏi ở bước 4, 2. Bước 2 sửa tên món nhưng chưa sửa phần ảnh được chấm, 3. Gemini hỏng mà không ai biết, kể cả trong bảng đo, 4. Số liệu cũ không mô tả app hôm nay, 5. 30-40 ảnh chỉ đủ thấy chênh lệch lớn, 6. Buổi demo có vài chỗ dễ vấp dù mô hình chạy đúng, 7. Kế hoạch chưa nhắc tới việc bắt buộc: báo cáo, Alternatives Weighed (+8 more)

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.06
Nodes (52): DishIngredient, change_password(), delete_me(), end_session(), google_login(), _household(), join_household(), leave_household() (+44 more)

### Community 64 - "SFG-Bento-3D-Studio-Mesh design system (v4.3)"
Cohesion: 0.09
Nodes (12): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), freshness_routing.json (7 routed classes), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Desktop layout (rail, top pill nav, 3D studio split), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan) (+4 more)

### Community 65 - "test_shopping.py"
Cohesion: 0.09
Nodes (19): clean(), barcode(), BarcodeLookup, category_from_tags(), valid_gtin(), BarcodeCache, _base(), converted() (+11 more)

### Community 66 - "linear"
Cohesion: 0.14
Nodes (10): checker(), gingham(), grain(), granite(), linear(), material(), noise(), normal_from() (+2 more)

### Community 67 - "assistant_ai.py"
Cohesion: 0.10
Nodes (6): get_assistant(), LangChainAssistant, _messages(), State, _text(), _tool()

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "SettingsSheet.tsx"
Cohesion: 0.05
Nodes (64): CSP, nextConfig, SECURITY_HEADERS, Interface, doto, metadata, RootLayout(), sans (+56 more)

### Community 70 - "AGENTS"
Cohesion: 0.20
Nodes (3): 6. Rendering Performance (MEDIUM), next/script, SVGO

### Community 71 - "AGENTS"
Cohesion: 0.25
Nodes (3): better-all library, 1. Eliminating Waterfalls (CRITICAL), React Suspense

### Community 73 - "bake_lightmap"
Cohesion: 0.20
Nodes (5): bake_lightmap(), lightmap_uvs(), meshes(), srgb(), texture()

### Community 74 - "summary"
Cohesion: 0.18
Nodes (7): summary(), DayOutcome, Summary, freshness_score(), is_expiring_soon(), urgency_key(), test_freshness_score_ignores_unassessed()

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 76 - "YoloDetector"
Cohesion: 0.24
Nodes (3): OnnxClassifier, _session(), YoloDetector

### Community 77 - "rag.py"
Cohesion: 0.08
Nodes (7): history_of(), profile_text(), title_of(), system_prompt(), FoodKeeperRetriever, send_message(), shopping_names()

### Community 78 - "AppShell.tsx"
Cohesion: 0.09
Nodes (44): KitchenCanvas, ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton() (+36 more)

### Community 79 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, gen:api, lint, openapi:export, start, test (+1 more)

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 82 - "inventory/interfaces/schemas.py"
Cohesion: 0.15
Nodes (21): ActivityRead, BarcodeRead, CatalogItemRead, CategoryOutcomeRead, CategoryRead, DayOutcomeRead, EntryCreate, EntryUpdate (+13 more)

### Community 83 - "AdvisoryRepository"
Cohesion: 0.09
Nodes (16): AdvisoryRepository, calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read(), mark_read() (+8 more)

### Community 84 - "SFG Setup & Run Guide"
Cohesion: 0.10
Nodes (17): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), Identity bounded context (OAuth2/JWT, Google login, Household, consent), Inventory bounded context (zones, urgency sort, outcome logging), Notification bounded context (Web Push VAPID, Email reminders), nutrition_foods table, Backend Tech Standards (Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 async), USDA FoodData Central, USDA FoodKeeper (+9 more)

### Community 85 - "with"
Cohesion: 0.12
Nodes (16): with, build-args, cache, cache-dependency-path, cache-from, cache-to, context, enable-cache (+8 more)

### Community 87 - "queryKeySerializer.gen"
Cohesion: 0.48
Nodes (6): isPlainObject(), JsonValue, queryKeyJsonReplacer(), serializeQueryKeyValue(), serializeSearchParams(), stringifyToJsonValue()

### Community 90 - "Inventory / Application"
Cohesion: 0.10
Nodes (15): Interface, Invariants, Inventory / Application, Overview, Side Effects, Verification, Inventory, Overview (+7 more)

### Community 91 - "foodModels.ts"
Cohesion: 0.13
Nodes (15): areasOf(), BY_CATEGORY, CRISPERS, DOOR_BINS, FOOD_MODELS, FREEZER, inside, modelOf() (+7 more)

### Community 92 - "services"
Cohesion: 0.22
Nodes (8): image, restart, services, frontend, volumes, caddy_config, caddy_data, pgdata

### Community 93 - "pnpm-workspace"
Cohesion: 0.33
Nodes (5): allowBuilds, @parcel/watcher, sharp, @swc/core, unrs-resolver

### Community 94 - "setup.ts"
Cohesion: 0.13
Nodes (3): FakeEventSource, noCanvas, NoopObserver

### Community 97 - "scan-sample"
Cohesion: 0.67
Nodes (4): Demo Scan Sample Image (3D kitchen scene), Fruit Bowl (orange, lemon, red tomato/apple), Stylized Green Kitchen Scene, Pastry / Cake with Strawberry

### Community 101 - "Advisory / Application"
Cohesion: 0.11
Nodes (15): Advisory / Application, Interface, Invariants, Overview, Side Effects, Verification, Advisory, Overview (+7 more)

### Community 102 - "cook_router.py"
Cohesion: 0.08
Nodes (22): stock_key(), get_cook_writer(), _dish(), SqlCookRepository, CookIdea, ask_ai(), ask_cook_ideas(), cook_meal_draft() (+14 more)

### Community 103 - "badge-96"
Cohesion: 0.67
Nodes (3): Notification Badge Icon (96px white leaf), Leaf Motif (fresh food symbol), PWA Push Notification Badge

### Community 104 - "icon-512"
Cohesion: 0.67
Nodes (3): SFG PWA App Icon 512px (lime leaf on dark rounded square), Leaf Motif (freshness symbol), Lime-on-Dark Brand Palette

### Community 105 - "SqlSessionRepository"
Cohesion: 0.12
Nodes (6): Device, _first(), ResetCode, Session, SqlSessionRepository, test_a_device_is_named_from_its_user_agent()

### Community 131 - "advisory/application/use_cases.py"
Cohesion: 0.06
Nodes (34): _chain(), is_overloaded(), is_rate_limited(), kitchen_line(), Source, describe(), FoodKeeperRecord, match_record() (+26 more)

### Community 148 - "backend"
Cohesion: 0.25
Nodes (8): depends_on, env_file, image, restart, volumes, postgres, condition, backend

### Community 151 - "test_plan.py"
Cohesion: 0.09
Nodes (25): check(), Checked, clean(), harmful(), Kitchen, usable(), empty_slots(), fill() (+17 more)

### Community 157 - "test_profile.py"
Cohesion: 0.06
Nodes (25): create_access_token(), read_access_token(), GoogleIdentity, SqlAccountData, LocalImageStorage, delete_accounts(), _delete(), _id() (+17 more)

### Community 159 - "open_shelves"
Cohesion: 0.29
Nodes (4): herb(), open_shelves(), plant(), pot()

### Community 160 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, id, name, run, uses

### Community 171 - "meals_router.py"
Cohesion: 0.05
Nodes (26): portion(), total(), get_dish_reader(), SqlMealRepository, MealLog, DishDraftRead, FoodRead, MealCreate (+18 more)

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.14
Nodes (16): AuthToken, BodySerializer, formDataBodySerializer, jsonBodySerializer, QuerySerializer, QuerySerializerOptions, QuerySerializerOptionsObject, urlSearchParamsBodySerializer (+8 more)

### Community 178 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 185 - "SqlAssistantRepository"
Cohesion: 0.09
Nodes (8): SqlAssistantRepository, ChatConversation, create_conversation(), delete_conversation(), get_conversation(), list_conversations(), _owned(), _quota()

### Community 186 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.13
Nodes (10): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API (+2 more)

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "upload_avatar"
Cohesion: 0.08
Nodes (12): _avatar(), delete_avatar(), _drop_photos(), forgot_password(), _mail_reset_code(), upload_avatar(), square(), CloudinaryImageStorage (+4 more)

### Community 191 - "make_icons.py"
Cohesion: 0.33
Nodes (4): Interface, leaf(), main(), tile()

### Community 192 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9, eslint-config-next@16.4.5, eslint, eslint-config-next

### Community 195 - "frontend/src/app/privacy"
Cohesion: 0.33
Nodes (6): frontend/src/app/privacy, Interface, Invariants, Overview, Side Effects, Verification

### Community 196 - "UUID"
Cohesion: 0.09
Nodes (5): Section, zone_of(), _entries(), _entry(), test_zone_of_section()

### Community 200 - "frontend/src/components/fridge"
Cohesion: 0.33
Nodes (5): frontend/src/components/fridge, Invariants, Overview, Side Effects, Verification

### Community 204 - "noise"
Cohesion: 0.40
Nodes (4): grain(), granite(), noise(), terrazzo()

### Community 205 - "dependencies"
Cohesion: 0.09
Nodes (22): dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0, next@16.4.5, next-intl@^4.15.1, postprocessing@^6.39.6, react@19.3.0 (+14 more)

### Community 214 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

### Community 215 - "generated/client.gen.ts"
Cohesion: 0.60
Nodes (4): createClientConfig(), fetchSignedIn(), renewSession(), CreateClientConfig

### Community 217 - "cabinets"
Cohesion: 0.33
Nodes (5): cabinets(), front_x(), front_z(), knob(), range_()

### Community 227 - "identity/EGM.md"
Cohesion: 0.11
Nodes (15): Identity, Overview, Subdirectories & Boundaries, Identity / Infrastructure, Interface, Invariants, Overview, Side Effects (+7 more)

### Community 229 - "Recognition / Domain"
Cohesion: 0.11
Nodes (15): Interface, Invariants, Overview, Recognition / Domain, Side Effects, Verification, Overview, Recognition (+7 more)

### Community 230 - "modules/EGM.md"
Cohesion: 0.12
Nodes (15): Core, Interface, Invariants, Overview, Side Effects, Verification, App (FastAPI entry point), Interface (+7 more)

### Community 231 - "Notification / Infrastructure"
Cohesion: 0.11
Nodes (15): Notification, Overview, Subdirectories & Boundaries, Interface, Invariants, Notification / Infrastructure, Overview, Side Effects (+7 more)

### Community 232 - "frontend/src/components/fridge"
Cohesion: 0.17
Nodes (9): frontend/src/components, Overview, Subdirectories & Boundaries, Verification, frontend/src/components/ui, Invariants, Overview, Side Effects (+1 more)

### Community 233 - "main.py"
Cohesion: 0.03
Nodes (42): BodyLimitMiddleware, counted(), max_body(), _refuse(), domain_error_handler(), _message(), payload_too_large_handler(), PayloadTooLarge (+34 more)

### Community 237 - "bake_lightmap"
Cohesion: 0.14
Nodes (7): bake_lightmap(), lightmap_uvs(), linear(), material(), meshes(), srgb(), texture()

### Community 238 - "Alembic (migration environment)"
Cohesion: 0.14
Nodes (12): Alembic (migration environment), Interface, Invariants, Overview, Side Effects, Verification, Alembic Versions, Interface (+4 more)

### Community 239 - "Recognition / Infrastructure / AI"
Cohesion: 0.14
Nodes (12): Interface, Invariants, Overview, Recognition / Infrastructure / AI, Side Effects, Verification, Interface, Invariants (+4 more)

### Community 240 - "Smart Food Guardian Blueprint"
Cohesion: 0.13
Nodes (12): Global Invariants, Global Side Effects, Local Interface & Invariants, Smart Food Guardian Blueprint, Subdirectories & System Boundaries, System Overview, System Verification, frontend/scripts (+4 more)

### Community 242 - "frontend/src/app"
Cohesion: 0.14
Nodes (9): frontend/src/app, Invariants, Overview, Side Effects, Verification, frontend/src, Overview, Subdirectories & Boundaries (+1 more)

### Community 243 - "postgres"
Cohesion: 0.15
Nodes (13): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+5 more)

### Community 245 - "caddy"
Cohesion: 0.25
Nodes (8): depends_on, environment, image, ports, restart, volumes, DOMAIN, caddy

### Community 246 - "frontend/src/lib/api"
Cohesion: 0.17
Nodes (10): frontend/src/lib/api, Interface, Invariants, Overview, Side Effects, Verification, frontend/src/lib, Overview (+2 more)

### Community 247 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, jobs, name, on, pull_request, push (+1 more)

### Community 252 - "with_usda"
Cohesion: 0.33
Nodes (4): same_food(), _words(), with_usda(), test_a_match_must_name_the_same_food()

### Community 255 - "Dish"
Cohesion: 0.09
Nodes (11): Unavailable, Dish, scaled(), meal_of(), _eaten(), test_ideas_and_saved(), dishes(), test_other_number_of_people() (+3 more)

### Community 259 - "frontend/src/app/version"
Cohesion: 0.25
Nodes (7): frontend/src/app/version, Interface, Invariants, Overview, Side Effects, Verification, GET()

### Community 260 - "frontend/src/components/canvas"
Cohesion: 0.17
Nodes (11): frontend/src/components/canvas, Interface, Invariants, Overview, Side Effects, Verification, Area, FoodModel (+3 more)

### Community 261 - "Advisory / Domain"
Cohesion: 0.29
Nodes (6): Advisory / Domain, Interface, Invariants, Overview, Side Effects, Verification

### Community 262 - "Identity / Domain"
Cohesion: 0.29
Nodes (6): Identity / Domain, Interface, Invariants, Overview, Side Effects, Verification

### Community 264 - "Advisory / Infrastructure"
Cohesion: 0.33
Nodes (6): Advisory / Infrastructure, Interface, Invariants, Overview, Side Effects, Verification

### Community 265 - "Identity / Application"
Cohesion: 0.33
Nodes (6): Identity / Application, Interface, Invariants, Overview, Side Effects, Verification

### Community 266 - "Inventory / Domain"
Cohesion: 0.33
Nodes (6): Interface, Invariants, Inventory / Domain, Overview, Side Effects, Verification

### Community 267 - "Inventory / Infrastructure"
Cohesion: 0.33
Nodes (6): Interface, Invariants, Inventory / Infrastructure, Overview, Side Effects, Verification

### Community 268 - "Recognition / Application"
Cohesion: 0.33
Nodes (6): Interface, Invariants, Overview, Recognition / Application, Side Effects, Verification

### Community 269 - "Deploy Smart Food Guardian lên VPS"
Cohesion: 0.25
Nodes (8): 1. Chuẩn bị trên máy bạn, 2. Cài đặt VPS (chỉ làm một lần), 3. Chạy script cài đặt, 4. Đưa file `.env` và model lên VPS, 5. Khai báo cho GitHub, 6. Deploy lần đầu, Deploy Smart Food Guardian lên VPS, Việc hằng ngày

### Community 270 - "env"
Cohesion: 0.22
Nodes (9): env, runs-on, services, AUTH_DEV_FALLBACK, DATABASE_URL, ENV, JWT_SECRET, UV_PYTHON (+1 more)

### Community 271 - "deploy"
Cohesion: 0.25
Nodes (8): if, needs, permissions, runs-on, deploy, permissions, contents, packages

### Community 272 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, env, image, options, ports, postgres

### Community 273 - "Scripts"
Cohesion: 0.17
Nodes (10): Backend, Overview, Subdirectories & Boundaries, Verification, Interface, Invariants, Overview, Scripts (+2 more)

### Community 274 - "deploy"
Cohesion: 0.25
Nodes (6): deploy, Interface, Invariants, Overview, Side Effects, Verification

### Community 275 - "frontend"
Cohesion: 0.33
Nodes (6): defaults, run, defaults, runs-on, frontend, working-directory

### Community 276 - "frontend"
Cohesion: 0.33
Nodes (6): frontend, Interface, Invariants, Overview, Side Effects, Verification

### Community 277 - "env"
Cohesion: 0.40
Nodes (5): HOST, SSH_KEY, TOKEN, USER, env

### Community 280 - "frontend/src/store"
Cohesion: 0.40
Nodes (5): frontend/src/store, Invariants, Overview, Side Effects, Verification

## Knowledge Gaps
- **54 isolated node(s):** `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge`, `Leaf Motif (freshness symbol)`, `Lime-on-Dark Brand Palette` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1692 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **157 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `SFG-Bento-3D-Studio-Mesh design system (v4.3)` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.323) - this node is a cross-community bridge._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.010552736694375472 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `SFG-Bento-3D-Studio-Mesh design system (v4.3)` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.323) - this node is a cross-community bridge._
- **Should `react-query.gen.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.00987627523334057 - nodes in this community are weakly interconnected._
- **Why does `frontend/scripts` connect `Smart Food Guardian Blueprint` to `make_icons.py`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Should `draco_wasm_wrapper.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06963645673323093 - nodes in this community are weakly interconnected._