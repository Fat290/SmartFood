# Graph Report - apps  (2026-12-13)

## Corpus Check
- 470 files · ~460,515 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 48 file(s) not represented in the graph (top: .glb 26, (none) 10, .blend 4)

## Summary
- 5367 nodes · 14533 edges · 303 communities (145 shown, 158 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 772 edges (avg confidence: 0.89)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `8f88b148`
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
- sdk.gen.ts
- asyncio
- HomePanel.tsx
- inventory/interfaces/router.py
- React Best Practices Skill
- test_vision.py
- application/sessions.py
- Recorder
- inventory/application/use_cases.py
- days_left
- cook_router.py
- lookup_barcode
- KitchenAssistant.tsx
- post
- WeekPanes.tsx
- Cited
- UUID
- API Body Serializers
- build_kitchen_scene_v2.py
- API Client Types
- test_sessions.py
- Interface
- environment
- ideas_router.py
- scheduler.py
- fixtures/index.ts
- notification/interfaces/router.py
- application/shopping_ideas.py
- test_food_just_added_or_changed_is_told_at_once
- assistant_router.py
- API Client Runtime
- SqlScanRepository
- FridgeFoods.tsx
- useFoodStore.ts
- recognition/interfaces/router.py
- sqlalchemy
- AGENTS
- update_item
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
- i18n.tsx
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- freshness_score
- AGENTS
- useFoodState
- send_message
- AppShell.tsx
- scripts
- AGENTS
- server-cache-lru
- inventory/interfaces/schemas.py
- Stock
- SFG Setup & Run Guide
- with
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- Inventory / Application
- foodModels.ts
- CatalogRepository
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
- BodyProfile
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
- Food Safety Guardrail (Rule 4.1)
- frontend/scripts
- test_plan.py
- test_profile.py
- zone_of
- Assistant Guardrail (cited figures only, proposals not writes)
- gen_vapid.py
- meals_router.py
- Part
- bodySerializer.gen.ts
- fridge
- Recognition bounded context (inference jobs, HITL correction)
- get_current_user_id
- SqlAssistantRepository
- 2-Tier AI Architecture for Fresh Food
- bake_lightmap
- build_kitchen_scene_v3.py
- CloudinaryImageStorage
- make_icons.py
- FoodKeeperRetriever
- StorageRepository
- SqlShoppingRepository
- d24a95d8b665_backfill_shopping_aisles.py
- Settings
- Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)
- google.py
- FakeAssistant
- dependencies
- FakeSmtp
- FakeReader
- linear
- cabinets
- identity/EGM.md
- Recognition / Domain
- modules/EGM.md
- Notification / Infrastructure
- frontend/src/components/fridge
- test_limits.py
- dropped
- bake_lightmap
- Alembic (migration environment)
- Recognition / Infrastructure / AI
- Smart Food Guardian Blueprint
- b3
- frontend/src/app
- postgres
- caddy
- frontend/src/lib/api
- ci.yml
- operation_id
- get_session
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

## Communities (303 total, 158 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.01
Nodes (272): authForgotPassword(), mealsUploadMealPhoto(), usersUpdateMe(), visionConfirmScan(), AccountDeletion, ActionRead, AdvisoryCalculatePredictionsError, AdvisoryCalculatePredictionsErrors (+264 more)

### Community 1 - "react-query.gen.ts"
Cohesion: 0.01
Nodes (242): client, advisoryCalculatePredictions(), advisoryListNotifications(), assistantDeleteConversation(), assistantGetConversation(), assistantListConversations(), authChangePassword(), authEndSession() (+234 more)

### Community 2 - "draco_wasm_wrapper.js"
Cohesion: 0.07
Nodes (26): A(), B(), C(), D(), E(), f(), e(), G() (+18 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.10
Nodes (21): bin_(), board(), build(), cabinets(), corner_plant(), floor(), fridge(), grain() (+13 more)

### Community 4 - "SettingsSheet.tsx"
Cohesion: 0.05
Nodes (91): ProfileButton(), DeleteAccount(), Field(), FieldErrors, FieldProps, NEW_PASSWORD, useFieldErrors(), Feed() (+83 more)

### Community 5 - "MealLog.tsx"
Cohesion: 0.05
Nodes (93): metadata, NotFoundPage(), HomePage(), KitchenCanvas, Count(), foodIcon(), TaskRow(), MealJourney() (+85 more)

### Community 6 - "answer"
Cohesion: 0.11
Nodes (9): answer(), AssistantModel, ChatStore, Done, NutritionSearch, refresh_summary(), Retriever, ShoppingList (+1 more)

### Community 7 - "plan_router.py"
Cohesion: 0.07
Nodes (31): InvalidInput, meal_of(), SqlPlanRepository, CookIngredientRead, ingredient_read(), MealIngredientIn, AiDishRequest, arrange() (+23 more)

### Community 8 - "Identity Use Cases"
Cohesion: 0.10
Nodes (26): Conflict, delete_account(), _detach(), get_household(), get_me(), google_login(), join_household(), leave_household() (+18 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.05
Nodes (32): scale(), get_embedder(), SqlAdvisoryRepository, calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read() (+24 more)

### Community 10 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (181): advisoryGetCalendar(), advisoryMarkAllNotificationsRead(), advisoryMarkNotificationRead(), advisoryStorageAdvice(), assistantCreateConversation(), authOptions(), catalogLookupBarcode(), cookArrange() (+173 more)

### Community 11 - "asyncio"
Cohesion: 0.10
Nodes (9): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), stream(), GeminiEmbedder, main(), embed_with_retry() (+1 more)

### Community 12 - "HomePanel.tsx"
Cohesion: 0.07
Nodes (45): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), PEOPLE, round2(), SaveButton() (+37 more)

### Community 13 - "inventory/interfaces/router.py"
Cohesion: 0.10
Nodes (18): publish(), remind_now(), SqlStorageRepository, consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history() (+10 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "test_vision.py"
Cohesion: 0.03
Nodes (67): analyse(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), Box, DetectedFood (+59 more)

### Community 17 - "application/sessions.py"
Cohesion: 0.08
Nodes (20): DomainError, Forbidden, Unauthorized, hash_password(), verify_password(), change_password(), current_id(), end_device() (+12 more)

### Community 19 - "Recorder"
Cohesion: 0.08
Nodes (15): Chats, NoStock, Recorder, Talker, test_agent_runs_tools_and_answers_after_the_last_round(), call(), go(), test_kitchen_and_summary_reach_the_prompt_before_the_question() (+7 more)

### Community 20 - "inventory/application/use_cases.py"
Cohesion: 0.08
Nodes (24): NotFound, calculate_predictions(), calendar(), find_record(), storage_advice(), Embedder, _check_section(), create_entry() (+16 more)

### Community 21 - "days_left"
Cohesion: 0.24
Nodes (8): advice(), days_left(), is_expiring_soon(), urgency_key(), entry(), test_expiring_soon_window(), test_no_day_count_for_semi_fresh_or_rotten(), test_urgency_rotten_then_semi_then_nearest_date()

### Community 22 - "cook_router.py"
Cohesion: 0.04
Nodes (33): ask_json(), _chain(), client(), is_overloaded(), is_rate_limited(), shrink(), same_food(), _words() (+25 more)

### Community 24 - "KitchenAssistant.tsx"
Cohesion: 0.08
Nodes (38): Action(), run(), KitchenAssistant(), select(), send(), Pending, readActive(), Reply() (+30 more)

### Community 25 - "post"
Cohesion: 0.09
Nodes (16): TooManyRequests, Limit, change_password(), delete_me(), forgot_password(), google_login(), login(), logout() (+8 more)

### Community 26 - "WeekPanes.tsx"
Cohesion: 0.09
Nodes (72): Day(), DOT, ExpiryCalendar(), Gone(), Key(), NOTHING, TodayMeals(), isoDay() (+64 more)

### Community 27 - "Cited"
Cohesion: 0.24
Nodes (4): _clean(), Toolbox, Cited, run()

### Community 28 - "UUID"
Cohesion: 0.12
Nodes (8): add_item(), clear_bought(), delete_item(), _item(), list_items(), update_item(), ShoppingItem, ShoppingRepository

### Community 29 - "API Body Serializers"
Cohesion: 0.19
Nodes (19): buildUrl(), createQuerySerializer(), ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode(), separatorObjectExplode() (+11 more)

### Community 30 - "build_kitchen_scene_v2.py"
Cohesion: 0.10
Nodes (26): bin_(), board(), bottle(), broccoli(), build(), cabinets(), can(), carton() (+18 more)

### Community 32 - "API Client Types"
Cohesion: 0.15
Nodes (22): ReqInit, BuildUrlFn, Client, ClientOptions, Config, CreateClientConfig, MethodFn, OmitKeys (+14 more)

### Community 33 - "test_sessions.py"
Cohesion: 0.11
Nodes (20): available(), configured(), send_reset_code(), age(), browser(), email(), mails(), renew() (+12 more)

### Community 34 - "Interface"
Cohesion: 0.16
Nodes (23): zustand@^5.1.0, Interface, InstallApp(), InstallCard(), wasHidden(), bodyOf(), keyBytes(), pushSubscribe() (+15 more)

### Community 35 - "environment"
Cohesion: 0.12
Nodes (17): depends_on, env_file, environment, image, restart, volumes, postgres, AUTH_DEV_FALLBACK (+9 more)

### Community 36 - "ideas_router.py"
Cohesion: 0.12
Nodes (10): add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead, list_ideas(), _read() (+2 more)

### Community 37 - "scheduler.py"
Cohesion: 0.14
Nodes (7): _coming(), kitchen_of(), meals_of_food(), menu_of(), raise_reminders(), start(), WebPushSender

### Community 38 - "fixtures/index.ts"
Cohesion: 0.03
Nodes (48): Interface, icons, manifest(), LiquidBackdrop(), paletteAt(), rgb(), RGB, STOPS (+40 more)

### Community 39 - "notification/interfaces/router.py"
Cohesion: 0.10
Nodes (9): enabled(), SqlPushSubscriptions, push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe() (+1 more)

### Community 40 - "application/shopping_ideas.py"
Cohesion: 0.11
Nodes (12): add_idea(), ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), clean(), context_text(), Idea (+4 more)

### Community 42 - "assistant_router.py"
Cohesion: 0.06
Nodes (22): domain_error_handler(), _message(), payload_too_large_handler(), validation_error_handler(), create_access_token(), read_access_token(), lifespan(), ActionRead (+14 more)

### Community 43 - "API Client Runtime"
Cohesion: 0.18
Nodes (16): createClient(), checkForExistence(), createInterceptors(), defaultHeaders, defaultQuerySerializer, ErrInterceptor, getParseAs(), headersEntries() (+8 more)

### Community 44 - "SqlScanRepository"
Cohesion: 0.12
Nodes (7): ScanItem, is_correction(), AIModelVersion, AssessmentCorrection, FreshnessAssessment, _opinion(), SqlScanRepository

### Community 45 - "FridgeFoods.tsx"
Cohesion: 0.25
Nodes (12): Slot, DRACO, Food(), FridgeFoods(), kitchenParts(), Part, partName(), partOf() (+4 more)

### Community 46 - "useFoodStore.ts"
Cohesion: 0.04
Nodes (107): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), itemsIn(), sectionForZone(), sectionOf() (+99 more)

### Community 47 - "recognition/interfaces/router.py"
Cohesion: 0.21
Nodes (12): get_scan(), _match(), _read(), BoxRead, ConfirmItem, ConfirmRequest, ConfirmResponse, OpinionRead (+4 more)

### Community 48 - "sqlalchemy"
Cohesion: 0.05
Nodes (49): downgrade(), upgrade(), upgrade(), downgrade(), upgrade(), Base, created_at(), one_of() (+41 more)

### Community 50 - "update_item"
Cohesion: 0.09
Nodes (12): ShoppingItemRead, add_item(), delete_item(), item_read(), kitchen_activity(), list_items(), lookup_barcode(), _now() (+4 more)

### Community 51 - "application/shopping.py"
Cohesion: 0.09
Nodes (17): activity(), suggestions(), waste_report(), Activity, CategoryOutcome, Finished, MemberActivity, MemberOutcome (+9 more)

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.12
Nodes (15): check_reply(), _keeps(), _kinds(), plain_history(), visible_so_far(), nutrients_of(), parse(), read() (+7 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "package.json"
Cohesion: 0.07
Nodes (35): eslintConfig, devDependencies, eslint@^9, eslint-config-next@16.4.5, @hey-api/openapi-ts@^0.99.0, jsdom@^26.1.0, tailwindcss@^4, @tailwindcss/turbopack@^4 (+27 more)

### Community 59 - "UserAccount"
Cohesion: 0.13
Nodes (4): Member, new_invite_code(), SqlHouseholdRepository, _to_entity()

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.07
Nodes (36): Action, actionOf(), aim, BAKED_LIGHT, flat, foodOf(), from, GARDEN_NIGHT (+28 more)

### Community 61 - "Analysis"
Cohesion: 0.12
Nodes (16): 1. Nghiêm trọng nhất: phép đo ở bước 1 không trả lời được câu hỏi ở bước 4, 2. Bước 2 sửa tên món nhưng chưa sửa phần ảnh được chấm, 3. Gemini hỏng mà không ai biết, kể cả trong bảng đo, 4. Số liệu cũ không mô tả app hôm nay, 5. 30-40 ảnh chỉ đủ thấy chênh lệch lớn, 6. Buổi demo có vài chỗ dễ vấp dù mô hình chạy đúng, 7. Kế hoạch chưa nhắc tới việc bắt buộc: báo cáo, Alternatives Weighed (+8 more)

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.05
Nodes (53): DishIngredient, SqlUserRepository, _avatar(), _body(), delete_avatar(), _drop_photos(), end_session(), _household() (+45 more)

### Community 64 - "SFG-Bento-3D-Studio-Mesh design system (v4.3)"
Cohesion: 0.16
Nodes (6): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Desktop layout (rail, top pill nav, 3D studio split), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums), create-next-app boilerplate README

### Community 65 - "test_shopping.py"
Cohesion: 0.09
Nodes (19): barcode(), BarcodeLookup, category_from_tags(), valid_gtin(), BarcodeCache, _base(), converted(), merged() (+11 more)

### Community 66 - "linear"
Cohesion: 0.15
Nodes (8): checker(), gingham(), grain(), granite(), linear(), noise(), stripes(), wood()

### Community 67 - "assistant_ai.py"
Cohesion: 0.10
Nodes (6): get_assistant(), LangChainAssistant, _messages(), State, _text(), _tool()

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "i18n.tsx"
Cohesion: 0.06
Nodes (41): CSP, nextConfig, SECURITY_HEADERS, doto, metadata, RootLayout(), sans, viewport (+33 more)

### Community 70 - "AGENTS"
Cohesion: 0.20
Nodes (3): 6. Rendering Performance (MEDIUM), next/script, SVGO

### Community 71 - "AGENTS"
Cohesion: 0.25
Nodes (3): better-all library, 1. Eliminating Waterfalls (CRITICAL), React Suspense

### Community 73 - "bake_lightmap"
Cohesion: 0.17
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 76 - "useFoodState"
Cohesion: 0.11
Nodes (19): catalogListItems(), inventoryConsumeEntry(), inventoryCreateEntry(), inventoryDeleteEntry(), inventoryDiscardEntry(), inventoryListEntries(), inventoryUpdateEntry(), catalogListItemsOptions() (+11 more)

### Community 77 - "send_message"
Cohesion: 0.14
Nodes (7): history_of(), profile_text(), title_of(), system_prompt(), _message(), send_message(), shopping_names()

### Community 78 - "AppShell.tsx"
Cohesion: 0.08
Nodes (52): CameraRig(), ExploreControls(), HomeOrbit(), KitchenScene(), PauseWhenCovered(), shiftX(), ApiStatus(), AppShell() (+44 more)

### Community 79 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, gen:api, lint, openapi:export, start, test (+1 more)

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 82 - "inventory/interfaces/schemas.py"
Cohesion: 0.15
Nodes (21): ActivityRead, BarcodeRead, CatalogItemRead, CategoryOutcomeRead, CategoryRead, DayOutcomeRead, EntryCreate, EntryUpdate (+13 more)

### Community 83 - "Stock"
Cohesion: 0.06
Nodes (36): AdvisoryRepository, generate_notifications(), list_notifications(), mark_all_read(), mark_read(), plan_meals(), _stock(), suggest_recipes() (+28 more)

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

### Community 92 - "CatalogRepository"
Cohesion: 0.23
Nodes (5): list_catalog_items(), list_categories(), CatalogItem, Category, CatalogRepository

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
Nodes (20): stock_key(), get_cook_writer(), _dish(), SqlCookRepository, CookIdea, ask_ai(), ask_cook_ideas(), cook_meal_draft() (+12 more)

### Community 103 - "badge-96"
Cohesion: 0.67
Nodes (3): Notification Badge Icon (96px white leaf), Leaf Motif (fresh food symbol), PWA Push Notification Badge

### Community 104 - "icon-512"
Cohesion: 0.67
Nodes (3): SFG PWA App Icon 512px (lime leaf on dark rounded square), Leaf Motif (freshness symbol), Lime-on-Dark Brand Palette

### Community 105 - "SqlSessionRepository"
Cohesion: 0.11
Nodes (8): Device, _first(), ResetCode, Session, AuthSession, PasswordReset, SqlSessionRepository, test_a_device_is_named_from_its_user_agent()

### Community 111 - "BodyProfile"
Cohesion: 0.19
Nodes (6): BodyProfile, KcalSuggestion, suggest_kcal(), body(), test_kcal_suggestion_follows_mifflin_st_jeor(), test_kcal_suggestion_stays_safe()

### Community 131 - "advisory/application/use_cases.py"
Cohesion: 0.03
Nodes (47): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+39 more)

### Community 148 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.18
Nodes (6): freshness_routing.json (7 routed classes), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 150 - "frontend/scripts"
Cohesion: 0.15
Nodes (9): frontend/scripts, Invariants, Overview, Side Effects, Verification, frontend/src, Overview, Subdirectories & Boundaries (+1 more)

### Community 151 - "test_plan.py"
Cohesion: 0.11
Nodes (21): check(), Checked, Kitchen, empty_slots(), fill(), late(), lay(), Meal (+13 more)

### Community 157 - "test_profile.py"
Cohesion: 0.04
Nodes (48): GoogleIdentity, SqlAccountData, _cell(), LocalImageStorage, _keep_crops(), delete_accounts(), client(), events() (+40 more)

### Community 159 - "zone_of"
Cohesion: 0.18
Nodes (4): Section, take(), zone_of(), test_zone_of_section()

### Community 160 - "Assistant Guardrail (cited figures only, proposals not writes)"
Cohesion: 0.31
Nodes (6): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY)

### Community 171 - "meals_router.py"
Cohesion: 0.06
Nodes (16): portion(), streak(), total(), SqlMealRepository, MealLog, add_meal(), create_meal(), delete_meal() (+8 more)

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.13
Nodes (16): AuthToken, BodySerializer, formDataBodySerializer, jsonBodySerializer, QuerySerializer, QuerySerializerOptions, QuerySerializerOptionsObject, urlSearchParamsBodySerializer (+8 more)

### Community 178 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 179 - "Recognition bounded context (inference jobs, HITL correction)"
Cohesion: 0.22
Nodes (4): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys), Anti-overload limits (daily scan/chat quotas, per-IP rate limits, inference concurrency)

### Community 185 - "SqlAssistantRepository"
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

### Community 191 - "make_icons.py"
Cohesion: 0.33
Nodes (4): Interface, leaf(), main(), tile()

### Community 195 - "StorageRepository"
Cohesion: 0.43
Nodes (3): list_storage(), Location, StorageRepository

### Community 196 - "SqlShoppingRepository"
Cohesion: 0.11
Nodes (3): _entry(), _shopping(), SqlShoppingRepository

### Community 200 - "Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)"
Cohesion: 0.29
Nodes (5): Identity bounded context (OAuth2/JWT, Google login, Household, consent), Inventory bounded context (zones, urgency sort, outcome logging), Notification bounded context (Web Push VAPID, Email reminders), Backend Tech Standards (Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 async), Alembic migration workflow

### Community 205 - "dependencies"
Cohesion: 0.10
Nodes (21): dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0, next@16.4.5, next-intl@^4.15.1, postprocessing@^6.39.6, react@19.3.0 (+13 more)

### Community 214 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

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
Cohesion: 0.11
Nodes (14): frontend/src/components, Overview, Subdirectories & Boundaries, Verification, frontend/src/components/fridge, Invariants, Overview, Side Effects (+6 more)

### Community 233 - "test_limits.py"
Cohesion: 0.08
Nodes (14): BodyLimitMiddleware, counted(), max_body(), _refuse(), PayloadTooLarge, bucket(), RateLimitMiddleware, AnyId (+6 more)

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

### Community 245 - "caddy"
Cohesion: 0.17
Nodes (12): depends_on, environment, image, ports, restart, volumes, DOMAIN, image (+4 more)

### Community 246 - "frontend/src/lib/api"
Cohesion: 0.17
Nodes (10): frontend/src/lib/api, Interface, Invariants, Overview, Side Effects, Verification, frontend/src/lib, Overview (+2 more)

### Community 247 - "ci.yml"
Cohesion: 0.22
Nodes (8): concurrency, cancel-in-progress, group, name, on, pull_request, push, workflow_dispatch

### Community 255 - "Dish"
Cohesion: 0.07
Nodes (13): Unavailable, clean(), Dish, harmful(), scaled(), _allergic(), _eaten(), test_ideas_and_saved() (+5 more)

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1692 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **158 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `SFG-Bento-3D-Studio-Mesh design system (v4.3)` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.331) - this node is a cross-community bridge._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.014464853880912275 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `SFG-Bento-3D-Studio-Mesh design system (v4.3)` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.331) - this node is a cross-community bridge._
- **Should `react-query.gen.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.009794918885827977 - nodes in this community are weakly interconnected._
- **Why does `frontend/scripts` connect `frontend/scripts` to `make_icons.py`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Should `draco_wasm_wrapper.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06963645673323093 - nodes in this community are weakly interconnected._