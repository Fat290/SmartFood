# Graph Report - apps  (2026-12-11)

## Corpus Check
- 397 files · ~374,864 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: (none) 10, .glb 9, .blend 4)

## Summary
- 4299 nodes · 11599 edges · 209 communities (115 shown, 94 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 616 edges (avg confidence: 0.89)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `7911b768`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- Generated SDK Calls A
- sdk.gen.ts
- build_kitchen_scene.py
- send_message
- react
- Toolbox
- assistant_router.py
- Identity Use Cases
- get_calendar
- test_vision.py
- application/shopping_ideas.py
- Food Safety Guardrail (Rule 4.1)
- advisory/application/use_cases.py
- asyncio
- React Best Practices Skill
- 2-Tier AI Architecture for Fresh Food
- advisory/interfaces/router.py
- sqlalchemy
- test_store_crops_saves_each_corrected_item
- datetime
- CookIdeas.tsx
- HouseholdRepository
- inventory/interfaces/router.py
- send_message
- UUID
- MealLog.tsx
- KitchenSheet.tsx
- SqlScanRepository
- API Body Serializers
- Part
- API Client Types
- next
- SqlAdvisoryRepository
- environment
- SettingsSheet.tsx
- Stock
- fixtures/index.ts
- notification/interfaces/router.py
- ai.py
- test_food_just_added_or_changed_is_told_at_once
- Assistant Guardrail (cited figures only, proposals not writes)
- API Client Runtime
- ShoppingList.tsx
- test_vision.py
- useFoodStore.ts
- screens.test.tsx
- inventory/infrastructure/repository.py
- AGENTS
- shopping_router.py
- inventory/domain/entities.py
- tsconfig
- domain/assistant.py
- delete_accounts
- docker-compose
- AGENTS
- devDependencies
- Part
- UserAccount
- KitchenScene.tsx
- dependencies
- identity/interfaces/router.py
- AGENTS
- CLAUDE
- get_current_user_id
- linear
- theme.ts
- params.gen
- Recognition bounded context (inference jobs, HITL correction)
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- useFoodState
- AGENTS
- events
- seed_demo.py
- AppShell.tsx
- core/gemini.py
- AGENTS
- server-cache-lru
- eslint.config.mjs
- test_assistant_agent.py
- SFG Setup & Run Guide
- with
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)
- test_assistant_rules.py
- jpeg_with_gps
- pnpm-workspace
- setup.ts
- rendering-resource-hints
- scan-sample
- rendering-hoist-jsx
- rendering-svg-precision
- KitchenAssistant.tsx
- cook_router.py
- badge-96
- icon-512
- kitchen_lightmap
- CLAUDE
- stream
- PayloadTooLarge
- file
- icon-192
- icon-maskable-512
- next
- apple-icon
- foodkeeper.py
- CLAUDE
- globe
- vercel
- window
- pyproject
- assistant_ai.py
- answer
- SqlAccountData
- @hey-api/openapi-ts
- re
- Settings
- dropped
- gen_vapid.py
- d24a95d8b665_backfill_shopping_aisles.py
- Part
- bodySerializer.gen.ts
- fridge
- recognition/interfaces/router.py
- foodkeeper_retriever.py
- bake_lightmap
- build_kitchen_scene_v3.py
- rate_limit.py
- meals_router.py
- cabinets
- open_shelves
- sqlalchemy
- linear
- cabinets
- reactions.ts
- ci.yml
- scripts
- meals.py
- Deploy Smart Food Guardian lên VPS
- env
- deploy
- postgres
- steps
- frontend
- env
- setup_vps.sh

## God Nodes (most connected - your core abstractions)
1. `SqlEntryRepository` - 52 edges
2. `useSceneStore` - 51 edges
3. `react` - 48 edges
4. `motionDuration()` - 42 edges
5. `SqlAdvisoryRepository` - 40 edges
6. `Base` - 38 edges
7. `createQueryKey()` - 38 edges
8. `delete_accounts()` - 38 edges
9. `next-intl` - 38 edges
10. `NotFound` - 37 edges

## Surprising Connections (you probably didn't know these)
- `Scanning & Human-in-the-Loop UX (UC1, UC11)` --conceptually_related_to--> `Recognition bounded context (inference jobs, HITL correction)`  [INFERRED]
  frontend/CLAUDE.md → backend/CLAUDE.md
- `test_tiles_cover_the_photo_and_merge_cut_boxes()` --indirect_call--> `tiles()`  [INFERRED]
  backend/tests/test_vision.py → frontend/scripts/build_kitchen_scene.py
- `Recognition bounded context (inference jobs, HITL correction)` --shares_data_with--> `freshness_assessments table`  [EXTRACTED]
  backend/CLAUDE.md → CLAUDE.md
- `backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys)` --implements--> `Zero Hardcoded Configs (pydantic-settings, /api/v1/health)`  [INFERRED]
  README.md → backend/CLAUDE.md
- `Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector)` --references--> `USDA FoodKeeper`  [EXTRACTED]
  frontend/DESIGN.md → CLAUDE.md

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

## Communities (209 total, 94 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.02
Nodes (218): visionGetScan(), AccountDeletion, ActionRead, AdvisoryCalculatePredictionsError, AdvisoryCalculatePredictionsErrors, AdvisoryCalculatePredictionsResponses, AdvisoryMarkAllNotificationsReadErrors, AdvisoryMarkNotificationReadErrors (+210 more)

### Community 1 - "Generated SDK Calls A"
Cohesion: 0.01
Nodes (227): client, advisoryCalculatePredictions(), advisoryGetCalendar(), advisoryListNotifications(), advisoryStorageAdvice(), assistantCreateConversation(), assistantDeleteConversation(), assistantListConversations() (+219 more)

### Community 2 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (145): advisoryMarkAllNotificationsRead(), advisoryMarkNotificationRead(), assistantGetConversation(), cookAskCookIdeas(), cookListCookIdeas(), householdsHouseholdEvents(), householdsJoinHousehold(), householdsLeaveHousehold() (+137 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.05
Nodes (29): b3(), bake_lightmap(), bin_(), board(), build(), cabinets(), corner_plant(), floor() (+21 more)

### Community 4 - "send_message"
Cohesion: 0.10
Nodes (7): SqlAssistantRepository, ChatConversation, create_conversation(), delete_conversation(), get_conversation(), list_conversations(), _owned()

### Community 5 - "react"
Cohesion: 0.10
Nodes (37): metadata, NotFoundPage(), LiquidBackdrop(), paletteAt(), rgb(), RGB, STOPS, Count() (+29 more)

### Community 6 - "Toolbox"
Cohesion: 0.15
Nodes (8): _clean(), profile_text(), Retriever, Toolbox, Cited, kitchen_line(), run(), test_kitchen_lines()

### Community 7 - "assistant_router.py"
Cohesion: 0.04
Nodes (18): get_session(), domain_error_handler(), DomainError, _message(), payload_too_large_handler(), Unauthorized, Unavailable, validation_error_handler() (+10 more)

### Community 8 - "Identity Use Cases"
Cohesion: 0.16
Nodes (21): Conflict, Forbidden, create_access_token(), verify_password(), _detach(), get_household(), get_me(), google_login() (+13 more)

### Community 9 - "get_calendar"
Cohesion: 0.11
Nodes (7): calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read(), storage_advice(), suggest()

### Community 10 - "test_vision.py"
Cohesion: 0.04
Nodes (43): Box, Opinion, FreshnessClassifier, ObjectDetector, needs_confirmation(), _box(), GeminiVisionInference, _probability() (+35 more)

### Community 11 - "application/shopping_ideas.py"
Cohesion: 0.06
Nodes (21): ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), clean(), context_text(), Idea, IdeaGuess (+13 more)

### Community 12 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.18
Nodes (6): freshness_routing.json (7 routed classes), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 13 - "advisory/application/use_cases.py"
Cohesion: 0.05
Nodes (36): AdvisoryRepository, calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read(), mark_read() (+28 more)

### Community 14 - "asyncio"
Cohesion: 0.08
Nodes (9): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), main(), test_a_kitchen_hears_only_its_own_changes(), leaf(), main() (+1 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.24
Nodes (6): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API

### Community 17 - "advisory/interfaces/router.py"
Cohesion: 0.21
Nodes (19): scale(), plan_week(), _suggestion(), ing(), CalendarDay, CalendarRead, IngredientRead, MealPlanRead (+11 more)

### Community 18 - "sqlalchemy"
Cohesion: 0.05
Nodes (17): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade() (+9 more)

### Community 20 - "datetime"
Cohesion: 0.06
Nodes (33): InvalidInput, NotFound, _check_section(), create_entry(), delete_entry(), history(), list_entries(), list_storage() (+25 more)

### Community 21 - "CookIdeas.tsx"
Cohesion: 0.07
Nodes (46): HealthCard(), CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), PEOPLE, round2() (+38 more)

### Community 22 - "HouseholdRepository"
Cohesion: 0.14
Nodes (4): delete_account(), join_household(), AccountData, HouseholdRepository

### Community 23 - "inventory/interfaces/router.py"
Cohesion: 0.05
Nodes (37): remind_now(), consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history(), entry_read(), get_summary() (+29 more)

### Community 24 - "send_message"
Cohesion: 0.12
Nodes (15): history_of(), title_of(), system_prompt(), _message(), send_message(), shopping_names(), ActionRead, ChatEvent (+7 more)

### Community 25 - "UUID"
Cohesion: 0.09
Nodes (16): analyse(), confirm_scan(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), DetectedFood (+8 more)

### Community 26 - "MealLog.tsx"
Cohesion: 0.13
Nodes (30): MealJourney(), amount(), DayRing(), isoDay(), MACROS, Macros(), MealLog(), pick() (+22 more)

### Community 27 - "KitchenSheet.tsx"
Cohesion: 0.23
Nodes (14): Feed(), KIND, Kitchen(), KitchenSheet(), fill(), Who(), ActivityLine, activityLines() (+6 more)

### Community 28 - "SqlScanRepository"
Cohesion: 0.14
Nodes (3): ScanItem, SqlScanRepository, _keep_crops()

### Community 29 - "API Body Serializers"
Cohesion: 0.18
Nodes (20): buildUrl(), createQuerySerializer(), QuerySerializer, ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode() (+12 more)

### Community 30 - "Part"
Cohesion: 0.27
Nodes (10): bin_(), board(), build(), corner_plant(), floor(), island(), Part, room() (+2 more)

### Community 32 - "API Client Types"
Cohesion: 0.13
Nodes (27): BuildUrlFn, ClientOptions, Config, CreateClientConfig, MethodFn, OmitKeys, Options, RequestFn (+19 more)

### Community 33 - "next"
Cohesion: 0.17
Nodes (13): CSP, nextConfig, SECURITY_HEADERS, metadata, PrivacyPage(), LanguageSwitch(), Privacy(), Locale (+5 more)

### Community 35 - "environment"
Cohesion: 0.04
Nodes (46): depends_on, env_file, environment, image, restart, volumes, depends_on, environment (+38 more)

### Community 36 - "SettingsSheet.tsx"
Cohesion: 0.10
Nodes (43): InstallApp(), InstallCard(), wasHidden(), Action(), run(), bodyOf(), keyBytes(), pushSubscribe() (+35 more)

### Community 37 - "Stock"
Cohesion: 0.09
Nodes (31): check(), Checked, clean(), CookIngredient, Dish, Kitchen, stock_key(), usable() (+23 more)

### Community 38 - "fixtures/index.ts"
Cohesion: 0.06
Nodes (8): allRoutes(), cookDish, cookIdeas, dishDraft, FIXTURE_DAY, pinDay(), readRoutes(), writeRoutes()

### Community 39 - "notification/interfaces/router.py"
Cohesion: 0.10
Nodes (9): enabled(), SqlPushSubscriptions, push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe() (+1 more)

### Community 40 - "ai.py"
Cohesion: 0.20
Nodes (4): GeminiEmbedder, get_embedder(), embed_with_retry(), main()

### Community 42 - "Assistant Guardrail (cited figures only, proposals not writes)"
Cohesion: 0.31
Nodes (6): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY)

### Community 43 - "API Client Runtime"
Cohesion: 0.14
Nodes (22): createClientConfig(), createClient(), ReqInit, CreateClientConfig, Client, checkForExistence(), createConfig(), createInterceptors() (+14 more)

### Community 44 - "ShoppingList.tsx"
Cohesion: 0.10
Nodes (34): HomePage(), KitchenCanvas, foodIcon(), Cart(), CartRow(), IdeaCard(), ShoppingSheet(), STEP (+26 more)

### Community 45 - "test_vision.py"
Cohesion: 0.10
Nodes (12): candidates(), choose(), decode(), letterbox(), merge_views(), nms(), probabilities(), _session() (+4 more)

### Community 46 - "useFoodStore.ts"
Cohesion: 0.05
Nodes (84): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), itemsIn(), sectionForZone(), sectionOf() (+76 more)

### Community 47 - "screens.test.tsx"
Cohesion: 0.05
Nodes (59): icons, manifest(), Providers(), registered, requestId, responseId, GET(), DeleteAccount() (+51 more)

### Community 48 - "inventory/infrastructure/repository.py"
Cohesion: 0.06
Nodes (9): Location, Section, BarcodeProduct, _entry(), _shopping(), SqlBarcodeCache, SqlEntryRepository, SqlStorageRepository (+1 more)

### Community 50 - "shopping_router.py"
Cohesion: 0.06
Nodes (25): get_idea_writer(), SqlIdeaRepository, add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead (+17 more)

### Community 51 - "inventory/domain/entities.py"
Cohesion: 0.05
Nodes (34): add_idea(), activity(), add_item(), barcode(), clear_bought(), delete_item(), _item(), list_items() (+26 more)

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.16
Nodes (12): check_reply(), _keeps(), _kinds(), plain_history(), Reply, visible_so_far(), test_a_list_that_lost_every_figure_loses_its_intro_and_says_why(), test_citations_are_renumbered_and_unknown_ones_dropped() (+4 more)

### Community 54 - "delete_accounts"
Cohesion: 0.06
Nodes (30): GoogleIdentity, _cell(), delete_accounts(), client(), _db_up(), test_health(), test_register_stock_consume_discard_summary(), _delete() (+22 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "devDependencies"
Cohesion: 0.09
Nodes (30): @react-three/fiber@^9.8.2, devDependencies, jsdom@^26.1.0, tailwindcss@^4, @tailwindcss/turbopack@^4, @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.14, @types/node@^22.20.7 (+22 more)

### Community 59 - "UserAccount"
Cohesion: 0.12
Nodes (7): Household, Member, new_invite_code(), normalize_code(), SqlHouseholdRepository, SqlUserRepository, _to_entity()

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.04
Nodes (67): Action, actionOf(), aim, BURNER, CameraRig(), enamelSheen(), ExploreControls(), FLAME (+59 more)

### Community 61 - "dependencies"
Cohesion: 0.11
Nodes (19): dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0, next@16.4.5, next-intl@^4.15.1, postprocessing@^6.39.6, react@19.3.0 (+11 more)

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.07
Nodes (35): publish(), delete_me(), _drop_photos(), google_login(), _household(), join_household(), leave_household(), login() (+27 more)

### Community 64 - "CLAUDE"
Cohesion: 0.16
Nodes (6): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Desktop layout (rail, top pill nav, 3D studio split), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums), create-next-app boilerplate README

### Community 66 - "linear"
Cohesion: 0.14
Nodes (10): checker(), gingham(), grain(), granite(), linear(), material(), noise(), normal_from() (+2 more)

### Community 67 - "theme.ts"
Cohesion: 0.14
Nodes (19): doto, metadata, RootLayout(), sans, viewport, applyTheme(), BAR, currentTheme() (+11 more)

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "Recognition bounded context (inference jobs, HITL correction)"
Cohesion: 0.22
Nodes (4): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys), Anti-overload limits (daily scan/chat quotas, per-IP rate limits, inference concurrency)

### Community 70 - "AGENTS"
Cohesion: 0.20
Nodes (3): 6. Rendering Performance (MEDIUM), next/script, SVGO

### Community 71 - "AGENTS"
Cohesion: 0.25
Nodes (3): better-all library, 1. Eliminating Waterfalls (CRITICAL), React Suspense

### Community 73 - "bake_lightmap"
Cohesion: 0.20
Nodes (5): bake_lightmap(), lightmap_uvs(), meshes(), srgb(), texture()

### Community 74 - "useFoodState"
Cohesion: 0.14
Nodes (14): catalogListItems(), inventoryConsumeEntry(), inventoryCreateEntry(), inventoryDeleteEntry(), inventoryDiscardEntry(), inventoryUpdateEntry(), catalogListItemsOptions(), catalogListItemsQueryKey() (+6 more)

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 77 - "seed_demo.py"
Cohesion: 0.14
Nodes (10): hash_password(), main(), report(), seed(), accounts(), at(), main(), stock() (+2 more)

### Community 78 - "AppShell.tsx"
Cohesion: 0.09
Nodes (49): PauseWhenCovered(), ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton() (+41 more)

### Community 79 - "core/gemini.py"
Cohesion: 0.06
Nodes (20): ask_json(), _chain(), client(), is_overloaded(), is_rate_limited(), shrink(), DishGuess, DishList (+12 more)

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 82 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9, eslint-config-next@16.4.5, eslint, eslint-config-next

### Community 83 - "test_assistant_agent.py"
Cohesion: 0.08
Nodes (14): Chats, NoStock, Recorder, Talker, test_agent_runs_tools_and_answers_after_the_last_round(), call(), go(), test_kitchen_and_summary_reach_the_prompt_before_the_question() (+6 more)

### Community 84 - "SFG Setup & Run Guide"
Cohesion: 0.22
Nodes (6): backend/Dockerfile (API image, no .env baked in), pnpm gen:api (OpenAPI -> TypeScript client), PostgreSQL dev DB via docker-compose (pgvector/pgvector:pg16), scripts.seed_data (demo account, 23-item catalog, 9 recipes), SFG Setup & Run Guide, Common errors & troubleshooting

### Community 85 - "with"
Cohesion: 0.12
Nodes (16): with, build-args, cache, cache-dependency-path, cache-from, cache-to, context, enable-cache (+8 more)

### Community 87 - "queryKeySerializer.gen"
Cohesion: 0.48
Nodes (6): isPlainObject(), JsonValue, queryKeyJsonReplacer(), serializeQueryKeyValue(), serializeSearchParams(), stringifyToJsonValue()

### Community 90 - "Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)"
Cohesion: 0.29
Nodes (5): Identity bounded context (OAuth2/JWT, Google login, Household, consent), Inventory bounded context (zones, urgency sort, outcome logging), Notification bounded context (Web Push VAPID, Email reminders), Backend Tech Standards (Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 async), Alembic migration workflow

### Community 91 - "test_assistant_rules.py"
Cohesion: 0.33
Nodes (4): nutrients_of(), parse(), read(), test_fooddata_parser_keeps_known_nutrients_per_100_g()

### Community 92 - "jpeg_with_gps"
Cohesion: 0.08
Nodes (14): LocalImageStorage, client(), test_meal_photo_to_daily_log(), test_meal_type_photo_and_summary(), client(), _gemini_with(), jpeg_with_gps(), _Overloaded (+6 more)

### Community 93 - "pnpm-workspace"
Cohesion: 0.33
Nodes (5): allowBuilds, @parcel/watcher, sharp, @swc/core, unrs-resolver

### Community 94 - "setup.ts"
Cohesion: 0.13
Nodes (3): FakeEventSource, noCanvas, NoopObserver

### Community 97 - "scan-sample"
Cohesion: 0.67
Nodes (4): Demo Scan Sample Image (3D kitchen scene), Fruit Bowl (orange, lemon, red tomato/apple), Stylized Green Kitchen Scene, Pastry / Cake with Strawberry

### Community 101 - "KitchenAssistant.tsx"
Cohesion: 0.22
Nodes (16): KitchenAssistant(), select(), send(), Pending, readActive(), Reply(), withoutCitations(), writeActive() (+8 more)

### Community 102 - "cook_router.py"
Cohesion: 0.09
Nodes (23): get_cook_writer(), _dish(), _json(), SqlCookRepository, CookIdea, ask_cook_ideas(), cook_meal_draft(), cook_week() (+15 more)

### Community 103 - "badge-96"
Cohesion: 0.67
Nodes (3): Notification Badge Icon (96px white leaf), Leaf Motif (fresh food symbol), PWA Push Notification Badge

### Community 104 - "icon-512"
Cohesion: 0.67
Nodes (3): SFG PWA App Icon 512px (lime leaf on dark rounded square), Leaf Motif (freshness symbol), Lime-on-Dark Brand Palette

### Community 105 - "kitchen_lightmap"
Cohesion: 0.67
Nodes (3): Kitchen Baked Lightmap Texture Atlas, Baked Window Light Shadows, Packed UV Islands (Kitchen Meshes)

### Community 113 - "PayloadTooLarge"
Cohesion: 0.16
Nodes (5): BodyLimitMiddleware, counted(), max_body(), _refuse(), PayloadTooLarge

### Community 131 - "foodkeeper.py"
Cohesion: 0.15
Nodes (11): StorageWindow, to_days(), _number(), parse(), records(), _row(), _window(), client() (+3 more)

### Community 148 - "assistant_ai.py"
Cohesion: 0.10
Nodes (6): get_assistant(), LangChainAssistant, _messages(), State, _text(), _tool()

### Community 149 - "answer"
Cohesion: 0.13
Nodes (8): answer(), AssistantModel, ChatStore, Done, NutritionSearch, refresh_summary(), ShoppingList, with_context()

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.22
Nodes (6): formDataBodySerializer, jsonBodySerializer, QuerySerializerOptionsObject, urlSearchParamsBodySerializer, ArrayStyle, ObjectStyle

### Community 178 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 179 - "recognition/interfaces/router.py"
Cohesion: 0.09
Nodes (16): list_catalog_items(), CatalogItem, SqlCatalogRepository, create_scan(), get_scan(), list_scans(), _match(), _read() (+8 more)

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "rate_limit.py"
Cohesion: 0.15
Nodes (6): TooManyRequests, bucket(), Limit, RateLimitMiddleware, _quota(), test_limit_counts_per_key_and_resets_after_the_window()

### Community 193 - "meals_router.py"
Cohesion: 0.06
Nodes (23): SqlMealRepository, DishDraftRead, DraftIngredientRead, FoodRead, MealCreate, MealDayRead, MealIngredientIn, MealIngredientRead (+15 more)

### Community 194 - "cabinets"
Cohesion: 0.14
Nodes (11): bottle(), broccoli(), cabinets(), can(), carton(), fridge(), glass_jar(), handle() (+3 more)

### Community 195 - "open_shelves"
Cohesion: 0.29
Nodes (4): herb(), open_shelves(), plant(), pot()

### Community 206 - "sqlalchemy"
Cohesion: 0.07
Nodes (34): Base, created_at(), one_of(), UUIDPk, ChatMessage, ChatSummary, FoodKnowledgeChunk, MealLog (+26 more)

### Community 214 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

### Community 217 - "cabinets"
Cohesion: 0.33
Nodes (5): cabinets(), front_x(), front_z(), knob(), range_()

### Community 246 - "reactions.ts"
Cohesion: 0.17
Nodes (16): three@^0.187.0, at, bounce(), box, busy(), Draw, part(), prepare() (+8 more)

### Community 247 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, jobs, name, on, pull_request, push (+1 more)

### Community 249 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, gen:api, lint, openapi:export, start, test (+1 more)

### Community 255 - "meals.py"
Cohesion: 0.15
Nodes (8): portion(), same_food(), streak(), total(), _words(), test_a_match_must_name_the_same_food(), test_portion_and_total_come_from_usda_per_100g(), test_streak_counts_days_in_a_row_up_to_today()

### Community 269 - "Deploy Smart Food Guardian lên VPS"
Cohesion: 0.22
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

### Community 274 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, id, name, run, uses

### Community 275 - "frontend"
Cohesion: 0.33
Nodes (6): defaults, run, defaults, runs-on, frontend, working-directory

### Community 277 - "env"
Cohesion: 0.40
Nodes (5): HOST, SSH_KEY, TOKEN, USER, env

## Knowledge Gaps
- **56 isolated node(s):** `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge`, `Leaf Motif (freshness symbol)`, `Lime-on-Dark Brand Palette` (+51 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1302 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **94 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `CLAUDE` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.379) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SqlEntryRepository` (e.g. with `User` and `Entry`) actually correct?**
  _`SqlEntryRepository` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _56 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.01809879618098796 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `CLAUDE` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.379) - this node is a cross-community bridge._
- **Should `Generated SDK Calls A` be split into smaller, more focused modules?**
  _Cohesion score 0.01236571605224515 - nodes in this community are weakly interconnected._
- **Why does `react` connect `react` to `theme.ts`, `SettingsSheet.tsx`, `KitchenAssistant.tsx`, `ShoppingList.tsx`, `useFoodStore.ts`, `screens.test.tsx`, `AppShell.tsx`, `CookIdeas.tsx`, `devDependencies`, `MealLog.tsx`, `KitchenSheet.tsx`, `KitchenScene.tsx`, `dependencies`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._