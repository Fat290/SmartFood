# Graph Report - apps  (2026-12-13)

## Corpus Check
- 464 files · ~447,701 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 48 file(s) not represented in the graph (top: .glb 26, (none) 10, .blend 4)

## Summary
- 5189 nodes · 13865 edges · 301 communities (160 shown, 141 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 669 edges (avg confidence: 0.89)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `d82fec5a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- react-query.gen.ts
- draco_wasm_wrapper.js
- build_kitchen_scene.py
- sdk.gen.ts
- MealLog.tsx
- application/assistant.py
- plan_router.py
- Identity Use Cases
- advisory/interfaces/router.py
- onnx.py
- recognition/interfaces/router.py
- Food Safety Guardrail (Rule 4.1)
- cook.py
- React Best Practices Skill
- DetectedFood
- application/sessions.py
- sqlalchemy
- asyncio
- inventory/application/use_cases.py
- inventory/domain/rules.py
- core/gemini.py
- SqlEntryRepository
- CookIdeas.tsx
- recognition/application/use_cases.py
- WeekPanes.tsx
- fixtures/index.ts
- UUID
- API Body Serializers
- build_kitchen_scene_v2.py
- API Client Types
- test_sessions.py
- SqlAdvisoryRepository
- environment
- ideas_router.py
- seed_demo.py
- screens.test.tsx
- notification/interfaces/router.py
- application/shopping_ideas.py
- test_food_just_added_or_changed_is_told_at_once
- Assistant Guardrail (cited figures only, proposals not writes)
- API Client Runtime
- tiered.py
- FridgeFoods.tsx
- useFoodStore.ts
- theme.ts
- inventory/infrastructure/repository.py
- AGENTS
- shopping_router.py
- application/shopping.py
- tsconfig
- domain/assistant.py
- docker-compose
- AGENTS
- devDependencies
- Part
- UserAccount
- KitchenScene.tsx
- Analysis
- identity/interfaces/router.py
- AGENTS
- CLAUDE
- BarcodeLookup
- linear
- assistant_ai.py
- params.gen
- SettingsSheet.tsx
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- useFoodState
- AGENTS
- _gemini_with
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
- TieredVisionInference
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
- main.py
- file
- icon-192
- icon-maskable-512
- next
- apple-icon
- test_advisory_rules.py
- CLAUDE
- globe
- vercel
- window
- pyproject
- OverviewBento.tsx
- SqlAccountData
- test_plan.py
- test_delete_account.py
- gen_vapid.py
- meals_router.py
- Part
- bodySerializer.gen.ts
- fridge
- KitchenSheet.tsx
- get_current_user_id
- typing
- 2-Tier AI Architecture for Fresh Food
- bake_lightmap
- build_kitchen_scene_v3.py
- create_scan
- make_icons.py
- Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)
- env.py
- UUID
- d24a95d8b665_backfill_shopping_aisles.py
- Settings
- cook_ai.py
- exceptions.py
- clean_image
- Recognition bounded context (inference jobs, HITL correction)
- FridgeFoods.tsx
- FakeSmtp
- FakeReader
- linear
- generated/client.gen.ts
- cabinets
- identity/EGM.md
- KitchenAssistant.tsx
- Recognition / Domain
- modules/EGM.md
- Notification / Infrastructure
- frontend/src/components/fridge
- UUID
- dropped
- storage.py
- bake_lightmap
- Alembic (migration environment)
- Recognition / Infrastructure / AI
- Smart Food Guardian Blueprint
- b3
- frontend/src/app
- postgres
- frontend/scripts
- caddy
- frontend/src/lib/api
- ci.yml
- inventory/domain/repositories.py
- LiquidGlass.tsx
- PayloadTooLarge
- add_meal
- fooddata.py
- domain/shopping.py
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
2. `react` - 50 edges
3. `SqlEntryRepository` - 49 edges
4. `motionDuration()` - 45 edges
5. `useFoodStore()` - 44 edges
6. `delete_accounts()` - 43 edges
7. `NotFound` - 42 edges
8. `SqlAdvisoryRepository` - 42 edges
9. `createQueryKey()` - 41 edges
10. `Base` - 41 edges

## Surprising Connections (you probably didn't know these)
- `3. Gemini hỏng mà không ai biết, kể cả trong bảng đo` --references--> `TieredVisionInference`  [INFERRED]
  concepts_brief.md → backend/app/modules/recognition/infrastructure/ai/tiered.py
- `Overview` --references--> `useFoodStore()`  [INFERRED]
  frontend/src/components/ui/EGM.md → frontend/src/store/useFoodStore.ts
- `Interface` --references--> `Theme`  [INFERRED]
  frontend/src/lib/EGM.md → frontend/src/lib/theme.ts
- `Overview` --references--> `Privacy()`  [INFERRED]
  frontend/src/app/privacy/EGM.md → frontend/src/components/ui/Privacy.tsx
- `Invariants` --references--> `watchVersion()`  [INFERRED]
  frontend/src/app/version/EGM.md → frontend/src/lib/pwa.ts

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

## Communities (301 total, 141 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.02
Nodes (254): assistantCreateConversation(), assistantGetConversation(), authResetPassword(), householdsLeaveHousehold(), householdsReadHousehold(), householdsRegenerateInviteCode(), mealsMealDay(), shoppingUpdateItem() (+246 more)

### Community 1 - "react-query.gen.ts"
Cohesion: 0.01
Nodes (233): advisoryCalculatePredictions(), advisoryListNotifications(), advisoryMarkAllNotificationsRead(), advisoryStorageAdvice(), assistantDeleteConversation(), assistantListConversations(), authGoogleLogin(), authLogin() (+225 more)

### Community 2 - "draco_wasm_wrapper.js"
Cohesion: 0.07
Nodes (26): A(), B(), C(), D(), E(), f(), e(), G() (+18 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.10
Nodes (21): bin_(), board(), build(), cabinets(), corner_plant(), floor(), fridge(), grain() (+13 more)

### Community 4 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (169): client, advisoryGetCalendar(), advisoryMarkNotificationRead(), authForgotPassword(), authOptions(), cookArrange(), cookListCookIdeas(), cookListEaten() (+161 more)

### Community 5 - "MealLog.tsx"
Cohesion: 0.06
Nodes (62): metadata, NotFoundPage(), LiquidBackdrop(), paletteAt(), rgb(), RGB, STOPS, Count() (+54 more)

### Community 6 - "application/assistant.py"
Cohesion: 0.07
Nodes (18): answer(), AssistantModel, ChatStore, _clean(), Done, history_of(), NutritionSearch, profile_text() (+10 more)

### Community 7 - "plan_router.py"
Cohesion: 0.07
Nodes (30): publish(), InvalidInput, kitchen_of(), meal_of(), SqlPlanRepository, AiDishRequest, arrange(), ArrangedRead (+22 more)

### Community 8 - "Identity Use Cases"
Cohesion: 0.10
Nodes (24): Conflict, NotFound, delete_account(), _detach(), get_household(), get_me(), google_login(), join_household() (+16 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.10
Nodes (28): scale(), get_embedder(), calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read(), plan_week() (+20 more)

### Community 10 - "onnx.py"
Cohesion: 0.09
Nodes (14): candidates(), choose(), decode(), letterbox(), merge_views(), nms(), OnnxClassifier, probabilities() (+6 more)

### Community 11 - "recognition/interfaces/router.py"
Cohesion: 0.23
Nodes (9): _run(), BoxRead, ConfirmItem, ConfirmRequest, ConfirmResponse, OpinionRead, ScanItemRead, ScanRead (+1 more)

### Community 12 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.18
Nodes (6): freshness_routing.json (7 routed classes), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 13 - "cook.py"
Cohesion: 0.23
Nodes (11): _best_first(), _fits(), _match(), plan_week(), _plannable(), Recipe, suggest(), Suggestion (+3 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "DetectedFood"
Cohesion: 0.07
Nodes (13): analyse(), DetectedFood, FreshnessClassifier, ObjectDetector, VisionInference, is_correction(), needs_confirmation(), get_inference() (+5 more)

### Community 17 - "application/sessions.py"
Cohesion: 0.10
Nodes (16): Unauthorized, create_access_token(), hash_password(), read_access_token(), verify_password(), end_session(), _expiry(), _hash() (+8 more)

### Community 18 - "sqlalchemy"
Cohesion: 0.05
Nodes (19): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade() (+11 more)

### Community 19 - "asyncio"
Cohesion: 0.05
Nodes (21): stream(), GeminiEmbedder, download(), main(), embed_with_retry(), Chats, NoStock, Recorder (+13 more)

### Community 20 - "inventory/application/use_cases.py"
Cohesion: 0.10
Nodes (19): _check_section(), create_entry(), delete_entry(), history(), list_entries(), list_storage(), NewEntry, _owned_entry() (+11 more)

### Community 21 - "inventory/domain/rules.py"
Cohesion: 0.14
Nodes (11): advice(), days_left(), freshness_score(), is_expiring_soon(), take(), urgency_key(), entry(), test_expiring_soon_window() (+3 more)

### Community 22 - "core/gemini.py"
Cohesion: 0.08
Nodes (14): ask_json(), _chain(), client(), is_overloaded(), is_rate_limited(), shrink(), GeminiIdeaWriter, DishGuess (+6 more)

### Community 23 - "SqlEntryRepository"
Cohesion: 0.08
Nodes (18): remind_now(), SqlStorageRepository, consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history(), entry_read() (+10 more)

### Community 24 - "CookIdeas.tsx"
Cohesion: 0.09
Nodes (33): Interface, icons, manifest(), HomePage(), KitchenCanvas, CookDone(), CookIdeas(), DishArt() (+25 more)

### Community 25 - "recognition/application/use_cases.py"
Cohesion: 0.12
Nodes (12): confirm_scan(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), ReviewedItem, Scan (+4 more)

### Community 26 - "WeekPanes.tsx"
Cohesion: 0.06
Nodes (93): Day(), DOT, ExpiryCalendar(), Gone(), Key(), NOTHING, ACT_KIND, ActionCard() (+85 more)

### Community 27 - "fixtures/index.ts"
Cohesion: 0.05
Nodes (8): cookDish, cookIdeas, cookPlan, dishDraft, eaten, FIXTURE_DAY, salt, writeRoutes()

### Community 28 - "UUID"
Cohesion: 0.12
Nodes (8): add_item(), clear_bought(), delete_item(), _item(), list_items(), update_item(), ShoppingItem, ShoppingRepository

### Community 29 - "API Body Serializers"
Cohesion: 0.20
Nodes (18): createQuerySerializer(), ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode(), separatorObjectExplode(), serializeArrayParam() (+10 more)

### Community 30 - "build_kitchen_scene_v2.py"
Cohesion: 0.10
Nodes (26): bin_(), board(), bottle(), broccoli(), build(), cabinets(), can(), carton() (+18 more)

### Community 32 - "API Client Types"
Cohesion: 0.17
Nodes (19): BuildUrlFn, Client, ClientOptions, Config, CreateClientConfig, MethodFn, OmitKeys, Options (+11 more)

### Community 33 - "test_sessions.py"
Cohesion: 0.10
Nodes (21): available(), configured(), send_reset_code(), AuthSession, PasswordReset, age(), browser(), email() (+13 more)

### Community 34 - "SqlAdvisoryRepository"
Cohesion: 0.08
Nodes (6): SqlAdvisoryRepository, main(), client(), events(), FakeAssistant, test_shelf_life_calendar_reminders_recipes_assistant()

### Community 35 - "environment"
Cohesion: 0.12
Nodes (17): depends_on, env_file, environment, image, restart, volumes, postgres, AUTH_DEV_FALLBACK (+9 more)

### Community 36 - "ideas_router.py"
Cohesion: 0.11
Nodes (13): get_idea_writer(), IdeaGuess, IdeaList, add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead (+5 more)

### Community 37 - "seed_demo.py"
Cohesion: 0.14
Nodes (9): main(), report(), seed(), accounts(), at(), main(), stock(), through_api() (+1 more)

### Community 38 - "screens.test.tsx"
Cohesion: 0.05
Nodes (62): Providers(), registered, requestId, responseId, photo(), recheck(), AuthGate(), Errors (+54 more)

### Community 39 - "notification/interfaces/router.py"
Cohesion: 0.10
Nodes (9): enabled(), SqlPushSubscriptions, push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe() (+1 more)

### Community 40 - "application/shopping_ideas.py"
Cohesion: 0.12
Nodes (11): add_idea(), ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), clean(), context_text(), Idea (+3 more)

### Community 41 - "test_food_just_added_or_changed_is_told_at_once"
Cohesion: 0.18
Nodes (3): pushed(), test_food_just_added_or_changed_is_told_at_once(), test_push_subscriptions_and_reminders()

### Community 42 - "Assistant Guardrail (cited figures only, proposals not writes)"
Cohesion: 0.31
Nodes (6): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY)

### Community 43 - "API Client Runtime"
Cohesion: 0.17
Nodes (20): createClient(), ReqInit, buildUrl(), checkForExistence(), createConfig(), createInterceptors(), defaultHeaders, defaultQuerySerializer (+12 more)

### Community 44 - "tiered.py"
Cohesion: 0.13
Nodes (13): Opinion, _box(), GeminiVisionInference, _probability(), to_detections(), CheckedItem, CrossCheck, GeminiItem (+5 more)

### Community 45 - "FridgeFoods.tsx"
Cohesion: 0.40
Nodes (8): kitchenParts(), Part, partName(), partOf(), pieceOf(), STANDS_FOR, room(), three

### Community 46 - "useFoodStore.ts"
Cohesion: 0.05
Nodes (100): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), itemsIn(), sectionForZone(), sectionOf() (+92 more)

### Community 47 - "theme.ts"
Cohesion: 0.14
Nodes (19): doto, metadata, RootLayout(), sans, viewport, applyTheme(), BAR, currentTheme() (+11 more)

### Community 48 - "inventory/infrastructure/repository.py"
Cohesion: 0.08
Nodes (24): Base, created_at(), one_of(), UUIDPk, Household, User, BarcodeProduct, FoodCategory (+16 more)

### Community 50 - "shopping_router.py"
Cohesion: 0.08
Nodes (16): _shopping(), SqlShoppingRepository, ShoppingItemRead, add_item(), _cell(), delete_item(), item_read(), kitchen_activity() (+8 more)

### Community 51 - "application/shopping.py"
Cohesion: 0.08
Nodes (19): activity(), suggestions(), waste_report(), Activity, CategoryOutcome, Finished, MemberActivity, MemberOutcome (+11 more)

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.16
Nodes (12): check_reply(), _keeps(), _kinds(), plain_history(), Reply, visible_so_far(), test_a_list_that_lost_every_figure_loses_its_intro_and_says_why(), test_citations_are_renumbered_and_unknown_ones_dropped() (+4 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "devDependencies"
Cohesion: 0.04
Nodes (67): eslintConfig, CSP, nextConfig, SECURITY_HEADERS, dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0 (+59 more)

### Community 59 - "UserAccount"
Cohesion: 0.12
Nodes (7): Household, Member, new_invite_code(), SqlHouseholdRepository, SqlUserRepository, _to_entity(), test_google_taking_over_an_account_signs_out_its_devices()

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.06
Nodes (46): Action, actionOf(), aim, BAKED_LIGHT, CameraRig(), ExploreControls(), flat, foodOf() (+38 more)

### Community 61 - "Analysis"
Cohesion: 0.12
Nodes (16): 1. Nghiêm trọng nhất: phép đo ở bước 1 không trả lời được câu hỏi ở bước 4, 2. Bước 2 sửa tên món nhưng chưa sửa phần ảnh được chấm, 3. Gemini hỏng mà không ai biết, kể cả trong bảng đo, 4. Số liệu cũ không mô tả app hôm nay, 5. 30-40 ảnh chỉ đủ thấy chênh lệch lớn, 6. Buổi demo có vài chỗ dễ vấp dù mô hình chạy đúng, 7. Kế hoạch chưa nhắc tới việc bắt buộc: báo cáo, Alternatives Weighed (+8 more)

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.07
Nodes (40): delete_me(), _drop_photos(), google_login(), _household(), join_household(), leave_household(), login(), logout() (+32 more)

### Community 64 - "CLAUDE"
Cohesion: 0.16
Nodes (6): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Desktop layout (rail, top pill nav, 3D studio split), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums), create-next-app boilerplate README

### Community 65 - "BarcodeLookup"
Cohesion: 0.08
Nodes (11): barcode(), BarcodeLookup, valid_gtin(), BarcodeCache, SqlBarcodeCache, lookup_barcode(), test_ai_ideas_once_a_day_then_added_or_dismissed(), ideas() (+3 more)

### Community 66 - "linear"
Cohesion: 0.15
Nodes (8): checker(), gingham(), grain(), granite(), linear(), noise(), stripes(), wood()

### Community 67 - "assistant_ai.py"
Cohesion: 0.08
Nodes (8): get_assistant(), LangChainAssistant, _messages(), State, system_prompt(), _text(), _tool(), run()

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "SettingsSheet.tsx"
Cohesion: 0.09
Nodes (47): @tanstack/react-query@^5.108.0, DeleteAccount(), InstallApp(), Change, bodyOf(), keyBytes(), pushSubscribe(), PushToggle() (+39 more)

### Community 70 - "AGENTS"
Cohesion: 0.20
Nodes (3): 6. Rendering Performance (MEDIUM), next/script, SVGO

### Community 71 - "AGENTS"
Cohesion: 0.25
Nodes (3): better-all library, 1. Eliminating Waterfalls (CRITICAL), React Suspense

### Community 73 - "bake_lightmap"
Cohesion: 0.17
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 74 - "useFoodState"
Cohesion: 0.14
Nodes (14): catalogListItems(), inventoryConsumeEntry(), inventoryCreateEntry(), inventoryDeleteEntry(), inventoryDiscardEntry(), inventoryUpdateEntry(), catalogListItemsOptions(), catalogListItemsQueryKey() (+6 more)

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 76 - "_gemini_with"
Cohesion: 0.38
Nodes (4): _gemini_with(), _Overloaded, _RateLimited, test_gemini_retries_only_when_overloaded()

### Community 77 - "rag.py"
Cohesion: 0.09
Nodes (6): kitchen_line(), Source, FoodKeeperRetriever, test_kitchen_lines(), test_semantic_fallback_needs_a_close_foodkeeper_chunk(), search()

### Community 78 - "AppShell.tsx"
Cohesion: 0.08
Nodes (53): ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton(), MealsPanel() (+45 more)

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
Cohesion: 0.10
Nodes (19): AdvisoryRepository, calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read(), mark_read() (+11 more)

### Community 84 - "SFG Setup & Run Guide"
Cohesion: 0.22
Nodes (6): backend/Dockerfile (API image, no .env baked in), pnpm gen:api (OpenAPI -> TypeScript client), PostgreSQL dev DB via docker-compose (pgvector/pgvector:pg16), scripts.seed_data (demo account, 23-item catalog, 9 recipes), SFG Setup & Run Guide, Common errors & troubleshooting

### Community 85 - "with"
Cohesion: 0.10
Nodes (23): steps, steps, steps, id, name, run, uses, with (+15 more)

### Community 87 - "queryKeySerializer.gen"
Cohesion: 0.48
Nodes (6): isPlainObject(), JsonValue, queryKeyJsonReplacer(), serializeQueryKeyValue(), serializeSearchParams(), stringifyToJsonValue()

### Community 90 - "Inventory / Application"
Cohesion: 0.10
Nodes (15): Interface, Invariants, Inventory / Application, Overview, Side Effects, Verification, Inventory, Overview (+7 more)

### Community 91 - "foodModels.ts"
Cohesion: 0.11
Nodes (18): Interface, Area, areasOf(), BY_CATEGORY, CRISPERS, DOOR_BINS, FOOD_MODELS, FoodModel (+10 more)

### Community 92 - "TieredVisionInference"
Cohesion: 0.12
Nodes (12): Box, OnnxItem, TieredVisionInference, _answer(), _check(), test_a_failed_cross_check_keeps_only_the_surer_boxes(), test_a_hanging_cross_check_is_asked_again(), cross_check() (+4 more)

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
Nodes (24): Unavailable, get_cook_writer(), _dish(), ingredient_json(), ingredients_of(), SqlCookRepository, CookIdea, ask_ai() (+16 more)

### Community 103 - "badge-96"
Cohesion: 0.67
Nodes (3): Notification Badge Icon (96px white leaf), Leaf Motif (fresh food symbol), PWA Push Notification Badge

### Community 104 - "icon-512"
Cohesion: 0.67
Nodes (3): SFG PWA App Icon 512px (lime leaf on dark rounded square), Leaf Motif (freshness symbol), Lime-on-Dark Brand Palette

### Community 105 - "SqlSessionRepository"
Cohesion: 0.12
Nodes (5): ResetCode, Session, SqlSessionRepository, forgot_password(), _mail_reset_code()

### Community 113 - "main.py"
Cohesion: 0.07
Nodes (9): BodyLimitMiddleware, RateLimitMiddleware, health(), lifespan(), operation_id(), meals_of_food(), raise_reminders(), start() (+1 more)

### Community 131 - "test_advisory_rules.py"
Cohesion: 0.10
Nodes (22): Ingredient, _plain(), predict(), StorageWindow, suggest_zone(), to_days(), _vi_target(), zone_advice() (+14 more)

### Community 148 - "OverviewBento.tsx"
Cohesion: 0.18
Nodes (18): HealthCard(), Interface, band(), BANDS, CardHead(), ConsumptionChart(), DOT, flow() (+10 more)

### Community 151 - "test_plan.py"
Cohesion: 0.08
Nodes (29): check(), Checked, clean(), harmful(), Kitchen, stock_key(), usable(), empty_slots() (+21 more)

### Community 157 - "test_delete_account.py"
Cohesion: 0.10
Nodes (23): MealLog, GoogleIdentity, delete_accounts(), _delete(), _id(), test_alone_everything_goes(), test_shared_kitchen_keeps_its_food(), test_the_shared_demo_account_cannot_be_deleted() (+15 more)

### Community 171 - "meals_router.py"
Cohesion: 0.05
Nodes (26): TooManyRequests, Limit, SqlMealRepository, DishDraftRead, DraftIngredientRead, FoodRead, MealCreate, MealDayRead (+18 more)

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.14
Nodes (16): AuthToken, BodySerializer, formDataBodySerializer, jsonBodySerializer, QuerySerializer, QuerySerializerOptions, QuerySerializerOptionsObject, urlSearchParamsBodySerializer (+8 more)

### Community 178 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 179 - "KitchenSheet.tsx"
Cohesion: 0.19
Nodes (16): Feed(), KIND, Kitchen(), KitchenSheet(), fill(), FILLS, initials(), Who() (+8 more)

### Community 185 - "typing"
Cohesion: 0.04
Nodes (29): get_session(), SqlAssistantRepository, _words(), ChatConversation, ChatMessage, ChatSummary, FoodKnowledgeChunk, NutritionFood (+21 more)

### Community 186 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.24
Nodes (6): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "create_scan"
Cohesion: 0.19
Nodes (4): create_scan(), get_scan(), list_scans(), _read()

### Community 191 - "make_icons.py"
Cohesion: 0.33
Nodes (4): Interface, leaf(), main(), tile()

### Community 192 - "Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)"
Cohesion: 0.29
Nodes (5): Identity bounded context (OAuth2/JWT, Google login, Household, consent), Inventory bounded context (zones, urgency sort, outcome logging), Notification bounded context (Web Push VAPID, Email reminders), Backend Tech Standards (Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 async), Alembic migration workflow

### Community 195 - "env.py"
Cohesion: 0.22
Nodes (4): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online()

### Community 196 - "UUID"
Cohesion: 0.10
Nodes (6): Section, zone_of(), _entries(), _entry(), SqlEntryRepository, test_zone_of_section()

### Community 201 - "cook_ai.py"
Cohesion: 0.33
Nodes (4): DishGuess, DishList, IngredientGuess, kitchen_text()

### Community 202 - "exceptions.py"
Cohesion: 0.13
Nodes (7): domain_error_handler(), DomainError, Forbidden, _message(), payload_too_large_handler(), validation_error_handler(), verify_token()

### Community 203 - "clean_image"
Cohesion: 0.25
Nodes (7): clean_image(), crop(), test_crop_is_the_padded_box(), test_photos_are_resized_to_1920(), test_clean_image_drops_exif_and_applies_rotation(), test_clean_image_refuses_non_images(), test_clean_image_refuses_pixel_bombs()

### Community 204 - "Recognition bounded context (inference jobs, HITL correction)"
Cohesion: 0.22
Nodes (4): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys), Anti-overload limits (daily scan/chat quotas, per-IP rate limits, inference concurrency)

### Community 205 - "FridgeFoods.tsx"
Cohesion: 0.25
Nodes (8): @react-three/drei@^10.7.9, @react-three/fiber@^9.8.2, Slot, DRACO, Food(), FridgeFoods(), @react-three/drei, @react-three/fiber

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

### Community 228 - "KitchenAssistant.tsx"
Cohesion: 0.20
Nodes (21): Action(), run(), KitchenAssistant(), select(), send(), Pending, readActive(), Reply() (+13 more)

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
Cohesion: 0.11
Nodes (14): frontend/src/components, Overview, Subdirectories & Boundaries, Verification, frontend/src/components/fridge, Invariants, Overview, Side Effects (+6 more)

### Community 233 - "UUID"
Cohesion: 0.04
Nodes (31): max_body(), digest(), Due, due(), with_meal(), category_from_tags(), lookup(), _keep_crops() (+23 more)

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
Cohesion: 0.14
Nodes (11): Backend, Overview, Subdirectories & Boundaries, Verification, Global Invariants, Global Side Effects, Local Interface & Invariants, Smart Food Guardian Blueprint (+3 more)

### Community 242 - "frontend/src/app"
Cohesion: 0.14
Nodes (11): frontend/src/app, Invariants, Overview, Side Effects, Verification, frontend/src/app/privacy, Interface, Invariants (+3 more)

### Community 243 - "postgres"
Cohesion: 0.15
Nodes (13): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+5 more)

### Community 244 - "frontend/scripts"
Cohesion: 0.15
Nodes (9): frontend/scripts, Invariants, Overview, Side Effects, Verification, frontend/src, Overview, Subdirectories & Boundaries (+1 more)

### Community 245 - "caddy"
Cohesion: 0.17
Nodes (12): depends_on, environment, image, ports, restart, volumes, DOMAIN, image (+4 more)

### Community 246 - "frontend/src/lib/api"
Cohesion: 0.17
Nodes (10): frontend/src/lib/api, Interface, Invariants, Overview, Side Effects, Verification, frontend/src/lib, Overview (+2 more)

### Community 247 - "ci.yml"
Cohesion: 0.22
Nodes (8): concurrency, cancel-in-progress, group, name, on, pull_request, push, workflow_dispatch

### Community 248 - "inventory/domain/repositories.py"
Cohesion: 0.15
Nodes (8): list_catalog_items(), list_categories(), CatalogItem, Category, CatalogRepository, SqlCatalogRepository, _match(), test_scanned_names_find_their_catalogue_food()

### Community 249 - "LiquidGlass.tsx"
Cohesion: 0.29
Nodes (9): big, Box, CHANNELS, displacementMap(), keyOf(), LiquidGlass(), maps, skip() (+1 more)

### Community 250 - "PayloadTooLarge"
Cohesion: 0.21
Nodes (4): counted(), _refuse(), PayloadTooLarge, bucket()

### Community 252 - "add_meal"
Cohesion: 0.15
Nodes (8): portion(), same_food(), streak(), total(), _words(), test_a_match_must_name_the_same_food(), test_portion_and_total_come_from_usda_per_100g(), test_streak_counts_days_in_a_row_up_to_today()

### Community 253 - "fooddata.py"
Cohesion: 0.23
Nodes (5): nutrients_of(), parse(), read(), main(), test_fooddata_parser_keeps_known_nutrients_per_100_g()

### Community 254 - "domain/shopping.py"
Cohesion: 0.31
Nodes (5): _base(), converted(), merged(), test_amounts_convert_only_within_their_kind(), test_merged_sums_units_that_convert()

### Community 255 - "Dish"
Cohesion: 0.09
Nodes (12): CookIngredient, Dish, GeminiCookWriter, _coming(), menu_of(), _eaten(), dish(), test_ideas_and_saved() (+4 more)

### Community 259 - "frontend/src/app/version"
Cohesion: 0.25
Nodes (7): frontend/src/app/version, Interface, Invariants, Overview, Side Effects, Verification, GET()

### Community 260 - "frontend/src/components/canvas"
Cohesion: 0.25
Nodes (7): frontend/src/components/canvas, Invariants, Overview, Side Effects, Verification, Grade(), NoNegative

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
Cohesion: 0.13
Nodes (12): 1. Chuẩn bị trên máy bạn, 2. Cài đặt VPS (chỉ làm một lần), 3. Chạy script cài đặt, 4. Đưa file `.env` và model lên VPS, 5. Khai báo cho GitHub, 6. Deploy lần đầu, Deploy Smart Food Guardian lên VPS, Việc hằng ngày (+4 more)

### Community 270 - "env"
Cohesion: 0.33
Nodes (6): env, AUTH_DEV_FALLBACK, DATABASE_URL, ENV, JWT_SECRET, UV_PYTHON

### Community 271 - "deploy"
Cohesion: 0.25
Nodes (8): if, needs, permissions, runs-on, deploy, permissions, contents, packages

### Community 272 - "postgres"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, env, image, options, ports, postgres

### Community 273 - "Scripts"
Cohesion: 0.33
Nodes (6): Interface, Invariants, Overview, Scripts, Side Effects, Verification

### Community 274 - "deploy"
Cohesion: 0.33
Nodes (6): deploy, Interface, Invariants, Overview, Side Effects, Verification

### Community 275 - "frontend"
Cohesion: 0.22
Nodes (10): defaults, runs-on, services, run, defaults, runs-on, jobs, backend (+2 more)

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1655 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **141 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `CLAUDE` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.328) - this node is a cross-community bridge._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.01528799019607843 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `CLAUDE` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.324) - this node is a cross-community bridge._
- **Should `react-query.gen.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.011298191555702285 - nodes in this community are weakly interconnected._
- **Why does `frontend/scripts` connect `frontend/scripts` to `make_icons.py`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Should `draco_wasm_wrapper.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06963645673323093 - nodes in this community are weakly interconnected._