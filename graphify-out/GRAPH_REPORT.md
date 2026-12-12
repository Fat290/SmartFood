# Graph Report - apps  (2026-12-12)

## Corpus Check
- 401 files · ~378,259 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 48 file(s) not represented in the graph (top: .glb 26, (none) 10, .blend 4)

## Summary
- 4389 nodes · 11778 edges · 248 communities (134 shown, 114 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 627 edges (avg confidence: 0.89)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `d262d48f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- Generated SDK Calls A
- draco_wasm_wrapper.js
- build_kitchen_scene.py
- assistant_schemas.py
- AIScanner.tsx
- Toolbox
- publish
- Identity Use Cases
- advisory/interfaces/router.py
- test_vision.py
- ideas_router.py
- Food Safety Guardrail (Rule 4.1)
- advisory/application/use_cases.py
- health
- React Best Practices Skill
- cook_ai.py
- inventory/interfaces/router.py
- sqlalchemy
- GeminiVisionInference
- inventory/application/use_cases.py
- HomePanel.tsx
- Entry
- inventory/interfaces/router.py
- application/assistant.py
- UUID
- MealLog.tsx
- fixtures/index.ts
- UUID
- API Body Serializers
- build_kitchen_scene_v2.py
- API Client Types
- i18n.tsx
- SqlAdvisoryRepository
- environment
- SettingsSheet.tsx
- test_advisory_rules.py
- screens.test.tsx
- notification/interfaces/router.py
- exceptions.py
- test_food_just_added_or_changed_is_told_at_once
- Assistant Guardrail (cited figures only, proposals not writes)
- API Client Runtime
- inventory/domain/repositories.py
- test_vision.py
- useFoodStore.ts
- SettingsSheet.tsx
- inventory/infrastructure/repository.py
- AGENTS
- shopping_router.py
- application/shopping.py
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
- google.py
- linear
- theme.ts
- params.gen
- CookIdeas.tsx
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- sdk.gen.ts
- AGENTS
- SqlAssistantRepository
- seed_demo.py
- AppShell.tsx
- meals_router.py
- AGENTS
- server-cache-lru
- ai/__init__.py
- test_assistant_agent.py
- SFG Setup & Run Guide
- with
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- SignIn.tsx
- foodModels.ts
- storage.py
- pnpm-workspace
- NoopObserver
- rendering-resource-hints
- scan-sample
- rendering-hoist-jsx
- rendering-svg-precision
- rate_limit.py
- cook_router.py
- badge-96
- icon-512
- ShoppingList.tsx
- CLAUDE
- household_events
- PayloadTooLarge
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
- SqlCatalogRepository
- SqlAccountData
- _json
- meal_ai.py
- delete_account
- dropped
- gen_vapid.py
- test_delete_account.py
- Part
- bodySerializer.gen.ts
- fridge
- recognition/interfaces/router.py
- SqlBarcodeCache
- deps.py
- list_conversations
- 2-Tier AI Architecture for Fresh Food
- bake_lightmap
- send_message
- build_kitchen_scene_v3.py
- Recognition bounded context (inference jobs, HITL correction)
- make_icons.py
- Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)
- meals_router.py
- meals.py
- clean_image
- SqlEntryRepository
- merged
- d24a95d8b665_backfill_shopping_aisles.py
- Settings
- SqlScanRepository
- FakeReader
- linear
- cabinets
- bake_lightmap
- b3
- dataclasses
- BarcodeAdd.tsx
- generated/client.gen.ts
- NutritionFood
- test_store_crops_saves_each_corrected_item
- CloudinaryImageStorage
- test_shopping.py
- .nutrition
- FridgeFoods.tsx
- ci.yml
- scripts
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
2. `react` - 49 edges
3. `useSceneStore` - 48 edges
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

## Communities (248 total, 114 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.02
Nodes (223): assistantGetConversation(), cookListCookIdeas(), householdsHouseholdEvents(), householdsLeaveHousehold(), inventoryCreateEntry(), inventoryDiscardEntry(), inventoryWasteReport(), mealsCreateMeal() (+215 more)

### Community 1 - "Generated SDK Calls A"
Cohesion: 0.01
Nodes (213): advisoryGetCalendar(), advisoryListNotifications(), advisoryMarkAllNotificationsRead(), advisoryStorageAdvice(), assistantDeleteConversation(), assistantListConversations(), authGoogleLogin(), authLogout() (+205 more)

### Community 2 - "draco_wasm_wrapper.js"
Cohesion: 0.07
Nodes (26): A(), B(), C(), D(), E(), f(), e(), G() (+18 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.10
Nodes (21): bin_(), board(), build(), cabinets(), corner_plant(), floor(), fridge(), grain() (+13 more)

### Community 4 - "assistant_schemas.py"
Cohesion: 0.22
Nodes (10): _message(), ActionRead, ChatEvent, ConversationDetail, ConversationRead, MessageCreate, MessageRead, NoticeRead (+2 more)

### Community 5 - "AIScanner.tsx"
Cohesion: 0.08
Nodes (46): metadata, NotFoundPage(), rgb(), RGB, STOPS, AIScanner(), reset(), start() (+38 more)

### Community 6 - "Toolbox"
Cohesion: 0.12
Nodes (4): _clean(), Toolbox, Cited, FoodKeeperRetriever

### Community 7 - "publish"
Cohesion: 0.19
Nodes (4): publish(), stream(), main(), test_a_kitchen_hears_only_its_own_changes()

### Community 8 - "Identity Use Cases"
Cohesion: 0.15
Nodes (23): Conflict, Forbidden, create_access_token(), verify_password(), _detach(), get_household(), get_me(), google_login() (+15 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.09
Nodes (27): scale(), get_embedder(), calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read(), plan_week() (+19 more)

### Community 10 - "test_vision.py"
Cohesion: 0.12
Nodes (20): Box, DetectedFood, needs_confirmation(), _box(), _probability(), to_detections(), CheckedItem, CrossCheck (+12 more)

### Community 11 - "ideas_router.py"
Cohesion: 0.13
Nodes (10): get_idea_writer(), SqlIdeaRepository, add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead (+2 more)

### Community 12 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.18
Nodes (6): freshness_routing.json (7 routed classes), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 13 - "advisory/application/use_cases.py"
Cohesion: 0.12
Nodes (15): AdvisoryRepository, calculate_predictions(), calendar(), generate_notifications(), list_notifications(), mark_all_read(), mark_read(), digest() (+7 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "cook_ai.py"
Cohesion: 0.09
Nodes (15): ask_json(), client(), CookIngredient, Dish, DishGuess, DishList, GeminiCookWriter, IngredientGuess (+7 more)

### Community 17 - "inventory/interfaces/router.py"
Cohesion: 0.15
Nodes (23): ActivityRead, BarcodeRead, CatalogItemRead, CategoryOutcomeRead, CategoryRead, DayOutcomeRead, EntryCreate, EntryRead (+15 more)

### Community 18 - "sqlalchemy"
Cohesion: 0.06
Nodes (17): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade() (+9 more)

### Community 19 - "GeminiVisionInference"
Cohesion: 0.09
Nodes (8): FreshnessClassifier, ObjectDetector, GeminiVisionInference, TieredVisionInference, test_a_failed_cross_check_keeps_only_the_surer_boxes(), test_a_hanging_cross_check_is_asked_again(), detect(), test_only_the_fruit_classifier_runs()

### Community 20 - "inventory/application/use_cases.py"
Cohesion: 0.10
Nodes (18): InvalidInput, NotFound, _check_section(), create_entry(), delete_entry(), history(), list_entries(), list_storage() (+10 more)

### Community 21 - "HomePanel.tsx"
Cohesion: 0.12
Nodes (23): HealthCard(), ACT_KIND, ActionCard(), Actions(), ClearCard(), EmptyKitchen(), FRESH_GROUPS, Greeting() (+15 more)

### Community 22 - "Entry"
Cohesion: 0.14
Nodes (15): Entry, advice(), days_left(), freshness_score(), is_expiring_soon(), take(), urgency_key(), zone_of() (+7 more)

### Community 23 - "inventory/interfaces/router.py"
Cohesion: 0.12
Nodes (9): consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history(), entry_read(), list_locations(), _outcome() (+1 more)

### Community 24 - "application/assistant.py"
Cohesion: 0.08
Nodes (16): _chain(), is_overloaded(), is_rate_limited(), answer(), AssistantModel, ChatStore, Done, history_of() (+8 more)

### Community 25 - "UUID"
Cohesion: 0.13
Nodes (10): NewEntry, confirm_scan(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), ScanSummary (+2 more)

### Community 26 - "MealLog.tsx"
Cohesion: 0.09
Nodes (40): Feed(), KIND, Kitchen(), KitchenSheet(), MealJourney(), amount(), isoDay(), MACROS (+32 more)

### Community 27 - "fixtures/index.ts"
Cohesion: 0.06
Nodes (8): allRoutes(), cookDish, cookIdeas, dishDraft, FIXTURE_DAY, pinDay(), readRoutes(), writeRoutes()

### Community 28 - "UUID"
Cohesion: 0.10
Nodes (12): activity(), add_item(), clear_bought(), delete_item(), _item(), list_items(), suggestions(), update_item() (+4 more)

### Community 29 - "API Body Serializers"
Cohesion: 0.19
Nodes (19): buildUrl(), createQuerySerializer(), ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode(), separatorObjectExplode() (+11 more)

### Community 30 - "build_kitchen_scene_v2.py"
Cohesion: 0.10
Nodes (26): bin_(), board(), bottle(), broccoli(), build(), cabinets(), can(), carton() (+18 more)

### Community 32 - "API Client Types"
Cohesion: 0.17
Nodes (19): BuildUrlFn, Client, ClientOptions, Config, CreateClientConfig, MethodFn, OmitKeys, Options (+11 more)

### Community 33 - "i18n.tsx"
Cohesion: 0.07
Nodes (32): CSP, nextConfig, SECURITY_HEADERS, metadata, PrivacyPage(), requestId, LanguageSwitch(), Privacy() (+24 more)

### Community 34 - "SqlAdvisoryRepository"
Cohesion: 0.06
Nodes (9): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), GeminiEmbedder, SqlAdvisoryRepository, Notification, embed_with_retry() (+1 more)

### Community 35 - "environment"
Cohesion: 0.04
Nodes (46): depends_on, env_file, environment, image, restart, volumes, depends_on, environment (+38 more)

### Community 36 - "SettingsSheet.tsx"
Cohesion: 0.16
Nodes (22): zustand@^5.1.0, InstallApp(), InstallCard(), wasHidden(), bodyOf(), keyBytes(), pushSubscribe(), PushToggle() (+14 more)

### Community 37 - "test_advisory_rules.py"
Cohesion: 0.11
Nodes (24): plan_meals(), _stock(), suggest_recipes(), check(), Checked, clean(), Kitchen, stock_key() (+16 more)

### Community 38 - "screens.test.tsx"
Cohesion: 0.05
Nodes (49): icons, manifest(), Providers(), registered, responseId, GET(), ExploreControls(), LiquidBackdrop() (+41 more)

### Community 39 - "notification/interfaces/router.py"
Cohesion: 0.10
Nodes (9): enabled(), SqlPushSubscriptions, push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe() (+1 more)

### Community 40 - "exceptions.py"
Cohesion: 0.07
Nodes (15): domain_error_handler(), DomainError, _message(), payload_too_large_handler(), Unavailable, validation_error_handler(), add_idea(), ask_ideas() (+7 more)

### Community 42 - "Assistant Guardrail (cited figures only, proposals not writes)"
Cohesion: 0.31
Nodes (6): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY)

### Community 43 - "API Client Runtime"
Cohesion: 0.17
Nodes (19): createClient(), ReqInit, checkForExistence(), createConfig(), createInterceptors(), defaultHeaders, defaultQuerySerializer, ErrInterceptor (+11 more)

### Community 44 - "inventory/domain/repositories.py"
Cohesion: 0.13
Nodes (9): barcode(), list_catalog_items(), list_categories(), Activity, BarcodeLookup, CatalogItem, Category, BarcodeCache (+1 more)

### Community 45 - "test_vision.py"
Cohesion: 0.09
Nodes (14): candidates(), choose(), decode(), letterbox(), merge_views(), nms(), OnnxClassifier, probabilities() (+6 more)

### Community 46 - "useFoodStore.ts"
Cohesion: 0.06
Nodes (80): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), itemsIn(), sectionForZone(), sectionOf() (+72 more)

### Community 47 - "SettingsSheet.tsx"
Cohesion: 0.09
Nodes (47): DeleteAccount(), Action(), run(), KitchenAssistant(), select(), send(), Pending, readActive() (+39 more)

### Community 48 - "inventory/infrastructure/repository.py"
Cohesion: 0.10
Nodes (29): Base, created_at(), one_of(), UUIDPk, CookIdea, FoodKnowledgeChunk, MealLog, Recipe (+21 more)

### Community 50 - "shopping_router.py"
Cohesion: 0.09
Nodes (16): SqlShoppingRepository, ShoppingItemRead, add_item(), _cell(), delete_item(), item_read(), kitchen_activity(), list_items() (+8 more)

### Community 51 - "application/shopping.py"
Cohesion: 0.11
Nodes (15): waste_report(), CategoryOutcome, Finished, MemberOutcome, OutcomeRow, WastedFood, WasteReport, WeekOutcome (+7 more)

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.12
Nodes (15): check_reply(), _keeps(), _kinds(), plain_history(), visible_so_far(), nutrients_of(), parse(), read() (+7 more)

### Community 54 - "delete_accounts"
Cohesion: 0.05
Nodes (21): operation_id(), delete_accounts(), client(), events(), FakeAssistant, test_shelf_life_calendar_reminders_recipes_assistant(), client(), _db_up() (+13 more)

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
Nodes (45): Action, actionOf(), aim, BAKED_LIGHT, CameraRig(), flat, foodOf(), from (+37 more)

### Community 61 - "dependencies"
Cohesion: 0.10
Nodes (21): dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0, next@16.4.5, next-intl@^4.15.1, postprocessing@^6.39.6, react@19.3.0 (+13 more)

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.07
Nodes (34): delete_me(), _drop_photos(), google_login(), _household(), join_household(), leave_household(), login(), logout() (+26 more)

### Community 64 - "CLAUDE"
Cohesion: 0.16
Nodes (6): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Desktop layout (rail, top pill nav, 3D studio split), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums), create-next-app boilerplate README

### Community 65 - "google.py"
Cohesion: 0.28
Nodes (3): Unauthorized, GoogleIdentity, verify_token()

### Community 66 - "linear"
Cohesion: 0.15
Nodes (8): checker(), gingham(), grain(), granite(), linear(), noise(), stripes(), wood()

### Community 67 - "theme.ts"
Cohesion: 0.14
Nodes (19): doto, metadata, RootLayout(), sans, viewport, applyTheme(), BAR, currentTheme() (+11 more)

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "CookIdeas.tsx"
Cohesion: 0.13
Nodes (27): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), PEOPLE, round2(), SaveButton() (+19 more)

### Community 70 - "AGENTS"
Cohesion: 0.20
Nodes (3): 6. Rendering Performance (MEDIUM), next/script, SVGO

### Community 71 - "AGENTS"
Cohesion: 0.25
Nodes (3): better-all library, 1. Eliminating Waterfalls (CRITICAL), React Suspense

### Community 73 - "bake_lightmap"
Cohesion: 0.17
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 74 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (148): client, advisoryCalculatePredictions(), advisoryMarkNotificationRead(), assistantCreateConversation(), authLogin(), catalogLookupBarcode(), cookAskCookIdeas(), cookSaveCookIdea() (+140 more)

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 76 - "SqlAssistantRepository"
Cohesion: 0.17
Nodes (5): SqlAssistantRepository, ChatConversation, ChatMessage, ChatSummary, get_conversation()

### Community 77 - "seed_demo.py"
Cohesion: 0.12
Nodes (11): hash_password(), read_access_token(), main(), report(), seed(), accounts(), at(), main() (+3 more)

### Community 78 - "AppShell.tsx"
Cohesion: 0.12
Nodes (37): ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton(), MealsPanel() (+29 more)

### Community 79 - "meals_router.py"
Cohesion: 0.25
Nodes (12): DishDraftRead, DraftIngredientRead, FoodRead, MealCreate, MealDayRead, MealIngredientIn, MealIngredientRead, MealRead (+4 more)

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 82 - "ai/__init__.py"
Cohesion: 0.19
Nodes (6): analyse(), VisionInference, get_inference(), MockVisionInference, load_tiered(), InstantMock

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

### Community 90 - "SignIn.tsx"
Cohesion: 0.15
Nodes (22): HomePage(), KitchenCanvas, AuthGate(), Field(), GoogleButton(), Gsi, SignInScreen(), Bone() (+14 more)

### Community 91 - "foodModels.ts"
Cohesion: 0.12
Nodes (16): Area, areasOf(), BY_CATEGORY, CRISPERS, DOOR_BINS, FOOD_MODELS, FoodModel, FREEZER (+8 more)

### Community 92 - "storage.py"
Cohesion: 0.07
Nodes (15): LocalImageStorage, client(), test_meal_photo_to_daily_log(), test_meal_type_photo_and_summary(), client(), _gemini_with(), jpeg_with_gps(), _Overloaded (+7 more)

### Community 93 - "pnpm-workspace"
Cohesion: 0.33
Nodes (5): allowBuilds, @parcel/watcher, sharp, @swc/core, unrs-resolver

### Community 94 - "NoopObserver"
Cohesion: 0.13
Nodes (3): FakeEventSource, noCanvas, NoopObserver

### Community 97 - "scan-sample"
Cohesion: 0.67
Nodes (4): Demo Scan Sample Image (3D kitchen scene), Fruit Bowl (orange, lemon, red tomato/apple), Stylized Green Kitchen Scene, Pastry / Cake with Strawberry

### Community 101 - "rate_limit.py"
Cohesion: 0.16
Nodes (5): TooManyRequests, bucket(), Limit, RateLimitMiddleware, test_limit_counts_per_key_and_resets_after_the_window()

### Community 102 - "cook_router.py"
Cohesion: 0.11
Nodes (20): get_cook_writer(), SqlCookRepository, ask_cook_ideas(), cook_meal_draft(), cook_week(), CookAsk, CookDishRead, CookIdeasRead (+12 more)

### Community 103 - "badge-96"
Cohesion: 0.67
Nodes (3): Notification Badge Icon (96px white leaf), Leaf Motif (fresh food symbol), PWA Push Notification Badge

### Community 104 - "icon-512"
Cohesion: 0.67
Nodes (3): SFG PWA App Icon 512px (lime leaf on dark rounded square), Leaf Motif (freshness symbol), Lime-on-Dark Brand Palette

### Community 105 - "ShoppingList.tsx"
Cohesion: 0.15
Nodes (23): Cart(), CartRow(), IdeaCard(), ShoppingSheet(), STEP, Stepper(), draw(), Line (+15 more)

### Community 113 - "PayloadTooLarge"
Cohesion: 0.16
Nodes (5): BodyLimitMiddleware, counted(), max_body(), _refuse(), PayloadTooLarge

### Community 131 - "test_advisory_rules.py"
Cohesion: 0.09
Nodes (25): storage_advice(), describe(), FoodKeeperRecord, match_record(), _plain(), predict(), StorageWindow, suggest_zone() (+17 more)

### Community 148 - "assistant_ai.py"
Cohesion: 0.09
Nodes (7): get_assistant(), LangChainAssistant, _messages(), State, _text(), _tool(), run()

### Community 149 - "SqlCatalogRepository"
Cohesion: 0.11
Nodes (5): SqlCatalogRepository, get_summary(), list_categories(), list_entries(), list_items()

### Community 155 - "meal_ai.py"
Cohesion: 0.24
Nodes (4): DishGuess, DishIngredient, GeminiDishReader, get_dish_reader()

### Community 156 - "delete_account"
Cohesion: 0.15
Nodes (3): delete_account(), AccountData, HouseholdRepository

### Community 167 - "test_delete_account.py"
Cohesion: 0.22
Nodes (11): _delete(), _id(), test_alone_everything_goes(), test_shared_kitchen_keeps_its_food(), test_the_shared_demo_account_cannot_be_deleted(), _account(), _add(), _names() (+3 more)

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.14
Nodes (16): AuthToken, BodySerializer, formDataBodySerializer, jsonBodySerializer, QuerySerializer, QuerySerializerOptions, QuerySerializerOptionsObject, urlSearchParamsBodySerializer (+8 more)

### Community 178 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 179 - "recognition/interfaces/router.py"
Cohesion: 0.08
Nodes (17): ReviewedItem, confirm_scan(), create_scan(), get_scan(), _keep_crops(), list_scans(), _match(), _read() (+9 more)

### Community 184 - "deps.py"
Cohesion: 0.12
Nodes (3): get_current_household_id(), get_current_user_id(), get_session()

### Community 185 - "list_conversations"
Cohesion: 0.14
Nodes (5): create_conversation(), delete_conversation(), list_conversations(), _owned(), _quota()

### Community 186 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.24
Nodes (6): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 188 - "send_message"
Cohesion: 0.25
Nodes (5): profile_text(), title_of(), system_prompt(), send_message(), shopping_names()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "Recognition bounded context (inference jobs, HITL correction)"
Cohesion: 0.22
Nodes (4): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys), Anti-overload limits (daily scan/chat quotas, per-IP rate limits, inference concurrency)

### Community 191 - "make_icons.py"
Cohesion: 0.31
Nodes (3): leaf(), main(), tile()

### Community 192 - "Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)"
Cohesion: 0.29
Nodes (5): Identity bounded context (OAuth2/JWT, Google login, Household, consent), Inventory bounded context (zones, urgency sort, outcome logging), Notification bounded context (Web Push VAPID, Email reminders), Backend Tech Standards (Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 async), Alembic migration workflow

### Community 193 - "meals_router.py"
Cohesion: 0.10
Nodes (10): SqlMealRepository, analyze_meal(), create_meal(), delete_meal(), _drop_photo(), meal_day(), meal_summary(), search_foods() (+2 more)

### Community 194 - "meals.py"
Cohesion: 0.15
Nodes (8): portion(), same_food(), streak(), total(), _words(), test_a_match_must_name_the_same_food(), test_portion_and_total_come_from_usda_per_100g(), test_streak_counts_days_in_a_row_up_to_today()

### Community 195 - "clean_image"
Cohesion: 0.17
Nodes (9): shrink(), clean_image(), crop(), test_crop_is_the_padded_box(), test_photos_are_resized_to_1920(), test_clean_image_refuses_non_images(), test_clean_image_refuses_pixel_bombs(), test_gemini_gets_a_small_photo() (+1 more)

### Community 196 - "SqlEntryRepository"
Cohesion: 0.06
Nodes (9): lifespan(), raise_reminders(), remind_now(), start(), Section, _entry(), SqlEntryRepository, SqlStorageRepository (+1 more)

### Community 197 - "merged"
Cohesion: 0.43
Nodes (3): _base(), merged(), test_merged_sums_units_that_convert()

### Community 206 - "SqlScanRepository"
Cohesion: 0.11
Nodes (6): Opinion, Scan, ScanItem, is_correction(), _opinion(), SqlScanRepository

### Community 214 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

### Community 217 - "cabinets"
Cohesion: 0.33
Nodes (5): cabinets(), front_x(), front_z(), knob(), range_()

### Community 225 - "bake_lightmap"
Cohesion: 0.14
Nodes (7): bake_lightmap(), lightmap_uvs(), linear(), material(), meshes(), srgb(), texture()

### Community 227 - "dataclasses"
Cohesion: 0.13
Nodes (7): find_record(), Embedder, kitchen_line(), Source, test_kitchen_lines(), test_semantic_fallback_needs_a_close_foodkeeper_chunk(), search()

### Community 228 - "BarcodeAdd.tsx"
Cohesion: 0.29
Nodes (9): BarcodeAdd(), Detector, DetectorClass, detectorClass(), noop(), validGtin(), catalogLookupBarcodeOptions(), FoodLocation (+1 more)

### Community 229 - "generated/client.gen.ts"
Cohesion: 0.43
Nodes (4): Change, API_URL, createClientConfig(), CreateClientConfig

### Community 230 - "NutritionFood"
Cohesion: 0.47
Nodes (3): NutritionFood, download(), main()

### Community 233 - "test_shopping.py"
Cohesion: 0.11
Nodes (14): _allergic(), clean(), Idea, IdeaGuess, IdeaList, _idea(), ShoppingIdea, valid_gtin() (+6 more)

### Community 246 - "FridgeFoods.tsx"
Cohesion: 0.23
Nodes (13): Slot, DRACO, Food(), FridgeFoods(), kitchenParts(), KitchenParts, Part, partName() (+5 more)

### Community 247 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, jobs, name, on, pull_request, push (+1 more)

### Community 249 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, gen:api, lint, openapi:export, start, test (+1 more)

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1331 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **114 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `CLAUDE` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.358) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SqlEntryRepository` (e.g. with `User` and `Entry`) actually correct?**
  _`SqlEntryRepository` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _54 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.017103174603174603 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `CLAUDE` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.358) - this node is a cross-community bridge._
- **Should `Generated SDK Calls A` be split into smaller, more focused modules?**
  _Cohesion score 0.012504936159010136 - nodes in this community are weakly interconnected._
- **Why does `react` connect `AIScanner.tsx` to `i18n.tsx`, `MealLog.tsx`, `BarcodeAdd.tsx`, `CookIdeas.tsx`, `screens.test.tsx`, `SettingsSheet.tsx`, `generated/client.gen.ts`, `ShoppingList.tsx`, `theme.ts`, `useFoodStore.ts`, `AppShell.tsx`, `SettingsSheet.tsx`, `HomePanel.tsx`, `FridgeFoods.tsx`, `devDependencies`, `SignIn.tsx`, `KitchenScene.tsx`, `dependencies`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._