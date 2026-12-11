# Graph Report - apps  (2026-12-11)

## Corpus Check
- 394 files · ~370,014 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 30 file(s) not represented in the graph (top: (none) 10, .glb 9, .blend 4)

## Summary
- 4153 nodes · 11351 edges · 191 communities (125 shown, 66 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 742 edges (avg confidence: 0.9)
- Token cost: 1,137,909 input · 0 output

## Graph Freshness
- Built from commit: `deab6639`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generated/index.ts
- Generated SDK Calls A
- assistant_router.py
- build_kitchen_scene.py
- send_message
- InventoryList.tsx
- Box
- main.py
- Identity Use Cases
- advisory/interfaces/router.py
- TieredVisionInference
- application/shopping_ideas.py
- Food Safety Guardrail (Rule 4.1)
- advisory/application/use_cases.py
- make_icons.py
- React Best Practices Skill
- 2-Tier AI Architecture for Fresh Food
- core/models.py
- sqlalchemy
- ideas_router.py
- datetime
- CookIdeas.tsx
- AdvisoryRepository
- publish
- test_agent_runs_tools_and_answers_after_the_last_round
- UUID
- MealLog.tsx
- KitchenSheet.tsx
- application/shopping.py
- API Body Serializers
- build_kitchen_scene_v2.py
- Box
- API Client Types
- i18n.tsx
- SqlMealRepository
- environment
- SettingsSheet.tsx
- Stock
- test_assistant_agent.py
- UUID
- test_vision.py
- Toolbox
- Assistant Guardrail (cited figures only, proposals not writes)
- API Client Runtime
- SignIn.tsx
- test_vision.py
- AIScanner.tsx
- screens.test.tsx
- UUID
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
- deps.py
- linear
- theme.ts
- params.gen
- SqlCookRepository
- AGENTS
- AGENTS
- rerender-functional-setstate
- bake_lightmap
- Recognition bounded context (inference jobs, HITL correction)
- AGENTS
- analyze_meal
- seed_demo.py
- AppShell.tsx
- core/__init__.py
- AGENTS
- server-cache-lru
- test_cook.py
- SqlAdvisoryRepository
- SFG Setup & Run Guide
- with
- utils.gen
- queryKeySerializer.gen
- AGENTS
- js-cache-function-results
- Backend DDD Structure (app/modules/<context>/domain|application|infrastructure|interfaces)
- notifications.py
- analyze_meal
- pnpm-workspace
- eslint.config.mjs
- rendering-resource-hints
- scan-sample
- rendering-hoist-jsx
- rendering-svg-precision
- send
- cook_router.py
- badge-96
- icon-512
- kitchen_lightmap
- CLAUDE
- household_events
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
- assistant_ai.py
- application/assistant.py
- meal_summary
- merged
- stock_key
- @hey-api/openapi-ts
- cook_ai.py
- core/gemini.py
- d24a95d8b665_backfill_shopping_aisles.py
- get_session
- SqlCatalogRepository
- Part
- bodySerializer.gen.ts
- fridge
- confirm_scan
- json
- foodkeeper_retriever.py
- bake_lightmap
- build_kitchen_scene_v3.py
- rate_limit.py
- meals_router.py
- cabinets
- fridge
- inventory/infrastructure/repository.py
- linear
- cabinets
- rag.py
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
1. `SqlEntryRepository` - 51 edges
2. `useSceneStore` - 51 edges
3. `SqlAdvisoryRepository` - 50 edges
4. `react` - 47 edges
5. `motionDuration()` - 42 edges
6. `Box` - 39 edges
7. `Base` - 38 edges
8. `createQueryKey()` - 38 edges
9. `EntryRepository` - 37 edges
10. `next-intl` - 37 edges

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

## Communities (191 total, 66 thin omitted)

### Community 0 - "generated/index.ts"
Cohesion: 0.01
Nodes (367): advisoryGetCalendar(), assistantCreateConversation(), authGoogleLogin(), authLogin(), authRegister(), catalogListItems(), catalogLookupBarcode(), cookListCookIdeas() (+359 more)

### Community 1 - "Generated SDK Calls A"
Cohesion: 0.01
Nodes (209): client, advisoryCalculatePredictions(), advisoryListNotifications(), advisoryMarkAllNotificationsRead(), advisoryMarkNotificationRead(), advisoryStorageAdvice(), assistantDeleteConversation(), assistantListConversations() (+201 more)

### Community 2 - "assistant_router.py"
Cohesion: 0.16
Nodes (13): title_of(), system_prompt(), _message(), send_message(), ActionRead, ChatEvent, ConversationDetail, ConversationRead (+5 more)

### Community 3 - "build_kitchen_scene.py"
Cohesion: 0.06
Nodes (29): b3(), bake_lightmap(), bin_(), board(), build(), cabinets(), corner_plant(), floor() (+21 more)

### Community 4 - "send_message"
Cohesion: 0.09
Nodes (7): SqlAssistantRepository, create_conversation(), delete_conversation(), get_conversation(), list_conversations(), _owned(), _quota()

### Community 5 - "InventoryList.tsx"
Cohesion: 0.06
Nodes (82): CompartmentBar(), ICON, MixBar(), STATES, compartmentOf(), itemsIn(), sectionForZone(), sectionOf() (+74 more)

### Community 6 - "Box"
Cohesion: 0.14
Nodes (9): Box, DetectedFood, VisionInference, is_correction(), needs_confirmation(), get_inference(), MockVisionInference, InstantMock (+1 more)

### Community 7 - "main.py"
Cohesion: 0.04
Nodes (18): BodyLimitMiddleware, Settings, health(), lifespan(), operation_id(), raise_reminders(), start(), PushSubscription (+10 more)

### Community 8 - "Identity Use Cases"
Cohesion: 0.12
Nodes (22): Conflict, NotFound, hash_password(), _detach(), get_household(), get_me(), google_login(), join_household() (+14 more)

### Community 9 - "advisory/interfaces/router.py"
Cohesion: 0.09
Nodes (28): scale(), get_embedder(), _words(), calculate_predictions(), get_calendar(), list_notifications(), mark_all_notifications_read(), mark_notification_read() (+20 more)

### Community 10 - "TieredVisionInference"
Cohesion: 0.11
Nodes (7): FreshnessClassifier, ObjectDetector, TieredVisionInference, test_a_failed_cross_check_keeps_only_the_surer_boxes(), test_a_hanging_cross_check_is_asked_again(), detect(), test_only_the_fruit_classifier_runs()

### Community 11 - "application/shopping_ideas.py"
Cohesion: 0.10
Nodes (14): add_idea(), ask_ideas(), dismiss_idea(), IdeaWriter, list_ideas(), _allergic(), clean(), context_text() (+6 more)

### Community 12 - "Food Safety Guardrail (Rule 4.1)"
Cohesion: 0.18
Nodes (6): freshness_routing.json (7 routed classes), Color tokens (canvas #F3F3F1, glass cards, ink, lime, status colours), Design components (pill-nav, left-rail, studio-card, pin-badge, segmented-bar, score-card, buttons), Fridge Preservation Studio (HealthCard, ExpiringPriority, InventoryList, FridgeMap, PreservationInspector), Mesh cards (mesh-fresh / mesh-ripe / mesh-spoil / mesh-scan), Tabs (Overview, Inventory, Calendar, Scanner, Recipes)

### Community 13 - "advisory/application/use_cases.py"
Cohesion: 0.12
Nodes (20): FoodKeeperRecord, match_record(), _plain(), predict(), StorageWindow, suggest_zone(), to_days(), _vi_target() (+12 more)

### Community 14 - "make_icons.py"
Cohesion: 0.31
Nodes (3): leaf(), main(), tile()

### Community 15 - "React Best Practices Skill"
Cohesion: 0.12
Nodes (19): AGENTS.md (compiled rules output), Rule Impact Levels (CRITICAL..LOW), React Best Practices Repository, test-cases.json (LLM evaluation cases), Advanced Patterns (advanced) [LOW], Eliminating Waterfalls (async) [CRITICAL], Bundle Size Optimization (bundle) [CRITICAL], Client-Side Data Fetching (client) [MEDIUM-HIGH] (+11 more)

### Community 16 - "2-Tier AI Architecture for Fresh Food"
Cohesion: 0.24
Nodes (6): AgriFreshNET (vegetable / fruit branch), ai_detections table, freshness_assessments table, Monorepo Structure (ml / backend / frontend), Smart Food Guardian (SFG), /vision/scans API

### Community 17 - "core/models.py"
Cohesion: 0.09
Nodes (7): do_run_migrations(), run_async_migrations(), run_migrations_offline(), run_migrations_online(), main(), report(), seed()

### Community 18 - "sqlalchemy"
Cohesion: 0.06
Nodes (17): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade() (+9 more)

### Community 19 - "ideas_router.py"
Cohesion: 0.08
Nodes (14): stream(), get_idea_writer(), IdeaGuess, IdeaList, add_idea(), ask_ideas(), dismiss_idea(), IdeaAdd (+6 more)

### Community 20 - "datetime"
Cohesion: 0.06
Nodes (33): InvalidInput, _check_section(), create_entry(), delete_entry(), history(), list_entries(), list_storage(), NewEntry (+25 more)

### Community 21 - "CookIdeas.tsx"
Cohesion: 0.12
Nodes (27): CookDone(), CookIdeas(), DishArt(), DishCard(), DishDetail(), PEOPLE, round2(), SaveButton() (+19 more)

### Community 22 - "AdvisoryRepository"
Cohesion: 0.15
Nodes (14): AdvisoryRepository, calculate_predictions(), calendar(), generate_notifications(), list_notifications(), mark_all_read(), mark_read(), plan_meals() (+6 more)

### Community 23 - "publish"
Cohesion: 0.10
Nodes (18): publish(), SqlEntryRepository, SqlStorageRepository, consume_entry(), create_entry(), delete_entry(), discard_entry(), entry_history() (+10 more)

### Community 24 - "test_agent_runs_tools_and_answers_after_the_last_round"
Cohesion: 0.25
Nodes (4): test_agent_runs_tools_and_answers_after_the_last_round(), call(), go(), ToolHappyLLM

### Community 25 - "UUID"
Cohesion: 0.14
Nodes (10): confirm_scan(), get_scan(), list_scans(), run_scan(), start_scan(), store_crops(), Scan, ScanSummary (+2 more)

### Community 26 - "MealLog.tsx"
Cohesion: 0.06
Nodes (73): metadata, NotFoundPage(), Count(), Action(), run(), KitchenAssistant(), select(), Pending (+65 more)

### Community 27 - "KitchenSheet.tsx"
Cohesion: 0.08
Nodes (44): Providers(), registered, requestId, responseId, Feed(), KIND, Kitchen(), KitchenSheet() (+36 more)

### Community 28 - "application/shopping.py"
Cohesion: 0.11
Nodes (8): add_item(), clear_bought(), delete_item(), _item(), list_items(), suggestions(), update_item(), ShoppingRepository

### Community 29 - "API Body Serializers"
Cohesion: 0.18
Nodes (20): buildUrl(), createQuerySerializer(), QuerySerializer, ArraySeparatorStyle, MatrixStyle, ObjectSeparatorStyle, separatorArrayExplode(), separatorArrayNoExplode() (+12 more)

### Community 30 - "build_kitchen_scene_v2.py"
Cohesion: 0.15
Nodes (11): bin_(), board(), build(), corner_plant(), herb(), island(), normal_from(), pot() (+3 more)

### Community 31 - "Box"
Cohesion: 0.11
Nodes (18): Opinion, _box(), GeminiVisionInference, _probability(), to_detections(), CheckedItem, CrossCheck, GeminiItem (+10 more)

### Community 32 - "API Client Types"
Cohesion: 0.13
Nodes (27): BuildUrlFn, ClientOptions, Config, CreateClientConfig, MethodFn, OmitKeys, Options, RequestFn (+19 more)

### Community 33 - "i18n.tsx"
Cohesion: 0.08
Nodes (29): zustand@^5.1.0, metadata, PrivacyPage(), LanguageSwitch(), Privacy(), Labels, listeners, Locale (+21 more)

### Community 34 - "SqlMealRepository"
Cohesion: 0.25
Nodes (3): SqlMealRepository, MealLog, meal_summary()

### Community 35 - "environment"
Cohesion: 0.04
Nodes (45): depends_on, env_file, environment, image, restart, volumes, depends_on, environment (+37 more)

### Community 36 - "SettingsSheet.tsx"
Cohesion: 0.10
Nodes (41): InstallApp(), InstallCard(), wasHidden(), bodyOf(), keyBytes(), pushSubscribe(), PushToggle(), sameKey() (+33 more)

### Community 37 - "Stock"
Cohesion: 0.14
Nodes (21): check(), Checked, Kitchen, usable(), week(), _best_first(), _fits(), Ingredient (+13 more)

### Community 38 - "test_assistant_agent.py"
Cohesion: 0.10
Nodes (10): Chats, NoStock, Recorder, Talker, test_kitchen_and_summary_reach_the_prompt_before_the_question(), go(), test_summary_folds_only_what_left_the_recent_window(), test_the_stream_never_sends_an_unchecked_figure() (+2 more)

### Community 39 - "UUID"
Cohesion: 0.15
Nodes (8): ScanItem, AIDetection, AIModelVersion, AIScan, AssessmentCorrection, FreshnessAssessment, _opinion(), SqlScanRepository

### Community 40 - "test_vision.py"
Cohesion: 0.10
Nodes (14): clean_image(), crop(), LocalImageStorage, test_crop_is_the_padded_box(), test_photos_are_resized_to_1920(), client(), _gemini_with(), _Overloaded (+6 more)

### Community 41 - "Toolbox"
Cohesion: 0.23
Nodes (4): _clean(), Toolbox, Cited, describe()

### Community 42 - "Assistant Guardrail (cited figures only, proposals not writes)"
Cohesion: 0.31
Nodes (6): Advisory bounded context (FoodKeeper shelf-life, pgvector RAG, recipes), nutrition_foods table, USDA FoodData Central, USDA FoodKeeper, scripts.ingest_fooddata (USDA FoodData Central), scripts.ingest_foodkeeper (needs GEMINI_API_KEY)

### Community 43 - "API Client Runtime"
Cohesion: 0.14
Nodes (22): createClientConfig(), createClient(), ReqInit, CreateClientConfig, Client, checkForExistence(), createConfig(), createInterceptors() (+14 more)

### Community 44 - "SignIn.tsx"
Cohesion: 0.16
Nodes (20): HomePage(), KitchenCanvas, AuthGate(), Field(), GoogleButton(), Gsi, SignInScreen(), CardSkeleton() (+12 more)

### Community 45 - "test_vision.py"
Cohesion: 0.09
Nodes (14): candidates(), choose(), decode(), letterbox(), merge_views(), nms(), OnnxClassifier, probabilities() (+6 more)

### Community 46 - "AIScanner.tsx"
Cohesion: 0.07
Nodes (55): AIScanner(), reset(), start(), startSample(), fromItem(), groupItems(), NO_BOXES, Row (+47 more)

### Community 47 - "screens.test.tsx"
Cohesion: 0.03
Nodes (38): CSP, nextConfig, SECURITY_HEADERS, icons, manifest(), GET(), LiquidBackdrop(), paletteAt() (+30 more)

### Community 48 - "UUID"
Cohesion: 0.10
Nodes (7): shopping_names(), Section, ShoppingItem, _shopping(), SqlShoppingRepository, item_read(), _read_all()

### Community 50 - "shopping_router.py"
Cohesion: 0.07
Nodes (34): ActivityRead, BarcodeRead, CatalogItemRead, CategoryOutcomeRead, CategoryRead, DayOutcomeRead, EntryCreate, EntryUpdate (+26 more)

### Community 51 - "inventory/domain/entities.py"
Cohesion: 0.07
Nodes (25): Unavailable, activity(), barcode(), waste_report(), Activity, BarcodeLookup, CategoryOutcome, Finished (+17 more)

### Community 52 - "tsconfig"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 53 - "domain/assistant.py"
Cohesion: 0.11
Nodes (16): check_reply(), _keeps(), _kinds(), plain_history(), Reply, visible_so_far(), nutrients_of(), parse() (+8 more)

### Community 54 - "delete_accounts"
Cohesion: 0.05
Nodes (34): valid_gtin(), delete_accounts(), client(), _db_up(), test_health(), test_register_stock_consume_discard_summary(), test_history_recheck_and_category(), test_store_crops_saves_each_corrected_item() (+26 more)

### Community 55 - "docker-compose"
Cohesion: 0.11
Nodes (17): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, interval, retries, test, timeout, environment (+9 more)

### Community 56 - "AGENTS"
Cohesion: 0.15
Nodes (6): 3. Server-Side Performance (HIGH), Vercel Fluid Compute, lru-cache (node-lru-cache), React.cache(), React Server Components (RSC), Next.js Server Actions

### Community 57 - "devDependencies"
Cohesion: 0.09
Nodes (28): devDependencies, jsdom@^26.1.0, tailwindcss@^4, @tailwindcss/turbopack@^4, @testing-library/react@^16.3.3, @testing-library/user-event@^14.6.14, @types/node@^22.20.7, @types/react@^19 (+20 more)

### Community 58 - "Part"
Cohesion: 0.16
Nodes (3): b3(), floor(), Part

### Community 59 - "UserAccount"
Cohesion: 0.14
Nodes (6): Member, new_invite_code(), UserAccount, SqlHouseholdRepository, SqlUserRepository, _to_entity()

### Community 60 - "KitchenScene.tsx"
Cohesion: 0.05
Nodes (63): Action, actionOf(), aim, BURNER, CameraRig(), enamelSheen(), ExploreControls(), FLAME (+55 more)

### Community 61 - "dependencies"
Cohesion: 0.10
Nodes (20): dependencies, gsap@^3.15.1, @gsap/react@^2.1.2, lucide-react@^1.72.0, next@16.4.5, next-intl@^4.15.1, postprocessing@^6.39.6, react@19.3.0 (+12 more)

### Community 62 - "identity/interfaces/router.py"
Cohesion: 0.09
Nodes (30): google_login(), _household(), join_household(), leave_household(), login(), logout(), read_household(), read_kitchen_profile() (+22 more)

### Community 64 - "CLAUDE"
Cohesion: 0.16
Nodes (6): Context & Memory Routing (PLAN.md, MEMORY.md, sub-CLAUDE.md), Frontend Tech Stack (Next.js App Router, Tailwind + shadcn/ui, TanStack Query, Zustand, Recharts, next-intl, PWA), Desktop layout (rail, top pill nav, 3D studio split), SFG-Bento-3D-Studio-Mesh design system (v4.3), Typography (Plus Jakarta Sans, Doto hero figure, tabular-nums), create-next-app boilerplate README

### Community 65 - "deps.py"
Cohesion: 0.09
Nodes (9): get_current_household_id(), get_current_user_id(), Unauthorized, create_access_token(), read_access_token(), verify_password(), login(), GoogleIdentity (+1 more)

### Community 66 - "linear"
Cohesion: 0.15
Nodes (8): checker(), gingham(), grain(), granite(), linear(), noise(), stripes(), wood()

### Community 67 - "theme.ts"
Cohesion: 0.14
Nodes (20): doto, metadata, RootLayout(), sans, viewport, ThemeButton(), applyTheme(), BAR (+12 more)

### Community 68 - "params.gen"
Cohesion: 0.18
Nodes (11): buildClientParams(), buildKeyMap(), extraPrefixes, extraPrefixesMap, Field, Fields, FieldsConfig, KeyMap (+3 more)

### Community 69 - "SqlCookRepository"
Cohesion: 0.21
Nodes (4): _dish(), _json(), SqlCookRepository, CookIdea

### Community 70 - "AGENTS"
Cohesion: 0.20
Nodes (3): 6. Rendering Performance (MEDIUM), next/script, SVGO

### Community 71 - "AGENTS"
Cohesion: 0.25
Nodes (3): better-all library, 1. Eliminating Waterfalls (CRITICAL), React Suspense

### Community 73 - "bake_lightmap"
Cohesion: 0.17
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 74 - "Recognition bounded context (inference jobs, HITL correction)"
Cohesion: 0.22
Nodes (4): Gemini-backed ObjectDetector / FreshnessClassifier (current), Recognition bounded context (inference jobs, HITL correction), backend/.env configuration (DATABASE_URL, JWT_SECRET, CORS_ORIGINS, optional keys), Anti-overload limits (daily scan/chat quotas, per-IP rate limits, inference concurrency)

### Community 75 - "AGENTS"
Cohesion: 0.24
Nodes (3): 2. Bundle Size Optimization (CRITICAL), next/dynamic, Next.js optimizePackageImports

### Community 76 - "analyze_meal"
Cohesion: 0.16
Nodes (6): create_meal(), delete_meal(), _drop_photo(), upload_meal_photo(), CloudinaryImageStorage, get_storage()

### Community 77 - "seed_demo.py"
Cohesion: 0.18
Nodes (6): accounts(), at(), main(), stock(), through_api(), wipe()

### Community 78 - "AppShell.tsx"
Cohesion: 0.09
Nodes (43): ApiStatus(), AppShell(), BottomBar(), BottomSheet(), CartButton(), ExploreBar(), ExploreButton(), MealsPanel() (+35 more)

### Community 79 - "core/__init__.py"
Cohesion: 0.19
Nodes (5): DishGuess, DishIngredient, GeminiDishReader, get_dish_reader(), FakeReader

### Community 80 - "AGENTS"
Cohesion: 0.38
Nodes (4): React Best Practices (Vercel Engineering AGENTS.md), 4. Client-Side Data Fetching (MEDIUM-HIGH), SWR, Vercel Engineering

### Community 82 - "test_cook.py"
Cohesion: 0.20
Nodes (9): clean(), CookIngredient, Dish, GeminiCookWriter, dish(), test_ideas_saved_and_week(), dishes(), test_spoiled_food_is_never_an_ingredient() (+1 more)

### Community 83 - "SqlAdvisoryRepository"
Cohesion: 0.06
Nodes (13): FoodKnowledgeChunk, Recipe, RecipeIngredient, ShelfLifePrediction, SqlAdvisoryRepository, download(), main(), embed_with_retry() (+5 more)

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

### Community 91 - "notifications.py"
Cohesion: 0.53
Nodes (4): Due, due(), test_notifications_are_hard_coded_by_state(), test_recheck_reminder_replaces_use_soon_when_stale()

### Community 93 - "pnpm-workspace"
Cohesion: 0.33
Nodes (5): allowBuilds, @parcel/watcher, sharp, @swc/core, unrs-resolver

### Community 94 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9, eslint-config-next@16.4.5, eslint, eslint-config-next

### Community 97 - "scan-sample"
Cohesion: 0.67
Nodes (4): Demo Scan Sample Image (3D kitchen scene), Fruit Bowl (orange, lemon, red tomato/apple), Stylized Green Kitchen Scene, Pastry / Cake with Strawberry

### Community 101 - "send"
Cohesion: 0.40
Nodes (5): send(), assistantGetConversation(), assistantSendMessage(), assistantGetConversationOptions(), assistantGetConversationQueryKey()

### Community 102 - "cook_router.py"
Cohesion: 0.13
Nodes (19): get_cook_writer(), ask_cook_ideas(), cook_meal_draft(), cook_week(), CookAsk, CookDishRead, CookIdeasRead, CookIngredientRead (+11 more)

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
Cohesion: 0.22
Nodes (4): counted(), max_body(), _refuse(), PayloadTooLarge

### Community 148 - "assistant_ai.py"
Cohesion: 0.10
Nodes (7): get_assistant(), LangChainAssistant, _messages(), State, _text(), _tool(), run()

### Community 149 - "application/assistant.py"
Cohesion: 0.10
Nodes (11): answer(), AssistantModel, ChatStore, Done, history_of(), NutritionSearch, profile_text(), refresh_summary() (+3 more)

### Community 151 - "merged"
Cohesion: 0.43
Nodes (3): _base(), merged(), test_merged_sums_units_that_convert()

### Community 154 - "cook_ai.py"
Cohesion: 0.33
Nodes (4): DishGuess, DishList, IngredientGuess, kitchen_text()

### Community 163 - "core/gemini.py"
Cohesion: 0.08
Nodes (10): ask_json(), _chain(), client(), is_overloaded(), is_rate_limited(), GeminiEmbedder, b64(), main() (+2 more)

### Community 172 - "SqlCatalogRepository"
Cohesion: 0.15
Nodes (5): list_catalog_items(), list_categories(), CatalogItem, Category, SqlCatalogRepository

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
Nodes (17): ReviewedItem, confirm_scan(), create_scan(), get_scan(), _keep_crops(), list_scans(), _match(), _read() (+9 more)

### Community 187 - "bake_lightmap"
Cohesion: 0.18
Nodes (6): bake_lightmap(), lightmap_uvs(), material(), meshes(), srgb(), texture()

### Community 189 - "build_kitchen_scene_v3.py"
Cohesion: 0.15
Nodes (11): board(), build(), corner_plant(), fridge_tower(), herb(), hood(), normal_from(), pot() (+3 more)

### Community 190 - "rate_limit.py"
Cohesion: 0.09
Nodes (11): domain_error_handler(), DomainError, Forbidden, _message(), payload_too_large_handler(), TooManyRequests, validation_error_handler(), bucket() (+3 more)

### Community 193 - "meals_router.py"
Cohesion: 0.25
Nodes (12): DishDraftRead, DraftIngredientRead, FoodRead, MealCreate, MealDayRead, MealIngredientIn, MealIngredientRead, MealRead (+4 more)

### Community 194 - "cabinets"
Cohesion: 0.22
Nodes (6): bottle(), cabinets(), can(), handle(), oven(), pantry_cabinet()

### Community 195 - "fridge"
Cohesion: 0.20
Nodes (7): broccoli(), carton(), fridge(), glass_jar(), open_shelves(), jar(), plant()

### Community 206 - "inventory/infrastructure/repository.py"
Cohesion: 0.08
Nodes (25): Base, created_at(), one_of(), UUIDPk, ChatConversation, ChatMessage, ChatSummary, NutritionFood (+17 more)

### Community 214 - "linear"
Cohesion: 0.20
Nodes (5): checker(), gingham(), linear(), noise(), stripes()

### Community 217 - "cabinets"
Cohesion: 0.33
Nodes (5): cabinets(), front_x(), front_z(), knob(), range_()

### Community 225 - "rag.py"
Cohesion: 0.14
Nodes (7): find_record(), Embedder, kitchen_line(), Source, test_kitchen_lines(), test_semantic_fallback_needs_a_close_foodkeeper_chunk(), search()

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1215 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **66 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Bento + 3D Studio (v4) layout rules` connect `CLAUDE` to `KitchenScene.tsx`?**
  _High betweenness centrality (0.379) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `SqlEntryRepository` (e.g. with `User` and `Entry`) actually correct?**
  _`SqlEntryRepository` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `backend`, `Leaf Motif (fresh food symbol)`, `PWA Push Notification Badge` to the rest of the system?**
  _56 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `generated/index.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.013608730681901413 - nodes in this community are weakly interconnected._
- **Why does `build_kitchen_scene.py (Blender-generated 3D kitchen GLB)` connect `CLAUDE` to `build_kitchen_scene.py`?**
  _High betweenness centrality (0.379) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `SqlAdvisoryRepository` (e.g. with `Source` and `Ingredient`) actually correct?**
  _`SqlAdvisoryRepository` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `Generated SDK Calls A` be split into smaller, more focused modules?**
  _Cohesion score 0.012804739120528595 - nodes in this community are weakly interconnected._