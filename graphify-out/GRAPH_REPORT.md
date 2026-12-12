# Graph Report - apps  (2026-12-13)

## Corpus Check
- 409 files · ~402,301 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 48 file(s) not represented in the graph (top: .glb 26, (none) 10, .blend 4)

## Summary
- 4692 nodes · 12910 edges · 240 communities (117 shown, 123 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 553 edges (avg confidence: 0.88)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `2f96b177`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- Generated SDK Calls A
- draco_wasm_wrapper.js
- build_kitchen_scene.py
- KitchenSheet.tsx
- AIScanner.tsx
- Toolbox
- plan_router.py
- Identity Use Cases
- advisory/interfaces/router.py
- tiered.py
- MealLog.tsx
- Food Safety Guardrail (Rule 4.1)
- advisory/application/use_cases.py
- health
- React Best Practices Skill
- HouseholdRepository
- dependencies
- sqlalchemy
- test_assistant_agent.py
- inventory/application/use_cases.py
- InvalidInput
- asyncio
- SqlEntryRepository
- application/assistant.py
- recognition/interfaces/router.py
- WeekPanes.tsx
- fixtures/index.ts
- UUID
- API Body Serializers
- cabinets
- API Client Types
- i18n.tsx
- SqlAdvisoryRepository
- environment
- SqlPlanRepository
- notifications.py
- screens.test.tsx
- notification/interfaces/router.py
- exceptions.py
- test_food_just_added_or_changed_is_told_at_once
- Assistant Guardrail (cited figures only, proposals not writes)
- API Client Runtime
- Part
- FridgeFoods.tsx
- useFoodStore.ts
- SettingsSheet.tsx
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
- SqlCatalogRepository
- identity/interfaces/router.py
- AGENTS
- CLAUDE
- SqlBarcodeCache
- linear
- ._graph
- params.gen
- CookIdeas.tsx
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- useFoodState
- AGENTS
- Any
- seed_demo.py
- AppShell.tsx
- scripts
- AGENTS
- server-cache-lru
- open_shelves
- Chats
- SFG Setup & Run Guide
- with
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- Skeleton.tsx
- foodModels.ts
- test_limits.py
- pnpm-workspace
- NoopObserver
- rendering-resource-hints
- scan-sample
- rendering-hoist-jsx
- rendering-svg-precision
- LangChainAssistant
- cook_router.py
- badge-96
- icon-512
- freshness_score
- CLAUDE
- household_events
- cook_router.py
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
- assistant_ai.py
- SqlAccountData
- test_plan.py
- dropped
- gen_vapid.py
- SqlMealRepository
- Part
- bodySerializer.gen.ts
- fridge
- recognition/interfaces/schemas.py
- get_current_user_id
- assistant_router.py
- 2-Tier AI Architecture for Fresh Food
- bake_lightmap
- build_kitchen_scene_v3.py
- Recognition bounded context (inference jobs, HITL correction)
- make_icons.py
- Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)
- UUID
- d24a95d8b665_backfill_shopping_aisles.py
- Settings
- FakeReader
- linear
- cabinets
- Source
- KitchenAssistant.tsx
- Dish
- ci.yml
- Deploy Smart Food Guardian lên VPS
- env
- deploy
- postgres
- steps
- frontend
- env
- setup_vps.sh

## God Nodes (most connected - your core abstractions)
1. `useSceneStore` - 57 edges
2. `react` - 50 edges
3. `SqlEntryRepository` - 49 edges
4. `motionDuration()` - 44 edges
5. `NotFound` - 42 edges
6. `SqlAdvisoryRepository` - 42 edges
7. `useFoodStore()` - 41 edges
8. `delete_accounts()` - 41 edges
9. `createQueryKey()` - 40 edges
10. `Base` - 39 edges

## Surprising Connections (you probably didn't know these)
- `Scanning & Human-in-the-Loop UX (UC1, UC11)` --conceptually_related_to--> `Recognition bounded context (inference jobs, HITL correction)`  [INFERRED]
  frontend/CLAUDE.md → backend/CLAUDE.md
- `test_tiles_cover_the_photo_and_merge_cut_boxes()` --indirect_call--> `tiles()`  [INFERRED]
  backend/tests/test_vision.py → frontend/scripts/build_kitchen_scene.py
- `Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector)` --references--> `USDA FoodKeeper`  [EXTRACTED]
  frontend/DESIGN.md → CLAUDE.md
- `Recognition bounded context (inference jobs, HITL correction)` --shares_data_with--> `freshness_assessments table`  [EXTRACTED]
  backend/CLAUDE.md → CLAUDE.md
- `backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys)` --implements--> `Zero Hardcoded Configs (pydantic-settings, /api/v1/health)`  [INFERRED]
  README.md → backend/CLAUDE.md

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

## Communities (240 total, 123 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.01
Nodes (399): client, advisoryCalculatePredictions(), advisoryMarkAllNotificationsRead(), advisoryMarkNotificationRead(), assistantCreateConversation(), assistantDeleteConversation(), authRegister(), cookArrange() (+391 more)

### Community 1 - "Generated SDK Calls A"
Cohesion: 0.01
Nodes (239): advisoryGetCalendar(), advisoryListNotifications(), advisoryStorageAdvice(), assistantGetConversation(), assistantListConversations(), authGoogleLogin(), authLogin(), authLogout() (+231 more)

### Community 2 - "draco_wasm_wrapper.js"
Cohesion: 0.07
Nodes (26): A(), B(), C(), D(), E(), f(), e(), G() (+18 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.05
Nodes (29): b3(), bake_lightmap(), bin_(), board(), build(), cabinets(), corner_plant(), floor() (+21 more)

### Community 4 - "KitchenSheet.tsx"
Cohesion: 0.15
Nodes (22): DeleteAccount(), Feed(), KIND, Kitchen(), KitchenSheet(), Change, KitchenSync(), fill() (+14 more)

### Community 5 - "AIScanner.tsx"
Cohesion: 0.06
Nodes (79): metadata, NotFoundPage(), Filter, FILTERS, InventoryList(), Row(), STATUS, AIScanner() (+71 more)

### Community 6 - "Toolbox"
Cohesion: 0.11
Nodes (5): _clean(), Toolbox, Cited, describe(), FoodKeeperRetriever

### Community 7 - "plan_router.py"
Cohesion: 0.08
Nodes (26): AiDishRequest, arrange(), ArrangedRead, ArrangeRequest, ask_one_dish(), CookedRequest, _eaten(), EatenDishRead (+18 more)

### Community 8 - "Identity Use Cases"
Cohesion: 0.17
Nodes (19): Conflict, _detach(), get_household(), get_me(), google_login(), join_household(), leave_household(), _new_account() (+11 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.10
Nodes (28): scale(), get_embedder(), calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read(), plan_week() (+20 more)

### Community 10 - "tiered.py"
Cohesion: 0.03
Nodes (52): FreshnessClassifier, _box(), GeminiVisionInference, _probability(), to_detections(), get_inference(), MockVisionInference, candidates() (+44 more)

### Community 11 - "MealLog.tsx"
Cohesion: 0.15
Nodes (24): MealJourney(), amount(), DayRing(), MACROS, Macros(), MealLog(), MealRow(), newId() (+16 more)

### Community 12 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.18
Nodes (6): freshness_routing.json (7 routed classes), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 13 - "advisory/application/use_cases.py"
Cohesion: 0.09
Nodes (25): AdvisoryRepository, calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read(), mark_read() (+17 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "HouseholdRepository"
Cohesion: 0.15
Nodes (3): delete_account(), AccountData, HouseholdRepository

### Community 17 - "dependencies"
Cohesion: 0.10
Nodes (21): dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0, next@16.4.5, next-intl@^4.15.1, postprocessing@^6.39.6, react@19.3.0 (+13 more)

### Community 18 - "sqlalchemy"
Cohesion: 0.04
Nodes (18): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade() (+10 more)

### Community 19 - "test_assistant_agent.py"
Cohesion: 0.16
Nodes (9): NoStock, Recorder, Talker, test_kitchen_and_summary_reach_the_prompt_before_the_question(), go(), test_the_stream_never_sends_an_unchecked_figure(), go(), test_week_menu_is_part_of_the_kitchen_source() (+1 more)

### Community 20 - "inventory/application/use_cases.py"
Cohesion: 0.08
Nodes (24): NotFound, _check_section(), create_entry(), delete_entry(), history(), list_entries(), list_storage(), NewEntry (+16 more)

### Community 21 - "InvalidInput"
Cohesion: 0.20
Nodes (10): InvalidInput, advice(), take(), zone_of(), entry(), test_expiring_soon_window(), test_no_day_count_for_semi_fresh_or_rotten(), test_take_partial_and_limits() (+2 more)

### Community 22 - "asyncio"
Cohesion: 0.04
Nodes (20): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), stream(), ask_json(), client(), shrink() (+12 more)

### Community 23 - "SqlEntryRepository"
Cohesion: 0.06
Nodes (40): remind_now(), SqlEntryRepository, SqlStorageRepository, consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history() (+32 more)

### Community 24 - "application/assistant.py"
Cohesion: 0.07
Nodes (19): _chain(), is_overloaded(), is_rate_limited(), answer(), AssistantModel, ChatStore, Done, history_of() (+11 more)

### Community 25 - "recognition/interfaces/router.py"
Cohesion: 0.04
Nodes (28): analyse(), confirm_scan(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), Box (+20 more)

### Community 26 - "WeekPanes.tsx"
Cohesion: 0.07
Nodes (86): Day(), DOT, ExpiryCalendar(), Gone(), Key(), NOTHING, ACT_KIND, ActionCard() (+78 more)

### Community 27 - "fixtures/index.ts"
Cohesion: 0.05
Nodes (8): cookDish, cookIdeas, cookPlan, dishDraft, eaten, FIXTURE_DAY, salt, writeRoutes()

### Community 28 - "UUID"
Cohesion: 0.07
Nodes (17): activity(), add_item(), clear_bought(), delete_item(), _item(), list_items(), suggestions(), update_item() (+9 more)

### Community 29 - "API Body Serializers"
Cohesion: 0.20
Nodes (18): createQuerySerializer(), ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode(), separatorObjectExplode(), serializeArrayParam() (+10 more)

### Community 30 - "cabinets"
Cohesion: 0.14
Nodes (11): bottle(), broccoli(), cabinets(), can(), carton(), fridge(), glass_jar(), handle() (+3 more)

### Community 32 - "API Client Types"
Cohesion: 0.13
Nodes (22): API_URL, createClientConfig(), CreateClientConfig, BuildUrlFn, Client, ClientOptions, Config, CreateClientConfig (+14 more)

### Community 33 - "i18n.tsx"
Cohesion: 0.07
Nodes (34): CSP, nextConfig, SECURITY_HEADERS, zustand@^5.1.0, metadata, PrivacyPage(), LanguageSwitch(), Privacy() (+26 more)

### Community 34 - "SqlAdvisoryRepository"
Cohesion: 0.13
Nodes (3): SqlAdvisoryRepository, Notification, main()

### Community 35 - "environment"
Cohesion: 0.04
Nodes (46): depends_on, env_file, environment, image, restart, volumes, depends_on, environment (+38 more)

### Community 36 - "SqlPlanRepository"
Cohesion: 0.10
Nodes (7): _coming(), kitchen_of(), meals_of_food(), menu_of(), SqlPlanRepository, raise_reminders(), test_yesterdays_dinner_confirmed_the_morning_after()

### Community 37 - "notifications.py"
Cohesion: 0.17
Nodes (10): digest(), Due, due(), just_reached(), with_meal(), test_notifications_are_hard_coded_by_state(), test_recheck_reminder_replaces_use_soon_when_stale(), test_a_reminder_names_the_meal() (+2 more)

### Community 38 - "screens.test.tsx"
Cohesion: 0.04
Nodes (60): doto, metadata, RootLayout(), sans, viewport, icons, manifest(), Providers() (+52 more)

### Community 39 - "notification/interfaces/router.py"
Cohesion: 0.10
Nodes (9): enabled(), SqlPushSubscriptions, push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe() (+1 more)

### Community 40 - "exceptions.py"
Cohesion: 0.12
Nodes (11): add_idea(), ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), clean(), context_text(), Idea (+3 more)

### Community 42 - "Assistant Guardrail (cited figures only, proposals not writes)"
Cohesion: 0.31
Nodes (6): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY)

### Community 43 - "API Client Runtime"
Cohesion: 0.18
Nodes (19): createClient(), ReqInit, buildUrl(), checkForExistence(), createConfig(), createInterceptors(), defaultHeaders, defaultQuerySerializer (+11 more)

### Community 44 - "Part"
Cohesion: 0.27
Nodes (10): bin_(), board(), build(), corner_plant(), floor(), island(), Part, room() (+2 more)

### Community 45 - "FridgeFoods.tsx"
Cohesion: 0.23
Nodes (13): Slot, DRACO, Food(), FridgeFoods(), kitchenParts(), KitchenParts, Part, partName() (+5 more)

### Community 46 - "useFoodStore.ts"
Cohesion: 0.09
Nodes (42): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), itemsIn(), sectionForZone(), sectionOf() (+34 more)

### Community 47 - "SettingsSheet.tsx"
Cohesion: 0.08
Nodes (53): InstallApp(), InstallCard(), wasHidden(), bodyOf(), keyBytes(), pushSubscribe(), PushToggle(), sameKey() (+45 more)

### Community 48 - "inventory/infrastructure/repository.py"
Cohesion: 0.05
Nodes (39): Base, created_at(), one_of(), UUIDPk, get_session(), FoodKnowledgeChunk, NutritionFood, PlannedMeal (+31 more)

### Community 50 - "shopping_router.py"
Cohesion: 0.06
Nodes (28): get_idea_writer(), add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead, list_ideas() (+20 more)

### Community 51 - "inventory/domain/entities.py"
Cohesion: 0.07
Nodes (27): barcode(), BarcodeLookup, CategoryOutcome, MemberOutcome, OutcomeRow, WastedFood, WasteReport, WeekOutcome (+19 more)

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.11
Nodes (16): check_reply(), _keeps(), _kinds(), plain_history(), Reply, visible_so_far(), nutrients_of(), parse() (+8 more)

### Community 54 - "delete_accounts"
Cohesion: 0.09
Nodes (20): MealLog, delete_accounts(), events(), FakeAssistant, test_shelf_life_calendar_reminders_recipes_assistant(), _delete(), _id(), test_alone_everything_goes() (+12 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "devDependencies"
Cohesion: 0.07
Nodes (35): eslintConfig, devDependencies, eslint@^9, eslint-config-next@16.4.5, @hey-api/openapi-ts@^0.99.0, jsdom@^26.1.0, tailwindcss@^4, @tailwindcss/turbopack@^4 (+27 more)

### Community 59 - "UserAccount"
Cohesion: 0.13
Nodes (6): Household, Member, new_invite_code(), SqlHouseholdRepository, SqlUserRepository, _to_entity()

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.06
Nodes (38): Action, actionOf(), aim, BAKED_LIGHT, flat, foodOf(), from, GARDEN_NIGHT (+30 more)

### Community 61 - "SqlCatalogRepository"
Cohesion: 0.28
Nodes (6): list_catalog_items(), list_categories(), CatalogItem, Category, CatalogRepository, SqlCatalogRepository

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.07
Nodes (34): publish(), delete_me(), _drop_photos(), google_login(), _household(), join_household(), leave_household(), login() (+26 more)

### Community 64 - "CLAUDE"
Cohesion: 0.16
Nodes (6): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Desktop layout (rail, top pill nav, 3D studio split), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums), create-next-app boilerplate README

### Community 66 - "linear"
Cohesion: 0.14
Nodes (10): checker(), gingham(), grain(), granite(), linear(), material(), noise(), normal_from() (+2 more)

### Community 67 - "._graph"
Cohesion: 0.21
Nodes (3): _text(), _tool(), run()

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "CookIdeas.tsx"
Cohesion: 0.12
Nodes (27): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), PEOPLE, round2(), SaveButton() (+19 more)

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
Cohesion: 0.12
Nodes (10): hash_password(), main(), report(), seed(), accounts(), at(), main(), stock() (+2 more)

### Community 78 - "AppShell.tsx"
Cohesion: 0.07
Nodes (57): CameraRig(), ExploreControls(), HomeOrbit(), KitchenScene(), PauseWhenCovered(), shiftX(), ApiStatus(), AppShell() (+49 more)

### Community 79 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, gen:api, lint, openapi:export, start, test (+1 more)

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 82 - "open_shelves"
Cohesion: 0.29
Nodes (4): herb(), open_shelves(), plant(), pot()

### Community 84 - "SFG Setup & Run Guide"
Cohesion: 0.22
Nodes (6): backend/Dockerfile (API image, no .env baked in), pnpm gen:api (OpenAPI -> TypeScript client), PostgreSQL dev DB via docker-compose (pgvector/pgvector:pg16), scripts.seed_data (demo account, 23-item catalog, 9 recipes), SFG Setup & Run Guide, Common errors & troubleshooting

### Community 85 - "with"
Cohesion: 0.12
Nodes (16): with, build-args, cache, cache-dependency-path, cache-from, cache-to, context, enable-cache (+8 more)

### Community 87 - "queryKeySerializer.gen"
Cohesion: 0.48
Nodes (6): isPlainObject(), JsonValue, queryKeyJsonReplacer(), serializeQueryKeyValue(), serializeSearchParams(), stringifyToJsonValue()

### Community 90 - "Skeleton.tsx"
Cohesion: 0.15
Nodes (21): HomePage(), KitchenCanvas, AuthGate(), Field(), GoogleButton(), Gsi, SignInScreen(), Bone() (+13 more)

### Community 91 - "foodModels.ts"
Cohesion: 0.12
Nodes (16): Area, areasOf(), BY_CATEGORY, CRISPERS, DOOR_BINS, FOOD_MODELS, FoodModel, FREEZER (+8 more)

### Community 92 - "test_limits.py"
Cohesion: 0.12
Nodes (11): clean_image(), crop(), test_crop_is_the_padded_box(), test_history_recheck_and_category(), test_oversized_bodies_are_refused_with_413(), test_photos_are_resized_to_1920(), test_unit_whitelist_matches_the_database_check(), test_units_quantities_and_paging() (+3 more)

### Community 93 - "pnpm-workspace"
Cohesion: 0.33
Nodes (5): allowBuilds, @parcel/watcher, sharp, @swc/core, unrs-resolver

### Community 94 - "NoopObserver"
Cohesion: 0.13
Nodes (3): FakeEventSource, noCanvas, NoopObserver

### Community 97 - "scan-sample"
Cohesion: 0.67
Nodes (4): Demo Scan Sample Image (3D kitchen scene), Fruit Bowl (orange, lemon, red tomato/apple), Stylized Green Kitchen Scene, Pastry / Cake with Strawberry

### Community 101 - "LangChainAssistant"
Cohesion: 0.33
Nodes (5): get_assistant(), LangChainAssistant, test_agent_runs_tools_and_answers_after_the_last_round(), call(), go()

### Community 102 - "cook_router.py"
Cohesion: 0.08
Nodes (26): stock_key(), usable(), Stock, get_cook_writer(), _dish(), ingredient_json(), ingredients_of(), SqlCookRepository (+18 more)

### Community 103 - "badge-96"
Cohesion: 0.67
Nodes (3): Notification Badge Icon (96px white leaf), Leaf Motif (fresh food symbol), PWA Push Notification Badge

### Community 104 - "icon-512"
Cohesion: 0.67
Nodes (3): SFG PWA App Icon 512px (lime leaf on dark rounded square), Leaf Motif (freshness symbol), Lime-on-Dark Brand Palette

### Community 113 - "cook_router.py"
Cohesion: 0.04
Nodes (28): BodyLimitMiddleware, counted(), max_body(), _refuse(), domain_error_handler(), _message(), payload_too_large_handler(), PayloadTooLarge (+20 more)

### Community 131 - "test_advisory_rules.py"
Cohesion: 0.09
Nodes (25): Ingredient, FoodKeeperRecord, match_record(), _plain(), predict(), StorageWindow, suggest_zone(), to_days() (+17 more)

### Community 148 - "assistant_ai.py"
Cohesion: 0.14
Nodes (3): _messages(), State, system_prompt()

### Community 151 - "test_plan.py"
Cohesion: 0.12
Nodes (22): check(), Checked, Kitchen, empty_slots(), fill(), late(), lay(), Meal (+14 more)

### Community 171 - "SqlMealRepository"
Cohesion: 0.05
Nodes (25): portion(), streak(), total(), DishIngredient, SqlMealRepository, DishDraftRead, DraftIngredientRead, FoodRead (+17 more)

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.13
Nodes (17): Auth, AuthToken, BodySerializer, formDataBodySerializer, jsonBodySerializer, QuerySerializer, QuerySerializerOptions, QuerySerializerOptionsObject (+9 more)

### Community 178 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 179 - "recognition/interfaces/schemas.py"
Cohesion: 0.26
Nodes (10): _match(), _read(), BoxRead, ConfirmItem, ConfirmRequest, ConfirmResponse, OpinionRead, ScanItemRead (+2 more)

### Community 184 - "get_current_user_id"
Cohesion: 0.08
Nodes (11): get_current_household_id(), get_current_user_id(), DomainError, Forbidden, Unauthorized, create_access_token(), read_access_token(), verify_password() (+3 more)

### Community 185 - "assistant_router.py"
Cohesion: 0.06
Nodes (21): SqlAssistantRepository, _words(), ChatConversation, ChatMessage, ChatSummary, create_conversation(), delete_conversation(), get_conversation() (+13 more)

### Community 186 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.24
Nodes (6): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "Recognition bounded context (inference jobs, HITL correction)"
Cohesion: 0.22
Nodes (4): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys), Anti-overload limits (daily scan/chat quotas, per-IP rate limits, inference concurrency)

### Community 191 - "make_icons.py"
Cohesion: 0.36
Nodes (3): leaf(), main(), tile()

### Community 192 - "Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)"
Cohesion: 0.29
Nodes (5): Identity bounded context (OAuth2/JWT, Google login, Household, consent), Inventory bounded context (zones, urgency sort, outcome logging), Notification bounded context (Web Push VAPID, Email reminders), Backend Tech Standards (Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 async), Alembic migration workflow

### Community 196 - "UUID"
Cohesion: 0.08
Nodes (4): Section, _entries(), _entry(), _shopping()

### Community 214 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

### Community 217 - "cabinets"
Cohesion: 0.33
Nodes (5): cabinets(), front_x(), front_z(), knob(), range_()

### Community 227 - "Source"
Cohesion: 0.18
Nodes (5): kitchen_line(), Source, test_kitchen_lines(), test_semantic_fallback_needs_a_close_foodkeeper_chunk(), search()

### Community 228 - "KitchenAssistant.tsx"
Cohesion: 0.13
Nodes (27): BarcodeAdd(), Detector, DetectorClass, detectorClass(), noop(), validGtin(), Action(), run() (+19 more)

### Community 233 - "Dish"
Cohesion: 0.08
Nodes (18): Unavailable, clean(), CookIngredient, Dish, harmful(), _allergic(), DishGuess, DishList (+10 more)

### Community 247 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, jobs, name, on, pull_request, push (+1 more)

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
- **54 isolated node(s):** `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge`, `Leaf Motif (freshness symbol)`, `Lime-on-Dark Brand Palette` (+49 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1408 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **123 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `CLAUDE` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.349) - this node is a cross-community bridge._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.0122369241094971 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `CLAUDE` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.348) - this node is a cross-community bridge._
- **Should `Generated SDK Calls A` be split into smaller, more focused modules?**
  _Cohesion score 0.011645746164574616 - nodes in this community are weakly interconnected._
- **Why does `react` connect `AIScanner.tsx` to `i18n.tsx`, `WeekPanes.tsx`, `KitchenAssistant.tsx`, `CookIdeas.tsx`, `screens.test.tsx`, `KitchenSheet.tsx`, `MealLog.tsx`, `FridgeFoods.tsx`, `useFoodStore.ts`, `AppShell.tsx`, `SettingsSheet.tsx`, `dependencies`, `devDependencies`, `Skeleton.tsx`, `KitchenScene.tsx`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Should `draco_wasm_wrapper.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06963645673323093 - nodes in this community are weakly interconnected._