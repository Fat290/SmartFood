# Graph Report - apps  (2026-12-02)

## Corpus Check
- 326 files · ~313,382 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 20 file(s) not represented in the graph (top: (none) 7, .blend 4, .glb 3)

## Summary
- 3591 nodes · 9572 edges · 244 communities (111 shown, 133 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 511 edges (avg confidence: 0.88)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `a08731a3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- Generated SDK Calls A
- inventory/domain/entities.py
- build_kitchen_scene.py
- assistant_router.py
- useFoodStore.ts
- sdk.gen.ts
- shelf_life.py
- Identity Use Cases
- advisory/interfaces/router.py
- EntryRepository
- test_history.py
- AppShell.tsx
- react
- AIScanner.tsx
- React Best Practices Skill
- 2-Tier AI Architecture for Fresh Food
- notification/interfaces/router.py
- sqlalchemy
- ask_ideas
- inventory/application/use_cases.py
- Toolbox
- useFoodState
- inventory/interfaces/router.py
- ShoppingList.tsx
- UUID
- providers.tsx
- clean_image
- API Body Serializers
- Part
- analyze_meal
- API Client Types
- AdvisoryRepository
- identity/domain/entities.py
- PayloadTooLarge
- SettingsSheet.tsx
- test_advisory_rules.py
- BaseModel
- tiered.py
- recognition/interfaces/router.py
- meal_ai.py
- scheduler.py
- API Client Runtime
- dependencies
- test_vision.py
- ai/__init__.py
- NotFound.tsx
- devDependencies
- AGENTS
- LiquidGlass.tsx
- ideas_router.py
- tsconfig
- domain/assistant.py
- collections_abc
- docker-compose
- AGENTS
- make_icons.py
- Part
- test_assistant_agent.py
- KitchenScene.tsx
- client
- identity/interfaces/router.py
- AGENTS
- CLAUDE
- get_current_user_id
- linear
- Food Safety Guardrail (Rule 4.1)
- params.gen
- security.py
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- notifications.py
- AGENTS
- cabinets
- application/assistant.py
- FakeAssistant
- README
- AGENTS
- server-cache-lru
- CLAUDE
- meals.py
- open_shelves
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- meals_router.py
- KitchenAssistant.tsx
- @types/react@^19
- pnpm-workspace
- env.py
- rendering-resource-hints
- scan-sample
- rendering-hoist-jsx
- rendering-svg-precision
- inventory/infrastructure/repository.py
- scripts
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
- assistant_ai.py
- MealLog.tsx
- d24a95d8b665_backfill_shopping_aisles.py
- PushToggle.tsx
- Part
- bodySerializer.gen.ts
- fridge
- analyze_meal
- package.json
- create_meal
- bake_lightmap
- test_households.py
- build_kitchen_scene_v3.py
- rag.py
- .__call__
- DishGuess
- storage.py
- eslint.config.mjs
- linear
- gen_vapid.py
- foodkeeper_retriever.py
- cabinets
- fooddata.py
- Settings
- Any
- toolbox
- ._graph
- LangChainAssistant
- Recorder
- publish
- health
- next.config.ts

## God Nodes (most connected - your core abstractions)
1. `SqlAdvisoryRepository` - 44 edges
2. `useLabels()` - 44 edges
3. `SqlEntryRepository` - 42 edges
4. `motionDuration()` - 40 edges
5. `react` - 40 edges
6. `Base` - 37 edges
7. `EntryRepository` - 36 edges
8. `UUIDPk` - 33 edges
9. `Entry` - 32 edges
10. `createQueryKey()` - 32 edges

## Surprising Connections (you probably didn't know these)
- `UX laws (Fitts, Hick/Miller, Doherty)` --conceptually_related_to--> `Assistant Guardrail (cited figures only, proposals not writes)`  [INFERRED]
  frontend/DESIGN.md → backend/CLAUDE.md
- `test_tiles_cover_the_photo_and_merge_cut_boxes()` --indirect_call--> `tiles()`  [INFERRED]
  backend/tests/test_vision.py → frontend/scripts/build_kitchen_scene.py
- `Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector)` --references--> `USDA FoodKeeper`  [EXTRACTED]
  frontend/DESIGN.md → CLAUDE.md
- `Scanning & Human-in-the-Loop UX (UC1, UC11)` --conceptually_related_to--> `Recognition bounded context (inference jobs, HITL correction)`  [INFERRED]
  frontend/CLAUDE.md → backend/CLAUDE.md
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

## Communities (244 total, 133 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.02
Nodes (190): advisoryCalculatePredictions(), assistantCreateConversation(), authGoogleLogin(), householdsHouseholdEvents(), householdsRemoveMember(), shoppingAddIdea(), shoppingDeleteItem(), usersReadKitchenProfile() (+182 more)

### Community 1 - "Generated SDK Calls A"
Cohesion: 0.01
Nodes (178): client, advisoryListNotifications(), advisoryMarkAllNotificationsRead(), advisoryMarkNotificationRead(), advisoryStorageAdvice(), assistantListConversations(), authLogout(), catalogListCategories() (+170 more)

### Community 2 - "inventory/domain/entities.py"
Cohesion: 0.05
Nodes (34): Unavailable, add_item(), barcode(), clear_bought(), delete_item(), _item(), list_items(), suggestions() (+26 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.07
Nodes (29): b3(), bake_lightmap(), bin_(), board(), build(), cabinets(), corner_plant(), floor() (+21 more)

### Community 4 - "assistant_router.py"
Cohesion: 0.06
Nodes (19): SqlAssistantRepository, ChatConversation, ChatMessage, create_conversation(), delete_conversation(), get_conversation(), list_conversations(), _message() (+11 more)

### Community 5 - "useFoodStore.ts"
Cohesion: 0.08
Nodes (73): CompartmentBar(), compartmentOf(), itemsIn(), sectionForZone(), sectionOf(), sectionsOf(), ExpiringPriority(), priorityOf() (+65 more)

### Community 6 - "sdk.gen.ts"
Cohesion: 0.01
Nodes (128): advisoryGetCalendar(), assistantDeleteConversation(), assistantGetConversation(), authLogin(), authRegister(), householdsJoinHousehold(), householdsRenameHousehold(), inventoryWasteReport() (+120 more)

### Community 7 - "shelf_life.py"
Cohesion: 0.09
Nodes (21): FoodKeeperRecord, match_record(), _plain(), predict(), StorageWindow, suggest_zone(), to_days(), _vi_target() (+13 more)

### Community 8 - "Identity Use Cases"
Cohesion: 0.12
Nodes (22): Conflict, Forbidden, verify_password(), _detach(), get_household(), get_me(), google_login(), join_household() (+14 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.07
Nodes (31): scale(), get_embedder(), SqlAdvisoryRepository, calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read() (+23 more)

### Community 10 - "EntryRepository"
Cohesion: 0.11
Nodes (16): _stock(), storage_advice(), list_entries(), summary(), Entry, EntryRepository, advice(), days_left() (+8 more)

### Community 11 - "test_history.py"
Cohesion: 0.15
Nodes (8): clean_image(), crop(), test_crop_is_the_padded_box(), test_history_recheck_and_category(), test_store_crops_saves_each_corrected_item(), test_photos_are_resized_to_1920(), test_clean_image_refuses_non_images(), test_clean_image_refuses_pixel_bombs()

### Community 12 - "AppShell.tsx"
Cohesion: 0.09
Nodes (41): KitchenCanvas, ApiStatus(), AppShell(), BAR, BottomBar(), CartButton(), InventoryPanel(), NotifyButton() (+33 more)

### Community 13 - "react"
Cohesion: 0.15
Nodes (22): HomePage(), ScanHistory(), AuthGate(), Field(), GoogleButton(), Gsi, SignInScreen(), Bone() (+14 more)

### Community 14 - "AIScanner.tsx"
Cohesion: 0.11
Nodes (25): AIScanner(), reset(), start(), startSample(), fromItem(), groupItems(), NO_BOXES, Row (+17 more)

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.11
Nodes (10): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API (+2 more)

### Community 17 - "notification/interfaces/router.py"
Cohesion: 0.11
Nodes (9): enabled(), SqlPushSubscriptions, push_status(), PushKeys, PushStatusRead, PushSubscribe, PushUnsubscribe, subscribe() (+1 more)

### Community 18 - "sqlalchemy"
Cohesion: 0.03
Nodes (42): upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade(), upgrade() (+34 more)

### Community 19 - "ask_ideas"
Cohesion: 0.15
Nodes (8): add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd, IdeaRead, IdeasRead, list_ideas(), _read()

### Community 20 - "inventory/application/use_cases.py"
Cohesion: 0.09
Nodes (20): NotFound, _check_section(), create_entry(), delete_entry(), history(), list_catalog_items(), list_categories(), list_storage() (+12 more)

### Community 21 - "Toolbox"
Cohesion: 0.19
Nodes (5): _clean(), Retriever, Toolbox, Cited, describe()

### Community 22 - "useFoodState"
Cohesion: 0.14
Nodes (14): catalogListItems(), inventoryConsumeEntry(), inventoryCreateEntry(), inventoryDeleteEntry(), inventoryDiscardEntry(), inventoryUpdateEntry(), catalogListItemsOptions(), catalogListItemsQueryKey() (+6 more)

### Community 23 - "inventory/interfaces/router.py"
Cohesion: 0.08
Nodes (12): consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history(), entry_read(), get_summary(), list_entries() (+4 more)

### Community 24 - "ShoppingList.tsx"
Cohesion: 0.19
Nodes (18): Cart(), CartRow(), IdeaCard(), ShoppingSheet(), STEP, Stepper(), draw(), Line (+10 more)

### Community 25 - "UUID"
Cohesion: 0.08
Nodes (20): NewEntry, confirm_scan(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), ReviewedItem (+12 more)

### Community 27 - "providers.tsx"
Cohesion: 0.08
Nodes (34): zustand@^5.1.0, doto, jakarta, metadata, RootLayout(), viewport, Providers(), registered (+26 more)

### Community 28 - "clean_image"
Cohesion: 0.18
Nodes (5): is_correction(), needs_confirmation(), load_tiered(), test_hitl_rules(), test_tiered_on_the_real_models()

### Community 29 - "API Body Serializers"
Cohesion: 0.20
Nodes (18): createQuerySerializer(), ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode(), separatorObjectExplode(), serializeArrayParam() (+10 more)

### Community 30 - "Part"
Cohesion: 0.27
Nodes (10): bin_(), board(), build(), corner_plant(), floor(), island(), Part, room() (+2 more)

### Community 31 - "analyze_meal"
Cohesion: 0.15
Nodes (3): GeminiDishReader, get_dish_reader(), analyze_meal()

### Community 32 - "API Client Types"
Cohesion: 0.13
Nodes (22): API_URL, createClientConfig(), CreateClientConfig, BuildUrlFn, Client, ClientOptions, Config, CreateClientConfig (+14 more)

### Community 33 - "AdvisoryRepository"
Cohesion: 0.18
Nodes (9): AdvisoryRepository, calculate_predictions(), calendar(), generate_notifications(), list_notifications(), mark_all_read(), mark_read(), Prediction (+1 more)

### Community 34 - "identity/domain/entities.py"
Cohesion: 0.13
Nodes (7): Household, Member, new_invite_code(), normalize_code(), SqlHouseholdRepository, SqlUserRepository, _to_entity()

### Community 35 - "PayloadTooLarge"
Cohesion: 0.16
Nodes (5): BodyLimitMiddleware, counted(), max_body(), _refuse(), PayloadTooLarge

### Community 36 - "SettingsSheet.tsx"
Cohesion: 0.11
Nodes (34): Account(), Failure(), Group, GroupBody(), GROUPS, Household(), InlineName(), Kitchen() (+26 more)

### Community 37 - "test_advisory_rules.py"
Cohesion: 0.15
Nodes (18): plan_meals(), suggest_recipes(), _best_first(), _fits(), Ingredient, _match(), plan_week(), _plannable() (+10 more)

### Community 38 - "BaseModel"
Cohesion: 0.11
Nodes (28): BarcodeRead, CatalogItemRead, CategoryOutcomeRead, CategoryRead, DayOutcomeRead, EntryCreate, EntryRead, EntryUpdate (+20 more)

### Community 39 - "tiered.py"
Cohesion: 0.10
Nodes (16): DetectedFood, Opinion, _box(), GeminiVisionInference, _probability(), to_detections(), CheckedItem, CrossCheck (+8 more)

### Community 40 - "recognition/interfaces/router.py"
Cohesion: 0.05
Nodes (22): get_session(), domain_error_handler(), DomainError, InvalidInput, _message(), payload_too_large_handler(), TooManyRequests, Unauthorized (+14 more)

### Community 41 - "meal_ai.py"
Cohesion: 0.16
Nodes (6): ask_json(), client(), GeminiEmbedder, GeminiIdeaWriter, get_idea_writer(), embed_with_retry()

### Community 42 - "scheduler.py"
Cohesion: 0.22
Nodes (3): raise_reminders(), start(), WebPushSender

### Community 43 - "API Client Runtime"
Cohesion: 0.18
Nodes (19): createClient(), ReqInit, buildUrl(), checkForExistence(), createConfig(), createInterceptors(), defaultHeaders, defaultQuerySerializer (+11 more)

### Community 44 - "dependencies"
Cohesion: 0.13
Nodes (15): dependencies, gsap@^3.15.1, lucide-react@^1.72.0, next-intl@^4.15.1, react@19.3.0, react-dom@19.3.0, @react-three/drei@^10.7.9, @react-three/fiber@^9.8.2 (+7 more)

### Community 45 - "test_vision.py"
Cohesion: 0.08
Nodes (20): candidates(), decode(), letterbox(), merge_views(), nms(), OnnxClassifier, probabilities(), _session() (+12 more)

### Community 46 - "ai/__init__.py"
Cohesion: 0.12
Nodes (7): Box, FreshnessClassifier, ObjectDetector, VisionInference, get_inference(), MockVisionInference, InstantMock

### Community 47 - "NotFound.tsx"
Cohesion: 0.18
Nodes (11): next@16.4.5, metadata, NotFoundPage(), LiquidBackdrop(), paletteAt(), rgb(), RGB, STOPS (+3 more)

### Community 48 - "devDependencies"
Cohesion: 0.12
Nodes (15): devDependencies, @hey-api/openapi-ts@^0.99.0, tailwindcss@^4, @tailwindcss/turbopack@^4, @types/node@^20, @types/react-dom@^19, @types/three@^0.187.0, typescript@^5 (+7 more)

### Community 50 - "LiquidGlass.tsx"
Cohesion: 0.29
Nodes (9): Box, CHANNELS, Chromium, displacementMap(), keyOf(), LiquidGlass(), maps, skip() (+1 more)

### Community 51 - "ideas_router.py"
Cohesion: 0.11
Nodes (13): add_idea(), ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), _allergic(), clean(), context_text() (+5 more)

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.16
Nodes (12): check_reply(), _keeps(), _kinds(), plain_history(), Reply, visible_so_far(), test_a_list_that_lost_every_figure_loses_its_intro_and_says_why(), test_citations_are_renumbered_and_unknown_ones_dropped() (+4 more)

### Community 54 - "collections_abc"
Cohesion: 0.05
Nodes (26): valid_gtin(), _base(), merged(), _cell(), delete_accounts(), client(), _db_up(), test_health() (+18 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "make_icons.py"
Cohesion: 0.36
Nodes (3): leaf(), main(), tile()

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.08
Nodes (37): addToyLook(), CameraRig(), FRIDGE_MOTION, FRUIT, GLASS, GLOSSY, Grade(), hitOf() (+29 more)

### Community 61 - "client"
Cohesion: 0.24
Nodes (6): client(), client(), jpeg_with_gps(), test_clean_image_drops_exif_and_applies_rotation(), test_merged_detections_become_one_entry(), test_scan_review_confirm()

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.09
Nodes (30): google_login(), _household(), join_household(), leave_household(), login(), logout(), read_household(), read_kitchen_profile() (+22 more)

### Community 64 - "CLAUDE"
Cohesion: 0.13
Nodes (9): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Desktop layout (rail, top pill nav, 3D studio split), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums) (+1 more)

### Community 66 - "linear"
Cohesion: 0.14
Nodes (10): checker(), gingham(), grain(), granite(), linear(), material(), noise(), normal_from() (+2 more)

### Community 67 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.32
Nodes (3): freshness_routing.json (7 routed classes), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "security.py"
Cohesion: 0.29
Nodes (6): create_access_token(), hash_password(), read_access_token(), main(), report(), seed()

### Community 70 - "AGENTS"
Cohesion: 0.20
Nodes (3): 6. Rendering Performance (MEDIUM), next/script, SVGO

### Community 71 - "AGENTS"
Cohesion: 0.25
Nodes (3): better-all library, 1. Eliminating Waterfalls (CRITICAL), React Suspense

### Community 73 - "bake_lightmap"
Cohesion: 0.20
Nodes (5): bake_lightmap(), lightmap_uvs(), meshes(), srgb(), texture()

### Community 74 - "notifications.py"
Cohesion: 0.53
Nodes (4): Due, due(), test_notifications_are_hard_coded_by_state(), test_recheck_reminder_replaces_use_soon_when_stale()

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 76 - "cabinets"
Cohesion: 0.14
Nodes (11): bottle(), broccoli(), cabinets(), can(), carton(), fridge(), glass_jar(), handle() (+3 more)

### Community 77 - "application/assistant.py"
Cohesion: 0.08
Nodes (18): _chain(), is_overloaded(), is_rate_limited(), answer(), AssistantModel, ChatStore, Done, history_of() (+10 more)

### Community 79 - "README"
Cohesion: 0.15
Nodes (12): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, backend/Dockerfile (API image, no .env baked in), pnpm gen:api (OpenAPI -> TypeScript client), scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY) (+4 more)

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 82 - "CLAUDE"
Cohesion: 0.29
Nodes (5): Identity bounded context (OAuth2/JWT, Google login, Household, consent), Inventory bounded context (zones, urgency sort, outcome logging), Notification bounded context (Web Push VAPID, Email reminders), Backend Tech Standards (Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 async), Alembic migration workflow

### Community 83 - "meals.py"
Cohesion: 0.21
Nodes (6): portion(), same_food(), total(), _words(), test_a_match_must_name_the_same_food(), test_portion_and_total_come_from_usda_per_100g()

### Community 85 - "open_shelves"
Cohesion: 0.29
Nodes (4): herb(), open_shelves(), plant(), pot()

### Community 87 - "queryKeySerializer.gen"
Cohesion: 0.48
Nodes (6): isPlainObject(), JsonValue, queryKeyJsonReplacer(), serializeQueryKeyValue(), serializeSearchParams(), stringifyToJsonValue()

### Community 90 - "meals_router.py"
Cohesion: 0.15
Nodes (12): DishDraftRead, DraftIngredientRead, FoodRead, MealCreate, MealDayRead, MealIngredientIn, MealIngredientRead, MealRead (+4 more)

### Community 91 - "KitchenAssistant.tsx"
Cohesion: 0.13
Nodes (28): Action(), run(), KitchenAssistant(), select(), send(), Pending, readActive(), Reply() (+20 more)

### Community 93 - "pnpm-workspace"
Cohesion: 0.33
Nodes (5): allowBuilds, @parcel/watcher, sharp, @swc/core, unrs-resolver

### Community 94 - "env.py"
Cohesion: 0.22
Nodes (4): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online()

### Community 97 - "scan-sample"
Cohesion: 0.67
Nodes (4): Demo Scan Sample Image (3D kitchen scene), Fruit Bowl (orange, lemon, red tomato/apple), Stylized Green Kitchen Scene, Pastry / Cake with Strawberry

### Community 101 - "inventory/infrastructure/repository.py"
Cohesion: 0.04
Nodes (17): Section, _entries(), _entry(), _shopping(), SqlRecordRepository, SqlShoppingRepository, SqlStorageRepository, add_item() (+9 more)

### Community 102 - "scripts"
Cohesion: 0.29
Nodes (7): scripts, build, dev, gen:api, lint, openapi:export, start

### Community 103 - "badge-96"
Cohesion: 0.67
Nodes (3): Notification Badge Icon (96px white leaf), Leaf Motif (fresh food symbol), PWA Push Notification Badge

### Community 104 - "icon-512"
Cohesion: 0.67
Nodes (3): SFG PWA App Icon 512px (lime leaf on dark rounded square), Leaf Motif (freshness symbol), Lime-on-Dark Brand Palette

### Community 105 - "kitchen_lightmap"
Cohesion: 0.67
Nodes (3): Kitchen Baked Lightmap Texture Atlas, Baked Window Light Shadows, Packed UV Islands (Kitchen Meshes)

### Community 154 - "assistant_ai.py"
Cohesion: 0.14
Nodes (3): State, system_prompt(), _text()

### Community 159 - "MealLog.tsx"
Cohesion: 0.13
Nodes (34): Count(), amount(), DayTarget(), isoDay(), MACROS, MealLog(), pick(), MealRow() (+26 more)

### Community 172 - "PushToggle.tsx"
Cohesion: 0.29
Nodes (12): bodyOf(), isIos(), keyBytes(), pushSubscribe(), PushToggle(), sameKey(), standalone(), supported() (+4 more)

### Community 173 - "Part"
Cohesion: 0.14
Nodes (4): b3(), floor(), Part, table()

### Community 177 - "bodySerializer.gen.ts"
Cohesion: 0.13
Nodes (17): Auth, AuthToken, BodySerializer, formDataBodySerializer, jsonBodySerializer, QuerySerializer, QuerySerializerOptions, QuerySerializerOptionsObject (+9 more)

### Community 178 - "fridge"
Cohesion: 0.15
Nodes (8): bottle(), broccoli(), can(), carton(), fridge(), glass_jar(), handle(), pantry_cabinet()

### Community 179 - "analyze_meal"
Cohesion: 0.12
Nodes (7): confirm_scan(), create_scan(), get_scan(), list_scans(), _read(), _run(), ConfirmResponse

### Community 180 - "package.json"
Cohesion: 0.18
Nodes (10): @gsap/react@^2.1.2, postprocessing@^6.39.6, @react-three/postprocessing@^3.2.2, name, packageManager, private, version, @gsap/react (+2 more)

### Community 185 - "create_meal"
Cohesion: 0.22
Nodes (3): SqlMealRepository, create_meal(), delete_meal()

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 188 - "test_households.py"
Cohesion: 0.33
Nodes (7): GoogleIdentity, _account(), _add(), _names(), test_google_sign_in(), test_join_share_and_remove(), test_register_is_limited_per_client_ip()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "rag.py"
Cohesion: 0.10
Nodes (7): find_record(), Embedder, kitchen_line(), Source, test_kitchen_lines(), test_semantic_fallback_needs_a_close_foodkeeper_chunk(), search()

### Community 193 - "DishGuess"
Cohesion: 0.40
Nodes (3): DishGuess, DishIngredient, FakeReader

### Community 196 - "storage.py"
Cohesion: 0.11
Nodes (7): CloudinaryImageStorage, get_storage(), LocalImageStorage, _keep_crops(), main(), test_a_kitchen_hears_only_its_own_changes(), test_double_use_all_logs_once_and_quantity_guards()

### Community 199 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9, eslint-config-next@16.4.5, eslint, eslint-config-next

### Community 214 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

### Community 217 - "cabinets"
Cohesion: 0.33
Nodes (5): cabinets(), front_x(), front_z(), knob(), range_()

### Community 218 - "fooddata.py"
Cohesion: 0.39
Nodes (4): nutrients_of(), parse(), read(), test_fooddata_parser_keeps_known_nutrients_per_100_g()

### Community 222 - "toolbox"
Cohesion: 0.25
Nodes (6): NoStock, test_kitchen_and_summary_reach_the_prompt_before_the_question(), go(), test_the_stream_never_sends_an_unchecked_figure(), go(), toolbox()

### Community 224 - "._graph"
Cohesion: 0.21
Nodes (3): _messages(), _tool(), run()

### Community 225 - "LangChainAssistant"
Cohesion: 0.33
Nodes (5): get_assistant(), LangChainAssistant, test_agent_runs_tools_and_answers_after_the_last_round(), call(), go()

### Community 246 - "publish"
Cohesion: 0.18
Nodes (3): publish(), stream(), household_events()

### Community 251 - "next.config.ts"
Cohesion: 0.50
Nodes (3): CSP, nextConfig, SECURITY_HEADERS

## Knowledge Gaps
- **56 isolated node(s):** `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge`, `Leaf Motif (freshness symbol)`, `Lime-on-Dark Brand Palette` (+51 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1042 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **133 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `CLAUDE` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.348) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SqlAdvisoryRepository` (e.g. with `Source` and `Prediction`) actually correct?**
  _`SqlAdvisoryRepository` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _56 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.020287958115183247 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `CLAUDE` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.348) - this node is a cross-community bridge._
- **Should `Generated SDK Calls A` be split into smaller, more focused modules?**
  _Cohesion score 0.01493942627581445 - nodes in this community are weakly interconnected._
- **Why does `SFG-Bento-3D-Studio-Mesh design system (v4.3)` connect `CLAUDE` to `Food Safety Guardrail (Rule 4.1)`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._