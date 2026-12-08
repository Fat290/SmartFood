# Graph Report - apps  (2026-12-08)

## Corpus Check
- 341 files · ~345,830 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 26 file(s) not represented in the graph (top: .glb 9, (none) 7, .blend 4)

## Summary
- 3939 nodes · 10700 edges · 269 communities (120 shown, 149 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 545 edges (avg confidence: 0.88)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `e731810e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- Generated SDK Calls A
- inventory/domain/entities.py
- build_kitchen_scene.py
- assistant_router.py
- useFoodStore.ts
- ai/__init__.py
- UUID
- Identity Use Cases
- advisory/interfaces/router.py
- AIScanner.tsx
- application/shopping_ideas.py
- BaseModel
- application/assistant.py
- MealLog.tsx
- React Best Practices Skill
- 2-Tier AI Architecture for Fresh Food
- notification/interfaces/router.py
- sqlalchemy
- ideas_router.py
- datetime
- sdk.gen.ts
- advisory/application/use_cases.py
- publish
- Entry
- UUID
- providers.tsx
- application/shopping.py
- API Body Serializers
- build_kitchen_scene_v2.py
- tiered.py
- API Client Types
- Food Safety Guardrail (Rule 4.1)
- identity/domain/entities.py
- BarcodeLookup
- SettingsSheet.tsx
- scheduler.py
- publish
- UUID
- test_vision.py
- PushToggle.tsx
- Assistant Guardrail (cited figures only, proposals not writes)
- API Client Runtime
- Recognition bounded context (inference jobs, HITL correction)
- test_vision.py
- application/assistant.py
- ShoppingList.tsx
- Box
- AGENTS
- shopping_router.py
- list_entries
- tsconfig
- domain/assistant.py
- UUID
- docker-compose
- AGENTS
- devDependencies
- Part
- NutritionFood
- KitchenScene.tsx
- exceptions.py
- identity/interfaces/router.py
- AGENTS
- CLAUDE
- deps.py
- linear
- config.py
- params.gen
- Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- assistant_ai.py
- AGENTS
- cabinets
- SqlStorageRepository
- AppShell.tsx
- SFG Setup & Run Guide
- AGENTS
- server-cache-lru
- test_assistant_agent.py
- CookIdeas.tsx
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- KitchenAssistant.tsx
- Settings
- pnpm-workspace
- TieredVisionInference
- rendering-resource-hints
- scan-sample
- rendering-hoist-jsx
- rendering-svg-precision
- KitchenSheet.tsx
- cook_router.py
- badge-96
- icon-512
- kitchen_lightmap
- CLAUDE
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
- SignIn.tsx
- test_limits.py
- main.py
- SqlAdvisoryRepository
- gen_vapid.py
- recognition/interfaces/router.py
- events.py
- d24a95d8b665_backfill_shopping_aisles.py
- CatalogRepository
- Part
- bodySerializer.gen.ts
- fridge
- confirm_scan
- SqlCatalogRepository
- merged
- bake_lightmap
- make_icons.py
- build_kitchen_scene_v3.py
- is_overloaded
- test_advisory_rules.py
- meals_router.py
- config.py
- KitchenModel
- motionDuration
- SqlShoppingRepository
- test_store_crops_saves_each_corrected_item
- linear
- useFoodState
- cabinets
- dependencies
- foodkeeper_retriever.py
- reactions.ts
- scripts
- fridge
- meals.py
- get_session

## God Nodes (most connected - your core abstractions)
1. `useSceneStore` - 48 edges
2. `SqlAdvisoryRepository` - 46 edges
3. `SqlEntryRepository` - 46 edges
4. `motionDuration()` - 42 edges
5. `react` - 42 edges
6. `Base` - 38 edges
7. `createQueryKey()` - 38 edges
8. `EntryRepository` - 36 edges
9. `NotFound` - 34 edges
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

## Communities (269 total, 149 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.02
Nodes (219): advisoryMarkAllNotificationsRead(), householdsHouseholdEvents(), householdsJoinHousehold(), householdsReadHousehold(), householdsRenameHousehold(), mealsDeleteMeal(), mealsUploadMealPhoto(), shoppingAddIdea() (+211 more)

### Community 1 - "Generated SDK Calls A"
Cohesion: 0.01
Nodes (209): client, advisoryCalculatePredictions(), advisoryGetCalendar(), advisoryListNotifications(), advisoryMarkNotificationRead(), assistantListConversations(), authGoogleLogin(), authLogin() (+201 more)

### Community 2 - "inventory/domain/entities.py"
Cohesion: 0.09
Nodes (19): activity(), suggestions(), waste_report(), Activity, CategoryOutcome, Finished, MemberActivity, MemberOutcome (+11 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.07
Nodes (29): b3(), bake_lightmap(), bin_(), board(), build(), cabinets(), corner_plant(), floor() (+21 more)

### Community 4 - "assistant_router.py"
Cohesion: 0.07
Nodes (20): SqlAssistantRepository, ChatConversation, ChatMessage, ChatSummary, create_conversation(), delete_conversation(), get_conversation(), list_conversations() (+12 more)

### Community 5 - "useFoodStore.ts"
Cohesion: 0.05
Nodes (84): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), sectionForZone(), sectionOf(), sectionsOf() (+76 more)

### Community 6 - "ai/__init__.py"
Cohesion: 0.13
Nodes (6): FreshnessClassifier, ObjectDetector, VisionInference, GeminiVisionInference, get_inference(), load_tiered()

### Community 7 - "UUID"
Cohesion: 0.09
Nodes (26): Base, created_at(), one_of(), UUIDPk, FoodKnowledgeChunk, Recipe, RecipeIngredient, ShelfLifePrediction (+18 more)

### Community 8 - "Identity Use Cases"
Cohesion: 0.12
Nodes (21): Conflict, hash_password(), _detach(), get_household(), get_me(), google_login(), join_household(), leave_household() (+13 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.09
Nodes (28): scale(), get_embedder(), records(), calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read() (+20 more)

### Community 10 - "AIScanner.tsx"
Cohesion: 0.11
Nodes (25): AIScanner(), reset(), start(), startSample(), fromItem(), groupItems(), NO_BOXES, Row (+17 more)

### Community 11 - "application/shopping_ideas.py"
Cohesion: 0.10
Nodes (13): add_idea(), ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), _allergic(), clean(), context_text() (+5 more)

### Community 12 - "BaseModel"
Cohesion: 0.18
Nodes (20): MealIngredientIn, ActivityRead, CatalogItemRead, CategoryOutcomeRead, CategoryRead, DayOutcomeRead, EntryCreate, EntryRead (+12 more)

### Community 13 - "application/assistant.py"
Cohesion: 0.10
Nodes (22): Ingredient, FoodKeeperRecord, match_record(), _plain(), predict(), StorageWindow, suggest_zone(), to_days() (+14 more)

### Community 14 - "MealLog.tsx"
Cohesion: 0.14
Nodes (28): MealJourney(), amount(), isoDay(), MACROS, Macros(), MealLog(), MealRow(), newId() (+20 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.24
Nodes (6): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API

### Community 17 - "notification/interfaces/router.py"
Cohesion: 0.16
Nodes (7): push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe(), unsubscribe()

### Community 18 - "sqlalchemy"
Cohesion: 0.06
Nodes (17): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade() (+9 more)

### Community 19 - "ideas_router.py"
Cohesion: 0.14
Nodes (9): get_idea_writer(), add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead, list_ideas() (+1 more)

### Community 20 - "datetime"
Cohesion: 0.11
Nodes (21): InvalidInput, NotFound, _check_section(), create_entry(), delete_entry(), history(), list_entries(), list_storage() (+13 more)

### Community 21 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (144): advisoryStorageAdvice(), assistantCreateConversation(), assistantDeleteConversation(), assistantGetConversation(), cookListCookIdeas(), cookSaveCookIdea(), householdsRegenerateInviteCode(), householdsRemoveMember() (+136 more)

### Community 22 - "advisory/application/use_cases.py"
Cohesion: 0.10
Nodes (18): AdvisoryRepository, calculate_predictions(), calendar(), find_record(), generate_notifications(), list_notifications(), mark_all_read(), mark_read() (+10 more)

### Community 23 - "publish"
Cohesion: 0.14
Nodes (8): consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history(), entry_read(), _outcome(), update_entry()

### Community 24 - "Entry"
Cohesion: 0.10
Nodes (17): advice(), days_left(), freshness_score(), is_expiring_soon(), take(), urgency_key(), zone_of(), main() (+9 more)

### Community 25 - "UUID"
Cohesion: 0.12
Nodes (10): get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), ReviewedItem, Scan, ScanSummary (+2 more)

### Community 27 - "providers.tsx"
Cohesion: 0.06
Nodes (46): doto, jakarta, metadata, RootLayout(), viewport, Providers(), registered, requestId (+38 more)

### Community 28 - "application/shopping.py"
Cohesion: 0.14
Nodes (8): add_item(), clear_bought(), delete_item(), _item(), list_items(), update_item(), ShoppingItem, ShoppingRepository

### Community 29 - "API Body Serializers"
Cohesion: 0.19
Nodes (19): buildUrl(), createQuerySerializer(), ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode(), separatorObjectExplode() (+11 more)

### Community 30 - "build_kitchen_scene_v2.py"
Cohesion: 0.15
Nodes (11): bin_(), board(), build(), corner_plant(), herb(), island(), normal_from(), pot() (+3 more)

### Community 31 - "tiered.py"
Cohesion: 0.13
Nodes (13): DetectedFood, Opinion, is_correction(), needs_confirmation(), _box(), _probability(), to_detections(), GeminiItem (+5 more)

### Community 32 - "API Client Types"
Cohesion: 0.15
Nodes (22): ReqInit, BuildUrlFn, Client, ClientOptions, Config, CreateClientConfig, MethodFn, OmitKeys (+14 more)

### Community 33 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.18
Nodes (6): freshness_routing.json (7 routed classes), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 34 - "identity/domain/entities.py"
Cohesion: 0.12
Nodes (7): Household, Member, new_invite_code(), normalize_code(), SqlHouseholdRepository, SqlUserRepository, _to_entity()

### Community 35 - "BarcodeLookup"
Cohesion: 0.11
Nodes (10): barcode(), BarcodeLookup, valid_gtin(), BarcodeCache, SqlBarcodeCache, test_ai_ideas_once_a_day_then_added_or_dismissed(), ideas(), test_gtin_check_digit() (+2 more)

### Community 36 - "SettingsSheet.tsx"
Cohesion: 0.07
Nodes (45): Action(), run(), Account(), Failure(), Group, GroupBody(), GROUPS, InlineName() (+37 more)

### Community 37 - "scheduler.py"
Cohesion: 0.15
Nodes (4): raise_reminders(), start(), enabled(), WebPushSender

### Community 38 - "publish"
Cohesion: 0.15
Nodes (12): publish(), _household(), join_household(), leave_household(), read_household(), read_kitchen_profile(), regenerate_invite_code(), remove_member() (+4 more)

### Community 39 - "UUID"
Cohesion: 0.07
Nodes (9): SqlPushSubscriptions, ScanItem, _opinion(), SqlScanRepository, at(), main(), stock(), through_api() (+1 more)

### Community 40 - "test_vision.py"
Cohesion: 0.15
Nodes (15): OnnxItem, clean_image(), _answer(), _check(), _gemini_with(), _Overloaded, _RateLimited, cross_check() (+7 more)

### Community 41 - "PushToggle.tsx"
Cohesion: 0.29
Nodes (12): bodyOf(), isIos(), keyBytes(), pushSubscribe(), PushToggle(), sameKey(), standalone(), supported() (+4 more)

### Community 42 - "Assistant Guardrail (cited figures only, proposals not writes)"
Cohesion: 0.31
Nodes (6): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY)

### Community 43 - "API Client Runtime"
Cohesion: 0.18
Nodes (16): createClient(), checkForExistence(), createInterceptors(), defaultHeaders, defaultQuerySerializer, ErrInterceptor, getParseAs(), headersEntries() (+8 more)

### Community 44 - "Recognition bounded context (inference jobs, HITL correction)"
Cohesion: 0.22
Nodes (4): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys), Anti-overload limits (daily scan/chat quotas, per-IP rate limits, inference concurrency)

### Community 45 - "test_vision.py"
Cohesion: 0.09
Nodes (14): candidates(), choose(), decode(), letterbox(), merge_views(), nms(), OnnxClassifier, probabilities() (+6 more)

### Community 46 - "application/assistant.py"
Cohesion: 0.07
Nodes (18): answer(), AssistantModel, ChatStore, _clean(), Done, history_of(), NutritionSearch, profile_text() (+10 more)

### Community 47 - "ShoppingList.tsx"
Cohesion: 0.17
Nodes (21): foodIcon(), Cart(), CartRow(), IdeaCard(), ShoppingSheet(), STEP, Stepper(), draw() (+13 more)

### Community 48 - "Box"
Cohesion: 0.21
Nodes (6): Box, MockVisionInference, crop(), test_crop_is_the_padded_box(), test_photos_are_resized_to_1920(), InstantMock

### Community 50 - "shopping_router.py"
Cohesion: 0.10
Nodes (21): SqlRecordRepository, BarcodeRead, KitchenActivityRead, ShoppingItemRead, ShoppingItemUpdate, SuggestionRead, WasteReportRead, add_item() (+13 more)

### Community 51 - "list_entries"
Cohesion: 0.12
Nodes (4): get_summary(), list_categories(), list_entries(), list_items()

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.11
Nodes (16): check_reply(), _keeps(), _kinds(), plain_history(), Reply, visible_so_far(), nutrients_of(), parse() (+8 more)

### Community 54 - "UUID"
Cohesion: 0.07
Nodes (26): delete_accounts(), client(), events(), FakeAssistant, test_shelf_life_calendar_reminders_recipes_assistant(), client(), _db_up(), test_health() (+18 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "devDependencies"
Cohesion: 0.10
Nodes (26): eslintConfig, devDependencies, eslint@^9, eslint-config-next@16.4.5, @hey-api/openapi-ts@^0.99.0, tailwindcss@^4, @tailwindcss/turbopack@^4, @types/node@^20 (+18 more)

### Community 58 - "Part"
Cohesion: 0.16
Nodes (3): b3(), floor(), Part

### Community 59 - "NutritionFood"
Cohesion: 0.24
Nodes (4): _words(), NutritionFood, download(), main()

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.06
Nodes (37): Action, aim, BURNER, CameraRig(), enamelSheen(), FLAME, FLAMES, flat (+29 more)

### Community 61 - "exceptions.py"
Cohesion: 0.14
Nodes (10): domain_error_handler(), DomainError, Forbidden, _message(), payload_too_large_handler(), Unavailable, validation_error_handler(), category_from_tags() (+2 more)

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.11
Nodes (19): google_login(), login(), logout(), read_me(), register(), _signed_in(), update_me(), _user() (+11 more)

### Community 64 - "CLAUDE"
Cohesion: 0.16
Nodes (6): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Desktop layout (rail, top pill nav, 3D studio split), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums), create-next-app boilerplate README

### Community 65 - "deps.py"
Cohesion: 0.09
Nodes (9): get_current_household_id(), get_current_user_id(), Unauthorized, create_access_token(), read_access_token(), verify_password(), login(), GoogleIdentity (+1 more)

### Community 66 - "linear"
Cohesion: 0.15
Nodes (8): checker(), gingham(), grain(), granite(), linear(), noise(), stripes(), wood()

### Community 67 - "config.py"
Cohesion: 0.05
Nodes (17): TooManyRequests, ask_json(), client(), bucket(), Limit, RateLimitMiddleware, GeminiEmbedder, GeminiIdeaWriter (+9 more)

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
Cohesion: 0.17
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 74 - "assistant_ai.py"
Cohesion: 0.08
Nodes (8): get_assistant(), LangChainAssistant, _messages(), State, system_prompt(), _text(), _tool(), run()

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 76 - "cabinets"
Cohesion: 0.22
Nodes (6): bottle(), cabinets(), can(), handle(), oven(), pantry_cabinet()

### Community 77 - "SqlStorageRepository"
Cohesion: 0.24
Nodes (3): Section, SqlStorageRepository, list_locations()

### Community 78 - "AppShell.tsx"
Cohesion: 0.10
Nodes (41): ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton(), MealsPanel() (+33 more)

### Community 79 - "SFG Setup & Run Guide"
Cohesion: 0.22
Nodes (6): backend/Dockerfile (API image, no .env baked in), pnpm gen:api (OpenAPI -> TypeScript client), PostgreSQL dev DB via docker-compose (pgvector/pgvector:pg16), scripts.seed_data (demo account, 23-item catalog, 9 recipes), SFG Setup & Run Guide, Common errors & troubleshooting

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 83 - "test_assistant_agent.py"
Cohesion: 0.06
Nodes (20): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), _keep_crops(), Chats, NoStock, Recorder (+12 more)

### Community 85 - "CookIdeas.tsx"
Cohesion: 0.12
Nodes (27): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), PEOPLE, round2(), SaveButton() (+19 more)

### Community 87 - "queryKeySerializer.gen"
Cohesion: 0.48
Nodes (6): isPlainObject(), JsonValue, queryKeyJsonReplacer(), serializeQueryKeyValue(), serializeSearchParams(), stringifyToJsonValue()

### Community 91 - "KitchenAssistant.tsx"
Cohesion: 0.22
Nodes (18): KitchenAssistant(), select(), send(), Pending, readActive(), Reply(), withoutCitations(), writeActive() (+10 more)

### Community 93 - "pnpm-workspace"
Cohesion: 0.33
Nodes (5): allowBuilds, @parcel/watcher, sharp, @swc/core, unrs-resolver

### Community 94 - "TieredVisionInference"
Cohesion: 0.16
Nodes (6): CrossCheck, TieredVisionInference, test_a_failed_cross_check_keeps_only_the_surer_boxes(), test_a_hanging_cross_check_is_asked_again(), detect(), test_only_the_fruit_classifier_runs()

### Community 97 - "scan-sample"
Cohesion: 0.67
Nodes (4): Demo Scan Sample Image (3D kitchen scene), Fruit Bowl (orange, lemon, red tomato/apple), Stylized Green Kitchen Scene, Pastry / Cake with Strawberry

### Community 101 - "KitchenSheet.tsx"
Cohesion: 0.25
Nodes (13): Feed(), KIND, Kitchen(), KitchenSheet(), ActivityLine, activityLines(), householdsJoinHouseholdMutation(), householdsLeaveHouseholdMutation() (+5 more)

### Community 102 - "cook_router.py"
Cohesion: 0.10
Nodes (24): get_cook_writer(), kitchen_text(), _dish(), _json(), SqlCookRepository, CookIdea, ask_cook_ideas(), cook_meal_draft() (+16 more)

### Community 103 - "badge-96"
Cohesion: 0.67
Nodes (3): Notification Badge Icon (96px white leaf), Leaf Motif (fresh food symbol), PWA Push Notification Badge

### Community 104 - "icon-512"
Cohesion: 0.67
Nodes (3): SFG PWA App Icon 512px (lime leaf on dark rounded square), Leaf Motif (freshness symbol), Lime-on-Dark Brand Palette

### Community 105 - "kitchen_lightmap"
Cohesion: 0.67
Nodes (3): Kitchen Baked Lightmap Texture Atlas, Baked Window Light Shadows, Packed UV Islands (Kitchen Meshes)

### Community 157 - "SignIn.tsx"
Cohesion: 0.17
Nodes (19): HomePage(), KitchenCanvas, AuthGate(), Field(), GoogleButton(), Gsi, SignInScreen(), Bone() (+11 more)

### Community 158 - "test_limits.py"
Cohesion: 0.16
Nodes (6): test_oversized_bodies_are_refused_with_413(), test_rate_limit_answers_429_per_ip(), test_rate_limit_buckets(), test_unit_whitelist_matches_the_database_check(), test_units_quantities_and_paging(), test_validation_errors_are_readable_and_never_echo_the_input()

### Community 159 - "main.py"
Cohesion: 0.08
Nodes (8): BodyLimitMiddleware, counted(), max_body(), _refuse(), PayloadTooLarge, health(), lifespan(), operation_id()

### Community 162 - "SqlAdvisoryRepository"
Cohesion: 0.13
Nodes (3): SqlAdvisoryRepository, Notification, test_push_subscriptions_and_reminders()

### Community 164 - "recognition/interfaces/router.py"
Cohesion: 0.27
Nodes (9): ZoneAdviceRead, BoxRead, ConfirmItem, ConfirmRequest, ConfirmResponse, OpinionRead, ScanItemRead, ScanRead (+1 more)

### Community 172 - "CatalogRepository"
Cohesion: 0.48
Nodes (4): list_catalog_items(), list_categories(), Category, CatalogRepository

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.13
Nodes (16): AuthToken, BodySerializer, formDataBodySerializer, jsonBodySerializer, QuerySerializer, QuerySerializerOptions, QuerySerializerOptionsObject, urlSearchParamsBodySerializer (+8 more)

### Community 178 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 179 - "confirm_scan"
Cohesion: 0.13
Nodes (6): confirm_scan(), create_scan(), get_scan(), list_scans(), _read(), _run()

### Community 180 - "SqlCatalogRepository"
Cohesion: 0.38
Nodes (3): CatalogItem, SqlCatalogRepository, _match()

### Community 185 - "merged"
Cohesion: 0.43
Nodes (3): _base(), merged(), test_merged_sums_units_that_convert()

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 188 - "make_icons.py"
Cohesion: 0.31
Nodes (3): leaf(), main(), tile()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "is_overloaded"
Cohesion: 0.28
Nodes (5): _chain(), is_overloaded(), is_rate_limited(), test_overload_is_recognised(), test_rate_limit_is_recognised_on_both_sdk_surfaces()

### Community 192 - "test_advisory_rules.py"
Cohesion: 0.09
Nodes (30): check(), Checked, clean(), CookIngredient, Dish, Kitchen, stock_key(), usable() (+22 more)

### Community 193 - "meals_router.py"
Cohesion: 0.09
Nodes (22): SqlMealRepository, MealLog, DishDraftRead, DraftIngredientRead, FoodRead, MealCreate, MealDayRead, MealIngredientRead (+14 more)

### Community 194 - "config.py"
Cohesion: 0.12
Nodes (3): CloudinaryImageStorage, LocalImageStorage, main()

### Community 195 - "KitchenModel"
Cohesion: 0.25
Nodes (11): actionOf(), hitOf(), isFloor(), KitchenModel(), meshesOpening(), meshesUnder(), setupLightMap(), softDot() (+3 more)

### Community 196 - "motionDuration"
Cohesion: 0.09
Nodes (40): CSP, nextConfig, SECURITY_HEADERS, metadata, NotFoundPage(), ExploreControls(), LiquidBackdrop(), paletteAt() (+32 more)

### Community 206 - "SqlShoppingRepository"
Cohesion: 0.10
Nodes (5): _entries(), _entry(), _shopping(), SqlEntryRepository, SqlShoppingRepository

### Community 214 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

### Community 216 - "useFoodState"
Cohesion: 0.14
Nodes (14): catalogListItems(), inventoryConsumeEntry(), inventoryCreateEntry(), inventoryDeleteEntry(), inventoryDiscardEntry(), inventoryUpdateEntry(), catalogListItemsOptions(), catalogListItemsQueryKey() (+6 more)

### Community 217 - "cabinets"
Cohesion: 0.33
Nodes (5): cabinets(), front_x(), front_z(), knob(), range_()

### Community 222 - "dependencies"
Cohesion: 0.10
Nodes (21): dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0, next@16.4.5, next-intl@^4.15.1, postprocessing@^6.39.6, react@19.3.0 (+13 more)

### Community 225 - "foodkeeper_retriever.py"
Cohesion: 0.09
Nodes (7): Due, due(), kitchen_line(), FoodKeeperRetriever, test_kitchen_lines(), test_notifications_are_hard_coded_by_state(), test_recheck_reminder_replaces_use_soon_when_stale()

### Community 246 - "reactions.ts"
Cohesion: 0.22
Nodes (13): three@^0.187.0, at, bounce(), box, busy(), Draw, part(), prepare() (+5 more)

### Community 249 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, dev, gen:api, lint, openapi:export, start

### Community 250 - "fridge"
Cohesion: 0.20
Nodes (7): broccoli(), carton(), fridge(), glass_jar(), open_shelves(), jar(), plant()

### Community 255 - "meals.py"
Cohesion: 0.15
Nodes (8): portion(), same_food(), streak(), total(), _words(), test_a_match_must_name_the_same_food(), test_portion_and_total_come_from_usda_per_100g(), test_streak_counts_days_in_a_row_up_to_today()

## Knowledge Gaps
- **56 isolated node(s):** `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge`, `Leaf Motif (freshness symbol)`, `Lime-on-Dark Brand Palette` (+51 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1140 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **149 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `CLAUDE` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.373) - this node is a cross-community bridge._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _56 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.017564788153023446 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `CLAUDE` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.373) - this node is a cross-community bridge._
- **Should `Generated SDK Calls A` be split into smaller, more focused modules?**
  _Cohesion score 0.012804739120528595 - nodes in this community are weakly interconnected._
- **Why does `react` connect `motionDuration` to `SettingsSheet.tsx`, `useFoodStore.ts`, `KitchenSheet.tsx`, `PushToggle.tsx`, `AIScanner.tsx`, `KitchenAssistant.tsx`, `AppShell.tsx`, `MealLog.tsx`, `ShoppingList.tsx`, `CookIdeas.tsx`, `devDependencies`, `providers.tsx`, `KitchenScene.tsx`, `SignIn.tsx`, `dependencies`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Should `inventory/domain/entities.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08603145235892692 - nodes in this community are weakly interconnected._