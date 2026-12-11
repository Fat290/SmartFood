# Graph Report - apps  (2026-12-11)

## Corpus Check
- 387 files · ~365,516 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: (none) 10, .glb 9, .blend 4)

## Summary
- 4120 nodes · 11242 edges · 201 communities (128 shown, 73 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 740 edges (avg confidence: 0.9)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `1ed8b331`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- Generated SDK Calls A
- BarcodeLookup
- build_kitchen_scene.py
- send_message
- InventoryList.tsx
- Box
- main.py
- Identity Use Cases
- advisory/interfaces/router.py
- HomePanel.tsx
- application/shopping_ideas.py
- BaseModel
- advisory/application/use_cases.py
- MealLog.tsx
- React Best Practices Skill
- 2-Tier AI Architecture for Fresh Food
- notification/interfaces/router.py
- sqlalchemy
- ideas_router.py
- datetime
- CookIdeas.tsx
- AdvisoryRepository
- publish
- Entry
- UUID
- react
- screens.test.tsx
- application/shopping.py
- API Body Serializers
- Part
- test_vision.py
- API Client Types
- Food Safety Guardrail (Rule 4.1)
- SqlMealRepository
- environment
- SettingsSheet.tsx
- cook_ai.py
- test_assistant_agent.py
- UUID
- test_history.py
- application/assistant.py
- Assistant Guardrail (cited figures only, proposals not writes)
- API Client Runtime
- Recognition bounded context (inference jobs, HITL correction)
- test_vision.py
- AIScanner.tsx
- fixtures/index.ts
- SqlCatalogRepository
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
- exceptions.py
- identity/interfaces/router.py
- AGENTS
- CLAUDE
- deps.py
- linear
- recipes.py
- params.gen
- Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- assistant_ai.py
- AGENTS
- KitchenSheet.tsx
- seed_demo.py
- AppShell.tsx
- SFG Setup & Run Guide
- AGENTS
- server-cache-lru
- KitchenAssistant.tsx
- SqlAdvisoryRepository
- recognition/interfaces/router.py
- with
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- client
- useFoodState
- Settings
- pnpm-workspace
- publish
- rendering-resource-hints
- scan-sample
- rendering-hoist-jsx
- rendering-svg-precision
- PushToggle.tsx
- cook_router.py
- badge-96
- icon-512
- kitchen_lightmap
- CLAUDE
- LiquidGlass.tsx
- PayloadTooLarge
- file
- icon-192
- icon-maskable-512
- next
- apple-icon
- CLAUDE
- globe
- vercel
- window
- pyproject
- ._graph
- google.py
- needs_confirmation
- merged
- Chats
- Recorder
- LangChainAssistant
- household_events
- Activity
- reactions.test.ts
- eslint.config.mjs
- FakeEventSource
- NoopObserver
- @hey-api/openapi-ts
- core/gemini.py
- allRoutes
- d24a95d8b665_backfill_shopping_aisles.py
- inventory/domain/repositories.py
- Part
- bodySerializer.gen.ts
- fridge
- confirm_scan
- json
- foodkeeper_retriever.py
- bake_lightmap
- json
- build_kitchen_scene_v3.py
- rate_limit.py
- meals_router.py
- cabinets
- open_shelves
- inventory/infrastructure/repository.py
- linear
- cabinets
- rag.py
- reactions.ts
- ci.yml
- scripts
- test_agent_runs_tools_and_answers_after_the_last_round
- meals.py
- Deploy Smart Food Guardian lên VPS
- env
- deploy
- postgres
- steps
- frontend
- env
- next.config.ts
- setup_vps.sh

## God Nodes (most connected - your core abstractions)
1. `SqlEntryRepository` - 51 edges
2. `useSceneStore` - 51 edges
3. `SqlAdvisoryRepository` - 50 edges
4. `react` - 45 edges
5. `motionDuration()` - 42 edges
6. `Box` - 39 edges
7. `Base` - 38 edges
8. `createQueryKey()` - 38 edges
9. `EntryRepository` - 37 edges
10. `UUIDPk` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Scanning & Human-in-the-Loop UX (UC1, UC11)` --conceptually_related_to--> `Recognition bounded context (inference jobs, HITL correction)`  [INFERRED]
  frontend/CLAUDE.md → backend/CLAUDE.md
- `test_tiles_cover_the_photo_and_merge_cut_boxes()` --indirect_call--> `tiles()`  [INFERRED]
  backend/tests/test_vision.py → frontend/scripts/build_kitchen_scene.py
- `Recognition bounded context (inference jobs, HITL correction)` --shares_data_with--> `freshness_assessments table`  [EXTRACTED]
  backend/CLAUDE.md → CLAUDE.md
- `Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector)` --references--> `USDA FoodKeeper`  [EXTRACTED]
  frontend/DESIGN.md → CLAUDE.md
- `UX laws (Fitts, Hick/Miller, Doherty)` --conceptually_related_to--> `Assistant Guardrail (cited figures only, proposals not writes)`  [INFERRED]
  frontend/DESIGN.md → backend/CLAUDE.md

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

## Communities (201 total, 73 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.01
Nodes (360): advisoryMarkAllNotificationsRead(), assistantGetConversation(), cookAskCookIdeas(), cookCookWeek(), cookListCookIdeas(), householdsHouseholdEvents(), householdsJoinHousehold(), householdsReadHousehold() (+352 more)

### Community 1 - "Generated SDK Calls A"
Cohesion: 0.01
Nodes (217): client, advisoryCalculatePredictions(), advisoryGetCalendar(), advisoryListNotifications(), advisoryMarkNotificationRead(), advisoryStorageAdvice(), assistantCreateConversation(), assistantDeleteConversation() (+209 more)

### Community 2 - "BarcodeLookup"
Cohesion: 0.11
Nodes (13): Unavailable, barcode(), BarcodeLookup, category_from_tags(), valid_gtin(), BarcodeCache, lookup(), test_ai_ideas_once_a_day_then_added_or_dismissed() (+5 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.05
Nodes (29): b3(), bake_lightmap(), bin_(), board(), build(), cabinets(), corner_plant(), floor() (+21 more)

### Community 4 - "send_message"
Cohesion: 0.06
Nodes (24): get_assistant(), system_prompt(), SqlAssistantRepository, _words(), ChatConversation, ChatMessage, ChatSummary, create_conversation() (+16 more)

### Community 5 - "InventoryList.tsx"
Cohesion: 0.07
Nodes (65): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), itemsIn(), sectionForZone(), sectionOf() (+57 more)

### Community 6 - "Box"
Cohesion: 0.07
Nodes (15): Box, DetectedFood, FreshnessClassifier, ObjectDetector, VisionInference, GeminiVisionInference, get_inference(), MockVisionInference (+7 more)

### Community 7 - "main.py"
Cohesion: 0.08
Nodes (6): health(), lifespan(), operation_id(), raise_reminders(), start(), WebPushSender

### Community 8 - "Identity Use Cases"
Cohesion: 0.11
Nodes (23): Conflict, Forbidden, InvalidInput, NotFound, _detach(), get_household(), get_me(), google_login() (+15 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.09
Nodes (26): scale(), get_embedder(), calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read(), plan_week() (+18 more)

### Community 10 - "HomePanel.tsx"
Cohesion: 0.10
Nodes (34): foodIcon(), ACT_KIND, ActionCard(), Actions(), ClearCard(), EmptyKitchen(), FRESH_GROUPS, Greeting() (+26 more)

### Community 11 - "application/shopping_ideas.py"
Cohesion: 0.12
Nodes (11): add_idea(), ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), clean(), context_text(), Idea (+3 more)

### Community 12 - "BaseModel"
Cohesion: 0.16
Nodes (20): ActivityRead, BarcodeRead, CatalogItemRead, CategoryOutcomeRead, CategoryRead, DayOutcomeRead, EntryCreate, EntryUpdate (+12 more)

### Community 13 - "advisory/application/use_cases.py"
Cohesion: 0.10
Nodes (24): Ingredient, FoodKeeperRecord, match_record(), _plain(), predict(), StorageWindow, suggest_zone(), to_days() (+16 more)

### Community 14 - "MealLog.tsx"
Cohesion: 0.15
Nodes (27): MealJourney(), amount(), DayRing(), isoDay(), MACROS, Macros(), MealLog(), MealRow() (+19 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.24
Nodes (6): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API

### Community 17 - "notification/interfaces/router.py"
Cohesion: 0.10
Nodes (9): enabled(), SqlPushSubscriptions, push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe() (+1 more)

### Community 18 - "sqlalchemy"
Cohesion: 0.04
Nodes (23): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade() (+15 more)

### Community 19 - "ideas_router.py"
Cohesion: 0.11
Nodes (11): get_idea_writer(), add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead, list_ideas() (+3 more)

### Community 20 - "datetime"
Cohesion: 0.10
Nodes (15): _check_section(), create_entry(), delete_entry(), history(), list_storage(), NewEntry, _owned_entry(), record_outcome() (+7 more)

### Community 21 - "CookIdeas.tsx"
Cohesion: 0.14
Nodes (24): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), PEOPLE, round2(), SaveButton() (+16 more)

### Community 22 - "AdvisoryRepository"
Cohesion: 0.14
Nodes (16): AdvisoryRepository, calculate_predictions(), calendar(), generate_notifications(), list_notifications(), mark_all_read(), mark_read(), plan_meals() (+8 more)

### Community 23 - "publish"
Cohesion: 0.11
Nodes (15): consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history(), entry_read(), get_summary(), list_categories() (+7 more)

### Community 24 - "Entry"
Cohesion: 0.13
Nodes (14): advice(), days_left(), freshness_score(), is_expiring_soon(), take(), urgency_key(), zone_of(), entry() (+6 more)

### Community 25 - "UUID"
Cohesion: 0.12
Nodes (11): confirm_scan(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), ReviewedItem, Scan (+3 more)

### Community 26 - "react"
Cohesion: 0.08
Nodes (48): next@16.4.5, metadata, NotFoundPage(), Count(), MealPlan(), LiquidBackdrop, NotFound(), Card (+40 more)

### Community 27 - "screens.test.tsx"
Cohesion: 0.05
Nodes (57): doto, metadata, RootLayout(), sans, viewport, Providers(), registered, requestId (+49 more)

### Community 28 - "application/shopping.py"
Cohesion: 0.10
Nodes (13): shopping_names(), activity(), add_item(), clear_bought(), delete_item(), _item(), list_items(), suggestions() (+5 more)

### Community 29 - "API Body Serializers"
Cohesion: 0.18
Nodes (20): buildUrl(), createQuerySerializer(), QuerySerializer, ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode() (+12 more)

### Community 30 - "Part"
Cohesion: 0.27
Nodes (10): bin_(), board(), build(), corner_plant(), floor(), island(), Part, room() (+2 more)

### Community 31 - "test_vision.py"
Cohesion: 0.15
Nodes (17): Opinion, _box(), _probability(), to_detections(), CheckedItem, CrossCheck, GeminiItem, GeminiScan (+9 more)

### Community 32 - "API Client Types"
Cohesion: 0.13
Nodes (27): BuildUrlFn, ClientOptions, Config, CreateClientConfig, MethodFn, OmitKeys, Options, RequestFn (+19 more)

### Community 33 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.18
Nodes (6): freshness_routing.json (7 routed classes), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 34 - "SqlMealRepository"
Cohesion: 0.21
Nodes (3): SqlMealRepository, MealLog, delete_meal()

### Community 35 - "environment"
Cohesion: 0.04
Nodes (45): depends_on, env_file, environment, image, restart, volumes, depends_on, environment (+37 more)

### Community 36 - "SettingsSheet.tsx"
Cohesion: 0.08
Nodes (48): HomePage(), ThemeButton(), PillMark(), place(), Account(), Appearance(), Failure(), Group (+40 more)

### Community 37 - "cook_ai.py"
Cohesion: 0.10
Nodes (21): check(), Checked, clean(), CookIngredient, Dish, Kitchen, stock_key(), usable() (+13 more)

### Community 38 - "test_assistant_agent.py"
Cohesion: 0.21
Nodes (6): NoStock, test_kitchen_and_summary_reach_the_prompt_before_the_question(), go(), test_the_stream_never_sends_an_unchecked_figure(), go(), toolbox()

### Community 39 - "UUID"
Cohesion: 0.14
Nodes (8): ScanItem, AIDetection, AIModelVersion, AIScan, AssessmentCorrection, FreshnessAssessment, _opinion(), SqlScanRepository

### Community 40 - "test_history.py"
Cohesion: 0.25
Nodes (7): clean_image(), crop(), test_crop_is_the_padded_box(), test_photos_are_resized_to_1920(), test_clean_image_drops_exif_and_applies_rotation(), test_clean_image_refuses_non_images(), test_clean_image_refuses_pixel_bombs()

### Community 41 - "application/assistant.py"
Cohesion: 0.07
Nodes (18): answer(), AssistantModel, ChatStore, _clean(), Done, history_of(), NutritionSearch, profile_text() (+10 more)

### Community 42 - "Assistant Guardrail (cited figures only, proposals not writes)"
Cohesion: 0.31
Nodes (6): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY)

### Community 43 - "API Client Runtime"
Cohesion: 0.14
Nodes (22): createClientConfig(), createClient(), ReqInit, CreateClientConfig, Client, checkForExistence(), createConfig(), createInterceptors() (+14 more)

### Community 44 - "Recognition bounded context (inference jobs, HITL correction)"
Cohesion: 0.22
Nodes (4): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys), Anti-overload limits (daily scan/chat quotas, per-IP rate limits, inference concurrency)

### Community 45 - "test_vision.py"
Cohesion: 0.09
Nodes (14): candidates(), choose(), decode(), letterbox(), merge_views(), nms(), OnnxClassifier, probabilities() (+6 more)

### Community 46 - "AIScanner.tsx"
Cohesion: 0.10
Nodes (28): AIScanner(), reset(), start(), startSample(), fromItem(), groupItems(), NO_BOXES, Row (+20 more)

### Community 47 - "fixtures/index.ts"
Cohesion: 0.06
Nodes (5): cookDish, cookIdeas, dishDraft, FIXTURE_DAY, pinDay()

### Community 48 - "SqlCatalogRepository"
Cohesion: 0.14
Nodes (3): BarcodeProduct, SqlBarcodeCache, SqlCatalogRepository

### Community 50 - "shopping_router.py"
Cohesion: 0.08
Nodes (17): SqlShoppingRepository, ShoppingItemRead, ShoppingItemUpdate, add_item(), _cell(), delete_item(), item_read(), kitchen_activity() (+9 more)

### Community 51 - "inventory/domain/entities.py"
Cohesion: 0.12
Nodes (15): waste_report(), CategoryOutcome, Finished, MemberOutcome, OutcomeRow, WastedFood, WasteReport, WeekOutcome (+7 more)

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.11
Nodes (16): check_reply(), _keeps(), _kinds(), plain_history(), Reply, visible_so_far(), nutrients_of(), parse() (+8 more)

### Community 54 - "delete_accounts"
Cohesion: 0.06
Nodes (27): delete_accounts(), client(), events(), FakeAssistant, test_shelf_life_calendar_reminders_recipes_assistant(), client(), _db_up(), test_health() (+19 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "devDependencies"
Cohesion: 0.09
Nodes (30): react-dom@19.3.0, devDependencies, jsdom@^26.1.0, tailwindcss@^4, @tailwindcss/turbopack@^4, @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.14, @types/node@^22.20.7 (+22 more)

### Community 59 - "UserAccount"
Cohesion: 0.14
Nodes (6): Member, new_invite_code(), UserAccount, SqlHouseholdRepository, SqlUserRepository, _to_entity()

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.03
Nodes (87): dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0, next-intl@^4.15.1, postprocessing@^6.39.6, react@19.3.0, @react-three/drei@^10.7.9 (+79 more)

### Community 61 - "exceptions.py"
Cohesion: 0.21
Nodes (5): domain_error_handler(), DomainError, _message(), payload_too_large_handler(), validation_error_handler()

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.09
Nodes (30): google_login(), _household(), join_household(), leave_household(), login(), logout(), read_household(), read_kitchen_profile() (+22 more)

### Community 64 - "CLAUDE"
Cohesion: 0.16
Nodes (6): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Desktop layout (rail, top pill nav, 3D studio split), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums), create-next-app boilerplate README

### Community 65 - "deps.py"
Cohesion: 0.12
Nodes (8): get_current_household_id(), get_current_user_id(), Unauthorized, create_access_token(), hash_password(), read_access_token(), verify_password(), login()

### Community 66 - "linear"
Cohesion: 0.14
Nodes (10): checker(), gingham(), grain(), granite(), linear(), material(), noise(), normal_from() (+2 more)

### Community 67 - "recipes.py"
Cohesion: 0.29
Nodes (11): _best_first(), _fits(), _match(), plan_week(), _plannable(), Recipe, suggest(), Suggestion (+3 more)

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)"
Cohesion: 0.29
Nodes (5): Identity bounded context (OAuth2/JWT, Google login, Household, consent), Inventory bounded context (zones, urgency sort, outcome logging), Notification bounded context (Web Push VAPID, Email reminders), Backend Tech Standards (Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 async), Alembic migration workflow

### Community 70 - "AGENTS"
Cohesion: 0.20
Nodes (3): 6. Rendering Performance (MEDIUM), next/script, SVGO

### Community 71 - "AGENTS"
Cohesion: 0.25
Nodes (3): better-all library, 1. Eliminating Waterfalls (CRITICAL), React Suspense

### Community 73 - "bake_lightmap"
Cohesion: 0.20
Nodes (5): bake_lightmap(), lightmap_uvs(), meshes(), srgb(), texture()

### Community 74 - "assistant_ai.py"
Cohesion: 0.15
Nodes (3): _messages(), State, _text()

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 76 - "KitchenSheet.tsx"
Cohesion: 0.21
Nodes (15): Feed(), KIND, Kitchen(), KitchenSheet(), Change, KitchenSync(), API_URL, householdsJoinHouseholdMutation() (+7 more)

### Community 77 - "seed_demo.py"
Cohesion: 0.13
Nodes (10): Due, due(), accounts(), at(), main(), stock(), through_api(), wipe() (+2 more)

### Community 78 - "AppShell.tsx"
Cohesion: 0.12
Nodes (36): KitchenCanvas, ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton() (+28 more)

### Community 79 - "SFG Setup & Run Guide"
Cohesion: 0.22
Nodes (6): backend/Dockerfile (API image, no .env baked in), pnpm gen:api (OpenAPI -> TypeScript client), PostgreSQL dev DB via docker-compose (pgvector/pgvector:pg16), scripts.seed_data (demo account, 23-item catalog, 9 recipes), SFG Setup & Run Guide, Common errors & troubleshooting

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 82 - "KitchenAssistant.tsx"
Cohesion: 0.20
Nodes (20): Action(), run(), KitchenAssistant(), select(), send(), Pending, readActive(), Reply() (+12 more)

### Community 83 - "SqlAdvisoryRepository"
Cohesion: 0.08
Nodes (9): FoodKnowledgeChunk, NutritionFood, Recipe, RecipeIngredient, ShelfLifePrediction, ShoppingIdea, SqlAdvisoryRepository, download() (+1 more)

### Community 84 - "recognition/interfaces/router.py"
Cohesion: 0.07
Nodes (12): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), GeminiEmbedder, _keep_crops(), _run(), embed_with_retry() (+4 more)

### Community 85 - "with"
Cohesion: 0.12
Nodes (16): with, build-args, cache, cache-dependency-path, cache-from, cache-to, context, enable-cache (+8 more)

### Community 87 - "queryKeySerializer.gen"
Cohesion: 0.48
Nodes (6): isPlainObject(), JsonValue, queryKeyJsonReplacer(), serializeQueryKeyValue(), serializeSearchParams(), stringifyToJsonValue()

### Community 90 - "client"
Cohesion: 0.22
Nodes (5): client(), _gemini_with(), _Overloaded, _RateLimited, test_gemini_retries_only_when_overloaded()

### Community 91 - "useFoodState"
Cohesion: 0.14
Nodes (14): catalogListItems(), inventoryConsumeEntry(), inventoryCreateEntry(), inventoryDeleteEntry(), inventoryDiscardEntry(), inventoryUpdateEntry(), catalogListItemsOptions(), catalogListItemsQueryKey() (+6 more)

### Community 93 - "pnpm-workspace"
Cohesion: 0.33
Nodes (5): allowBuilds, @parcel/watcher, sharp, @swc/core, unrs-resolver

### Community 97 - "scan-sample"
Cohesion: 0.67
Nodes (4): Demo Scan Sample Image (3D kitchen scene), Fruit Bowl (orange, lemon, red tomato/apple), Stylized Green Kitchen Scene, Pastry / Cake with Strawberry

### Community 101 - "PushToggle.tsx"
Cohesion: 0.36
Nodes (10): bodyOf(), isIos(), keyBytes(), pushSubscribe(), PushToggle(), sameKey(), standalone(), supported() (+2 more)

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

### Community 111 - "LiquidGlass.tsx"
Cohesion: 0.25
Nodes (10): ExploreControls(), big, Box, CHANNELS, displacementMap(), keyOf(), LiquidGlass(), maps (+2 more)

### Community 113 - "PayloadTooLarge"
Cohesion: 0.16
Nodes (5): BodyLimitMiddleware, counted(), max_body(), _refuse(), PayloadTooLarge

### Community 150 - "needs_confirmation"
Cohesion: 0.25
Nodes (4): is_correction(), needs_confirmation(), test_hitl_rules(), test_tiered_on_the_real_models()

### Community 151 - "merged"
Cohesion: 0.43
Nodes (3): _base(), merged(), test_merged_sums_units_that_convert()

### Community 154 - "LangChainAssistant"
Cohesion: 0.40
Nodes (4): LangChainAssistant, test_agent_runs_tools_and_answers_after_the_last_round(), call(), go()

### Community 157 - "reactions.test.ts"
Cohesion: 0.33
Nodes (5): three@^0.187.0, reactorOf(), box(), room(), three

### Community 158 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9, eslint-config-next@16.4.5, eslint, eslint-config-next

### Community 163 - "core/gemini.py"
Cohesion: 0.06
Nodes (17): ask_json(), _chain(), client(), is_overloaded(), is_rate_limited(), GeminiIdeaWriter, IdeaGuess, IdeaList (+9 more)

### Community 164 - "allRoutes"
Cohesion: 0.67
Nodes (3): allRoutes(), readRoutes(), writeRoutes()

### Community 172 - "inventory/domain/repositories.py"
Cohesion: 0.24
Nodes (5): list_catalog_items(), list_categories(), CatalogItem, Category, CatalogRepository

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.22
Nodes (6): formDataBodySerializer, jsonBodySerializer, QuerySerializerOptionsObject, urlSearchParamsBodySerializer, ArrayStyle, ObjectStyle

### Community 178 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 179 - "confirm_scan"
Cohesion: 0.11
Nodes (15): ZoneAdviceRead, confirm_scan(), create_scan(), get_scan(), list_scans(), _match(), _read(), BoxRead (+7 more)

### Community 180 - "json"
Cohesion: 0.16
Nodes (5): main(), test_a_kitchen_hears_only_its_own_changes(), leaf(), main(), tile()

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "rate_limit.py"
Cohesion: 0.16
Nodes (5): TooManyRequests, bucket(), Limit, RateLimitMiddleware, test_limit_counts_per_key_and_resets_after_the_window()

### Community 193 - "meals_router.py"
Cohesion: 0.11
Nodes (20): DishDraftRead, DraftIngredientRead, FoodRead, MealCreate, MealDayRead, MealIngredientIn, MealIngredientRead, MealRead (+12 more)

### Community 194 - "cabinets"
Cohesion: 0.14
Nodes (11): bottle(), broccoli(), cabinets(), can(), carton(), fridge(), glass_jar(), handle() (+3 more)

### Community 195 - "open_shelves"
Cohesion: 0.29
Nodes (4): herb(), open_shelves(), plant(), pot()

### Community 206 - "inventory/infrastructure/repository.py"
Cohesion: 0.08
Nodes (22): Base, created_at(), one_of(), UUIDPk, Household, User, Section, FoodCategory (+14 more)

### Community 214 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

### Community 217 - "cabinets"
Cohesion: 0.33
Nodes (5): cabinets(), front_x(), front_z(), knob(), range_()

### Community 225 - "rag.py"
Cohesion: 0.17
Nodes (5): find_record(), Embedder, Source, test_semantic_fallback_needs_a_close_foodkeeper_chunk(), search()

### Community 246 - "reactions.ts"
Cohesion: 0.27
Nodes (11): at, bounce(), box, busy(), Draw, part(), prepare(), Rest (+3 more)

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

### Community 279 - "next.config.ts"
Cohesion: 0.25
Nodes (3): CSP, nextConfig, SECURITY_HEADERS

## Knowledge Gaps
- **56 isolated node(s):** `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge`, `Leaf Motif (freshness symbol)`, `Lime-on-Dark Brand Palette` (+51 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1208 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **73 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `CLAUDE` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.383) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SqlEntryRepository` (e.g. with `User` and `Entry`) actually correct?**
  _`SqlEntryRepository` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _56 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.013941524740118411 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `CLAUDE` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.383) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `SqlAdvisoryRepository` (e.g. with `Source` and `Ingredient`) actually correct?**
  _`SqlAdvisoryRepository` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `Generated SDK Calls A` be split into smaller, more focused modules?**
  _Cohesion score 0.012852492284276837 - nodes in this community are weakly interconnected._