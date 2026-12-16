# Graph Report - apps  (2026-12-16)

## Corpus Check
- 475 files · ~472,427 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 48 file(s) not represented in the graph (top: .glb 26, (none) 10, .blend 4)

## Summary
- 5532 nodes · 15047 edges · 320 communities (159 shown, 161 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 826 edges (avg confidence: 0.89)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `eeec94ee`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- react-query.gen.ts
- draco_wasm_wrapper.js
- build_kitchen_scene.py
- Interface
- MealLog.tsx
- SettingsSheet.tsx
- plan_router.py
- Identity Use Cases
- advisory/interfaces/router.py
- AdvisoryRepository
- SessionDep
- SqlCatalogRepository
- inventory/interfaces/router.py
- recognition/interfaces/router.py
- React Best Practices Skill
- sqlalchemy
- application/sessions.py
- SqlMealRepository
- Recorder
- inventory/application/use_cases.py
- KitchenSheet.tsx
- meal_ai.py
- application/shopping.py
- ideas_router.py
- SqlEntryRepository
- WeekPanes.tsx
- scheduler.py
- SqlAccountData
- API Body Serializers
- build_kitchen_scene_v2.py
- API Client Types
- test_sessions.py
- ideas_router.py
- environment
- IdentityRepository
- Dish
- fixtures/index.ts
- notification/interfaces/router.py
- sdk.gen.ts
- fooddata.py
- cook_router.py
- API Client Runtime
- recognition/application/use_cases.py
- seed_demo.py
- useFoodStore.ts
- AIScanner.tsx
- inventory/infrastructure/repository.py
- AGENTS
- kitchen_of
- application/shopping.py
- tsconfig
- application/assistant.py
- docker-compose
- AGENTS
- devDependencies
- Part
- SqlUserRepository
- KitchenScene.tsx
- Analysis
- identity/interfaces/router.py
- AGENTS
- SFG-Bento-3D-Studio-Mesh design system (v4.3)
- cook.py
- linear
- assistant_ai.py
- params.gen
- freshness.py
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- dependencies
- AGENTS
- useFoodState
- inventory/interfaces/schemas.py
- AppShell.tsx
- scripts
- AGENTS
- server-cache-lru
- providers.tsx
- test_advisory_rules.py
- SFG Setup & Run Guide
- with
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- Inventory / Application
- foodModels.ts
- frontend/src/app
- pnpm-workspace
- SqlShoppingRepository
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
- delete_accounts
- KitchenAssistant.tsx
- file
- icon-192
- icon-maskable-512
- next
- apple-icon
- deploy
- ShoppingList.tsx
- CLAUDE
- globe
- vercel
- window
- pyproject
- Food Safety Guardrail (Rule 4.1)
- FakeReader
- plan_repository.py
- test_vision.py
- send_message
- Assistant Guardrail (cited figures only, proposals not writes)
- gen_vapid.py
- frontend/src/app/version
- Part
- Alembic Versions
- bodySerializer.gen.ts
- Smart Food Guardian — Tóm tắt hệ thống
- SqlCatalogRepository
- get_current_user_id
- assistant_router.py
- 2-Tier AI Architecture for Fresh Food
- bake_lightmap
- build_kitchen_scene_v3.py
- frontend
- make_icons.py
- Cited
- FridgeFoods.tsx
- inventory/domain/rules.py
- d24a95d8b665_backfill_shopping_aisles.py
- Settings
- Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)
- domain/assistant.py
- SqlAdvisoryRepository
- generated/client.gen.ts
- shelf_life.py
- FakeSmtp
- mails
- src/EGM.md
- ai/gemini.py
- identity/EGM.md
- Recognition bounded context (inference jobs, HITL correction)
- Recognition / Domain
- modules/EGM.md
- Notification / Infrastructure
- frontend/src/components/fridge
- fridge
- dropped
- test_profile.py
- frontend
- bake_lightmap
- foodkeeper_retriever.py
- Recognition / Infrastructure / AI
- Smart Food Guardian Blueprint
- b3
- DetectedFood
- postgres
- asyncio
- caddy
- frontend/src/lib/api
- ci.yml
- linear
- setup.ts
- assistant_schemas.py
- NotificationsSheet.tsx
- Advisory / Domain
- Identity / Domain
- Advisory / Infrastructure
- Identity / Application
- Inventory / Domain
- Inventory / Infrastructure
- Recognition / Application
- Deploy Smart Food Guardian lên VPS
- postgres
- Scripts
- deploy
- frontend
- env
- setup_vps.sh
- KitchenModel
- StorageRepository
- BarcodeLookup
- .__call__
- Chats
- Alembic (migration environment)
- test_semantic_fallback_needs_a_close_foodkeeper_chunk
- _FakeSession
- health
- cabinets
- FakeClassifier

## God Nodes (most connected - your core abstractions)
1. `useSceneStore` - 58 edges
2. `react` - 53 edges
3. `SqlEntryRepository` - 50 edges
4. `delete_accounts()` - 47 edges
5. `motionDuration()` - 47 edges
6. `InvalidInput` - 45 edges
7. `NotFound` - 45 edges
8. `sign_up()` - 45 edges
9. `createQueryKey()` - 45 edges
10. `Base` - 44 edges

## Surprising Connections (you probably didn't know these)
- `2. Kiến trúc hệ thống` --references--> `Notification`  [INFERRED]
  SYSTEM_SUMMARY.md → backend/app/modules/notification/infrastructure/models.py
- `Overview` --references--> `useFoodStore()`  [INFERRED]
  frontend/src/components/ui/EGM.md → frontend/src/store/useFoodStore.ts
- `Overview` --references--> `useFoodStore()`  [INFERRED]
  frontend/src/store/EGM.md → frontend/src/store/useFoodStore.ts
- `Side Effects` --references--> `useFoodStore()`  [INFERRED]
  frontend/src/store/EGM.md → frontend/src/store/useFoodStore.ts
- `Side Effects` --references--> `glassMoving()`  [INFERRED]
  frontend/src/components/canvas/EGM.md → frontend/src/lib/LiquidGlass.tsx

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

## Communities (320 total, 161 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.01
Nodes (286): cookMealCooked(), householdsJoinHousehold(), householdsLeaveHousehold(), householdsRegenerateInviteCode(), mealsCreateMeal(), mealsMealDay(), notificationsPushStatus(), usersReadBody() (+278 more)

### Community 1 - "react-query.gen.ts"
Cohesion: 0.01
Nodes (287): UsedUp(), client, advisoryGetCalendar(), advisoryListNotifications(), assistantCreateConversation(), assistantDeleteConversation(), assistantListConversations(), authChangePassword() (+279 more)

### Community 2 - "draco_wasm_wrapper.js"
Cohesion: 0.07
Nodes (26): A(), B(), C(), D(), E(), f(), e(), G() (+18 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.10
Nodes (21): bin_(), board(), build(), cabinets(), corner_plant(), floor(), fridge(), grain() (+13 more)

### Community 4 - "Interface"
Cohesion: 0.16
Nodes (22): InstallApp(), InstallCard(), wasHidden(), bodyOf(), keyBytes(), pushSubscribe(), PushToggle(), sameKey() (+14 more)

### Community 5 - "MealLog.tsx"
Cohesion: 0.06
Nodes (71): metadata, NotFoundPage(), LiquidBackdrop(), paletteAt(), rgb(), RGB, STOPS, Count() (+63 more)

### Community 6 - "SettingsSheet.tsx"
Cohesion: 0.06
Nodes (77): responseId, Field(), FieldErrors, FieldProps, NEW_PASSWORD, useFieldErrors(), Action(), run() (+69 more)

### Community 7 - "plan_router.py"
Cohesion: 0.08
Nodes (30): InvalidInput, SqlPlanRepository, CookIngredientRead, ingredient_read(), MealIngredientIn, AiDishRequest, arrange(), ArrangedRead (+22 more)

### Community 8 - "Identity Use Cases"
Cohesion: 0.09
Nodes (26): Conflict, DomainError, NotFound, delete_account(), _detach(), get_household(), get_me(), join_household() (+18 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.09
Nodes (29): scale(), get_embedder(), records(), calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read() (+21 more)

### Community 10 - "AdvisoryRepository"
Cohesion: 0.09
Nodes (22): AdvisoryRepository, calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read(), mark_read() (+14 more)

### Community 11 - "SessionDep"
Cohesion: 0.06
Nodes (32): publish(), change_password(), delete_avatar(), delete_me(), end_session(), forgot_password(), google_login(), _household() (+24 more)

### Community 12 - "SqlCatalogRepository"
Cohesion: 0.42
Nodes (5): list_catalog_items(), list_categories(), CatalogItem, Category, CatalogRepository

### Community 13 - "inventory/interfaces/router.py"
Cohesion: 0.10
Nodes (17): remind_now(), consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history(), entry_read(), get_summary() (+9 more)

### Community 14 - "recognition/interfaces/router.py"
Cohesion: 0.16
Nodes (16): check_freshness(), create_scan(), list_freshness_foods(), _photo(), _read(), BoxRead, ConfirmItem, ConfirmRequest (+8 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "sqlalchemy"
Cohesion: 0.05
Nodes (22): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade() (+14 more)

### Community 17 - "application/sessions.py"
Cohesion: 0.07
Nodes (22): hash_password(), verify_password(), change_password(), current_id(), end_device(), end_session(), _expiry(), _hash() (+14 more)

### Community 18 - "SqlMealRepository"
Cohesion: 0.06
Nodes (16): portion(), streak(), total(), SqlMealRepository, MealLog, add_meal(), create_meal(), delete_meal() (+8 more)

### Community 19 - "Recorder"
Cohesion: 0.10
Nodes (10): NoStock, Recorder, Talker, test_agent_runs_tools_and_answers_after_the_last_round(), call(), go(), go(), go() (+2 more)

### Community 20 - "inventory/application/use_cases.py"
Cohesion: 0.13
Nodes (16): _check_section(), create_entry(), delete_entry(), history(), list_entries(), NewEntry, _owned_entry(), record_outcome() (+8 more)

### Community 21 - "KitchenSheet.tsx"
Cohesion: 0.12
Nodes (27): ProfileButton(), DeleteAccount(), Feed(), KIND, Kitchen(), KitchenSheet(), Change, KitchenSync() (+19 more)

### Community 22 - "meal_ai.py"
Cohesion: 0.12
Nodes (8): ask_json(), client(), shrink(), DishGuess, DishIngredient, GeminiDishReader, get_dish_reader(), test_gemini_gets_a_small_photo()

### Community 23 - "application/shopping.py"
Cohesion: 0.08
Nodes (19): activity(), suggestions(), waste_report(), Activity, CategoryOutcome, Finished, MemberActivity, MemberOutcome (+11 more)

### Community 24 - "ideas_router.py"
Cohesion: 0.11
Nodes (12): add_idea(), ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), clean(), context_text(), Idea (+4 more)

### Community 25 - "SqlEntryRepository"
Cohesion: 0.08
Nodes (4): ShoppingItem, _entry(), _shopping(), SqlEntryRepository

### Community 26 - "WeekPanes.tsx"
Cohesion: 0.05
Nodes (112): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), PEOPLE, round2(), SaveButton() (+104 more)

### Community 27 - "scheduler.py"
Cohesion: 0.11
Nodes (12): lifespan(), digest(), Due, due(), with_meal(), start(), WebPushSender, test_notifications_are_hard_coded_by_state() (+4 more)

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
Cohesion: 0.06
Nodes (37): Unauthorized, GoogleIdentity, ResetCode, verify_token(), available(), configured(), send(), AuthSession (+29 more)

### Community 34 - "ideas_router.py"
Cohesion: 0.09
Nodes (14): GeminiIdeaWriter, get_idea_writer(), IdeaGuess, IdeaList, add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd (+6 more)

### Community 35 - "environment"
Cohesion: 0.12
Nodes (17): depends_on, env_file, environment, image, restart, volumes, postgres, AUTH_DEV_FALLBACK (+9 more)

### Community 36 - "IdentityRepository"
Cohesion: 0.10
Nodes (11): Forbidden, EmailNotVerified, google_login(), link_google(), login(), remove_method(), start_signup(), Identity (+3 more)

### Community 37 - "Dish"
Cohesion: 0.10
Nodes (15): CookIngredient, Dish, scaled(), DishGuess, DishList, GeminiCookWriter, IngredientGuess, kitchen_text() (+7 more)

### Community 38 - "fixtures/index.ts"
Cohesion: 0.03
Nodes (48): Interface, icons, manifest(), body, devices, full, googleOnly, open() (+40 more)

### Community 39 - "notification/interfaces/router.py"
Cohesion: 0.10
Nodes (9): enabled(), SqlPushSubscriptions, push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe() (+1 more)

### Community 40 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (193): advisoryCalculatePredictions(), advisoryMarkAllNotificationsRead(), advisoryMarkNotificationRead(), advisoryStorageAdvice(), assistantGetConversation(), authForgotPassword(), authOptions(), cookListCookIdeas() (+185 more)

### Community 41 - "fooddata.py"
Cohesion: 0.33
Nodes (4): nutrients_of(), parse(), read(), test_fooddata_parser_keeps_known_nutrients_per_100_g()

### Community 42 - "cook_router.py"
Cohesion: 0.03
Nodes (39): BodyLimitMiddleware, counted(), _refuse(), get_session(), domain_error_handler(), _message(), payload_too_large_handler(), PayloadTooLarge (+31 more)

### Community 43 - "API Client Runtime"
Cohesion: 0.17
Nodes (20): createClient(), ReqInit, buildUrl(), checkForExistence(), createConfig(), createInterceptors(), defaultHeaders, defaultQuerySerializer (+12 more)

### Community 44 - "recognition/application/use_cases.py"
Cohesion: 0.13
Nodes (11): confirm_scan(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), ReviewedItem, Scan (+3 more)

### Community 45 - "seed_demo.py"
Cohesion: 0.13
Nodes (9): main(), report(), seed(), accounts(), at(), main(), stock(), through_api() (+1 more)

### Community 46 - "useFoodStore.ts"
Cohesion: 0.06
Nodes (90): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), itemsIn(), sectionForZone(), sectionOf() (+82 more)

### Community 47 - "AIScanner.tsx"
Cohesion: 0.12
Nodes (20): AIScanner(), reset(), start(), startSample(), fromItem(), groupItems(), NO_BOXES, Row (+12 more)

### Community 48 - "inventory/infrastructure/repository.py"
Cohesion: 0.06
Nodes (35): Base, created_at(), one_of(), UUIDPk, ChatMessage, FoodKnowledgeChunk, Recipe, RecipeIngredient (+27 more)

### Community 50 - "kitchen_of"
Cohesion: 0.13
Nodes (5): _coming(), kitchen_of(), meals_of_food(), menu_of(), raise_reminders()

### Community 51 - "application/shopping.py"
Cohesion: 0.12
Nodes (8): add_item(), clear_bought(), delete_item(), _item(), list_items(), update_item(), ShoppingItem, ShoppingRepository

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "application/assistant.py"
Cohesion: 0.11
Nodes (9): answer(), AssistantModel, ChatStore, Done, NutritionSearch, refresh_summary(), Retriever, ShoppingList (+1 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "devDependencies"
Cohesion: 0.07
Nodes (38): eslintConfig, devDependencies, eslint@^9, eslint-config-next@16.4.5, @hey-api/openapi-ts@^0.99.0, jsdom@^26.1.0, tailwindcss@^4, @tailwindcss/turbopack@^4 (+30 more)

### Community 59 - "SqlUserRepository"
Cohesion: 0.06
Nodes (14): Member, new_invite_code(), UserAccount, PendingSignup, _identity(), SqlHouseholdRepository, SqlIdentityRepository, SqlUserRepository (+6 more)

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.06
Nodes (38): Invariants, Action, aim, BAKED_LIGHT, CameraRig(), ExploreControls(), flat, from (+30 more)

### Community 61 - "Analysis"
Cohesion: 0.12
Nodes (16): 1. Nghiêm trọng nhất: phép đo ở bước 1 không trả lời được câu hỏi ở bước 4, 2. Bước 2 sửa tên món nhưng chưa sửa phần ảnh được chấm, 3. Gemini hỏng mà không ai biết, kể cả trong bảng đo, 4. Số liệu cũ không mô tả app hôm nay, 5. 30-40 ảnh chỉ đủ thấy chênh lệch lớn, 6. Buổi demo có vài chỗ dễ vấp dù mô hình chạy đúng, 7. Kế hoạch chưa nhắc tới việc bắt buộc: báo cáo, Alternatives Weighed (+8 more)

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.07
Nodes (39): _avatar(), _body(), _drop_photos(), household_events(), link_google(), list_sessions(), options(), read_body() (+31 more)

### Community 64 - "SFG-Bento-3D-Studio-Mesh design system (v4.3)"
Cohesion: 0.16
Nodes (6): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Desktop layout (rail, top pill nav, 3D studio split), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums), create-next-app boilerplate README

### Community 65 - "cook.py"
Cohesion: 0.14
Nodes (11): check(), clean(), harmful(), usable(), _allergic(), _base(), converted(), merged() (+3 more)

### Community 66 - "linear"
Cohesion: 0.15
Nodes (8): checker(), gingham(), grain(), granite(), linear(), noise(), stripes(), wood()

### Community 67 - "assistant_ai.py"
Cohesion: 0.10
Nodes (6): get_assistant(), LangChainAssistant, _messages(), State, _text(), _tool()

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "freshness.py"
Cohesion: 0.18
Nodes (6): FreshnessCheck, judge(), is_correction(), needs_confirmation(), test_a_check_under_the_threshold_or_of_other_has_no_state(), test_hitl_rules()

### Community 70 - "AGENTS"
Cohesion: 0.20
Nodes (3): 6. Rendering Performance (MEDIUM), next/script, SVGO

### Community 71 - "AGENTS"
Cohesion: 0.25
Nodes (3): better-all library, 1. Eliminating Waterfalls (CRITICAL), React Suspense

### Community 73 - "bake_lightmap"
Cohesion: 0.17
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 74 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0, next@16.4.5, next-intl@^4.15.1, postprocessing@^6.39.6, react@19.3.0 (+11 more)

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 76 - "useFoodState"
Cohesion: 0.14
Nodes (14): catalogListItems(), inventoryConsumeEntry(), inventoryCreateEntry(), inventoryDeleteEntry(), inventoryDiscardEntry(), inventoryUpdateEntry(), catalogListItemsOptions(), catalogListItemsQueryKey() (+6 more)

### Community 77 - "inventory/interfaces/schemas.py"
Cohesion: 0.16
Nodes (20): ActivityRead, BarcodeRead, CatalogItemRead, CategoryOutcomeRead, CategoryRead, DayOutcomeRead, EntryCreate, FreshnessEventRead (+12 more)

### Community 78 - "AppShell.tsx"
Cohesion: 0.11
Nodes (35): HomePage(), KitchenCanvas, ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar() (+27 more)

### Community 79 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, gen:api, lint, openapi:export, start, test (+1 more)

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 82 - "providers.tsx"
Cohesion: 0.06
Nodes (38): CSP, nextConfig, SECURITY_HEADERS, doto, metadata, RootLayout(), sans, viewport (+30 more)

### Community 83 - "test_advisory_rules.py"
Cohesion: 0.18
Nodes (15): _best_first(), _fits(), _match(), plan_week(), _plannable(), Recipe, Stock, suggest() (+7 more)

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

### Community 92 - "frontend/src/app"
Cohesion: 0.14
Nodes (11): frontend/src/app, Invariants, Overview, Side Effects, Verification, frontend/src/app/privacy, Interface, Invariants (+3 more)

### Community 93 - "pnpm-workspace"
Cohesion: 0.33
Nodes (5): allowBuilds, @parcel/watcher, sharp, @swc/core, unrs-resolver

### Community 94 - "SqlShoppingRepository"
Cohesion: 0.10
Nodes (17): SqlRecordRepository, SqlShoppingRepository, ShoppingItemRead, add_item(), _cell(), delete_item(), item_read(), kitchen_activity() (+9 more)

### Community 97 - "scan-sample"
Cohesion: 0.67
Nodes (4): Demo Scan Sample Image (3D kitchen scene), Fruit Bowl (orange, lemon, red tomato/apple), Stylized Green Kitchen Scene, Pastry / Cake with Strawberry

### Community 101 - "Advisory / Application"
Cohesion: 0.11
Nodes (15): Advisory / Application, Interface, Invariants, Overview, Side Effects, Verification, Advisory, Overview (+7 more)

### Community 102 - "cook_router.py"
Cohesion: 0.08
Nodes (20): stock_key(), get_cook_writer(), _dish(), SqlCookRepository, CookIdea, ask_ai(), ask_cook_ideas(), cook_meal_draft() (+12 more)

### Community 103 - "badge-96"
Cohesion: 0.67
Nodes (3): Notification Badge Icon (96px white leaf), Leaf Motif (fresh food symbol), PWA Push Notification Badge

### Community 104 - "icon-512"
Cohesion: 0.67
Nodes (3): SFG PWA App Icon 512px (lime leaf on dark rounded square), Leaf Motif (freshness symbol), Lime-on-Dark Brand Palette

### Community 105 - "SqlSessionRepository"
Cohesion: 0.12
Nodes (5): Device, _first(), Session, SqlSessionRepository, test_a_device_is_named_from_its_user_agent()

### Community 111 - "delete_accounts"
Cohesion: 0.04
Nodes (40): max_body(), valid_gtin(), _keep_crops(), delete_accounts(), sign_up(), events(), FakeAssistant, test_shelf_life_calendar_reminders_recipes_assistant() (+32 more)

### Community 113 - "KitchenAssistant.tsx"
Cohesion: 0.30
Nodes (14): KitchenAssistant(), select(), send(), Pending, readActive(), Reply(), withoutCitations(), writeActive() (+6 more)

### Community 131 - "deploy"
Cohesion: 0.25
Nodes (8): if, needs, permissions, runs-on, deploy, permissions, contents, packages

### Community 139 - "ShoppingList.tsx"
Cohesion: 0.19
Nodes (19): foodIcon(), Cart(), CartRow(), IdeaCard(), ShoppingSheet(), STEP, Stepper(), draw() (+11 more)

### Community 148 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.18
Nodes (6): freshness_routing.json (7 routed classes), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 151 - "plan_repository.py"
Cohesion: 0.10
Nodes (23): Checked, Kitchen, empty_slots(), fill(), late(), lay(), Meal, meal_by_food() (+15 more)

### Community 157 - "test_vision.py"
Cohesion: 0.07
Nodes (22): OnnxClassifier, softmax(), clean_image(), crop(), framed(), square(), _match(), test_crop_is_the_padded_box() (+14 more)

### Community 159 - "send_message"
Cohesion: 0.18
Nodes (5): history_of(), title_of(), system_prompt(), send_message(), shopping_names()

### Community 160 - "Assistant Guardrail (cited figures only, proposals not writes)"
Cohesion: 0.31
Nodes (6): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY)

### Community 171 - "frontend/src/app/version"
Cohesion: 0.25
Nodes (7): frontend/src/app/version, Interface, Invariants, Overview, Side Effects, Verification, GET()

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 175 - "Alembic Versions"
Cohesion: 0.14
Nodes (10): Alembic Versions, Interface, Invariants, Overview, Side Effects, Verification, Backend, Overview (+2 more)

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.14
Nodes (16): AuthToken, BodySerializer, formDataBodySerializer, jsonBodySerializer, QuerySerializer, QuerySerializerOptions, QuerySerializerOptionsObject, urlSearchParamsBodySerializer (+8 more)

### Community 178 - "Smart Food Guardian — Tóm tắt hệ thống"
Cohesion: 0.15
Nodes (13): 1. Tổng quan, 2. Kiến trúc hệ thống, 3. Chức năng chính, 4. Luồng xử lý quét thực phẩm, 5. Các model AI và dữ liệu tham chiếu, 6. Quy trình phát triển và đưa model vào ứng dụng, 7. An toàn, dữ liệu và giới hạn, 8. Tài liệu và vị trí tham khảo (+5 more)

### Community 185 - "assistant_router.py"
Cohesion: 0.09
Nodes (8): SqlAssistantRepository, ChatConversation, create_conversation(), delete_conversation(), get_conversation(), list_conversations(), _owned(), _quota()

### Community 186 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.24
Nodes (6): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "frontend"
Cohesion: 0.25
Nodes (6): frontend, Interface, Invariants, Overview, Side Effects, Verification

### Community 191 - "make_icons.py"
Cohesion: 0.19
Nodes (9): frontend/scripts, Interface, Invariants, Overview, Side Effects, Verification, leaf(), main() (+1 more)

### Community 192 - "Cited"
Cohesion: 0.22
Nodes (5): _clean(), profile_text(), Toolbox, Cited, run()

### Community 195 - "FridgeFoods.tsx"
Cohesion: 0.25
Nodes (12): Slot, DRACO, Food(), FridgeFoods(), kitchenParts(), Part, partName(), partOf() (+4 more)

### Community 196 - "inventory/domain/rules.py"
Cohesion: 0.11
Nodes (13): advice(), days_left(), freshness_score(), is_expiring_soon(), take(), urgency_key(), zone_of(), entry() (+5 more)

### Community 200 - "Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)"
Cohesion: 0.29
Nodes (5): Identity bounded context (OAuth2/JWT, Google login, Household, consent), Inventory bounded context (zones, urgency sort, outcome logging), Notification bounded context (Web Push VAPID, Email reminders), Backend Tech Standards (Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 async), Alembic migration workflow

### Community 201 - "domain/assistant.py"
Cohesion: 0.16
Nodes (12): check_reply(), _keeps(), _kinds(), plain_history(), Reply, visible_so_far(), test_a_list_that_lost_every_figure_loses_its_intro_and_says_why(), test_citations_are_renumbered_and_unknown_ones_dropped() (+4 more)

### Community 204 - "generated/client.gen.ts"
Cohesion: 0.60
Nodes (4): createClientConfig(), fetchSignedIn(), renewSession(), CreateClientConfig

### Community 205 - "shelf_life.py"
Cohesion: 0.06
Nodes (24): kitchen_line(), Source, Ingredient, describe(), match_record(), _plain(), StorageWindow, to_days() (+16 more)

### Community 214 - "src/EGM.md"
Cohesion: 0.18
Nodes (9): frontend/src, Overview, Subdirectories & Boundaries, Verification, frontend/src/store, Invariants, Overview, Side Effects (+1 more)

### Community 215 - "ai/gemini.py"
Cohesion: 0.11
Nodes (12): Box, _box(), GeminiVisionInference, _probability(), to_detections(), get_classifier(), get_inference(), MockVisionInference (+4 more)

### Community 227 - "identity/EGM.md"
Cohesion: 0.11
Nodes (15): Identity, Overview, Subdirectories & Boundaries, Identity / Infrastructure, Interface, Invariants, Overview, Side Effects (+7 more)

### Community 228 - "Recognition bounded context (inference jobs, HITL correction)"
Cohesion: 0.22
Nodes (4): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys), Anti-overload limits (daily scan/chat quotas, per-IP rate limits, inference concurrency)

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
Cohesion: 0.09
Nodes (18): frontend/src/components/canvas, Overview, Side Effects, Verification, frontend/src/components, Overview, Subdirectories & Boundaries, Verification (+10 more)

### Community 233 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 235 - "test_profile.py"
Cohesion: 0.06
Nodes (29): create_access_token(), read_access_token(), KcalSuggestion, suggest_kcal(), CloudinaryImageStorage, LocalImageStorage, unverify(), _delete() (+21 more)

### Community 236 - "frontend"
Cohesion: 0.22
Nodes (10): defaults, runs-on, services, run, defaults, runs-on, jobs, backend (+2 more)

### Community 237 - "bake_lightmap"
Cohesion: 0.14
Nodes (7): bake_lightmap(), lightmap_uvs(), linear(), material(), meshes(), srgb(), texture()

### Community 239 - "Recognition / Infrastructure / AI"
Cohesion: 0.14
Nodes (12): Interface, Invariants, Overview, Recognition / Infrastructure / AI, Side Effects, Verification, Interface, Invariants (+4 more)

### Community 240 - "Smart Food Guardian Blueprint"
Cohesion: 0.22
Nodes (7): Global Invariants, Global Side Effects, Local Interface & Invariants, Smart Food Guardian Blueprint, Subdirectories & System Boundaries, System Overview, System Verification

### Community 242 - "DetectedFood"
Cohesion: 0.18
Nodes (5): analyse(), DetectedFood, FreshnessClassifier, VisionInference, _run()

### Community 243 - "postgres"
Cohesion: 0.15
Nodes (13): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+5 more)

### Community 244 - "asyncio"
Cohesion: 0.08
Nodes (13): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), stream(), main(), download(), main() (+5 more)

### Community 245 - "caddy"
Cohesion: 0.17
Nodes (12): depends_on, environment, image, ports, restart, volumes, DOMAIN, image (+4 more)

### Community 246 - "frontend/src/lib/api"
Cohesion: 0.17
Nodes (10): frontend/src/lib/api, Interface, Invariants, Overview, Side Effects, Verification, frontend/src/lib, Overview (+2 more)

### Community 247 - "ci.yml"
Cohesion: 0.22
Nodes (8): concurrency, cancel-in-progress, group, name, on, pull_request, push, workflow_dispatch

### Community 248 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

### Community 249 - "setup.ts"
Cohesion: 0.13
Nodes (3): FakeEventSource, noCanvas, NoopObserver

### Community 259 - "assistant_schemas.py"
Cohesion: 0.23
Nodes (9): ActionRead, ChatEvent, ConversationDetail, ConversationRead, MessageCreate, MessageRead, NoticeRead, ProfileChanges (+1 more)

### Community 260 - "NotificationsSheet.tsx"
Cohesion: 0.23
Nodes (13): Card, cardsOf(), DOT, Group, groupOf(), GROUPS, nameOf(), NoteCard() (+5 more)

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
Cohesion: 0.33
Nodes (6): env, AUTH_DEV_FALLBACK, DATABASE_URL, ENV, JWT_SECRET, UV_PYTHON

### Community 277 - "env"
Cohesion: 0.40
Nodes (5): HOST, SSH_KEY, TOKEN, USER, env

### Community 283 - "KitchenModel"
Cohesion: 0.24
Nodes (11): actionOf(), foodOf(), isFloor(), KitchenModel(), lightFiles(), meshesMoving(), meshesOpening(), meshesUnder() (+3 more)

### Community 287 - "StorageRepository"
Cohesion: 0.27
Nodes (4): list_storage(), Location, Section, StorageRepository

### Community 290 - "BarcodeLookup"
Cohesion: 0.39
Nodes (4): barcode(), BarcodeLookup, BarcodeCache, fake_lookup()

### Community 300 - "Alembic (migration environment)"
Cohesion: 0.33
Nodes (6): Alembic (migration environment), Interface, Invariants, Overview, Side Effects, Verification

### Community 312 - "cabinets"
Cohesion: 0.33
Nodes (5): cabinets(), front_x(), front_z(), knob(), range_()

## Knowledge Gaps
- **54 isolated node(s):** `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge`, `Leaf Motif (freshness symbol)`, `Lime-on-Dark Brand Palette` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1745 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **161 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `SFG-Bento-3D-Studio-Mesh design system (v4.3)` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.329) - this node is a cross-community bridge._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.013598528842431281 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `SFG-Bento-3D-Studio-Mesh design system (v4.3)` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.329) - this node is a cross-community bridge._
- **Should `react-query.gen.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.009315718157181572 - nodes in this community are weakly interconnected._
- **Why does `Smart Food Guardian — Tóm tắt hệ thống` connect `Smart Food Guardian — Tóm tắt hệ thống` to `Smart Food Guardian Blueprint`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `draco_wasm_wrapper.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06963645673323093 - nodes in this community are weakly interconnected._