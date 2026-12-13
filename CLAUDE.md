# SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router

## 1. Project Overview
AI-powered household fridge & food management web application:
- **AI Pipeline**: Input Image -> YOLO11 (detect bbox + food type) -> Crop ROI -> Freshness Classifier (`Fresh`, `Semi-Fresh`, `Rotten`) -> Rule-based Remaining Shelf-Life (USDA FoodKeeper) & RAG Advisory.
- **Monorepo Structure**: `/ml` (CV training & ONNX export; local only, git-ignored since 2026-11-22), `/backend` (FastAPI DDD), `/frontend` (Next.js App Router, Three.js, GSAP, PWA). The git repository holds backend, frontend and the root docs.

## 1b. Current Focus: Fresh Food Vision First (user decision 2026-11-23)
- **Phase 1 (absolute priority)**: fresh food only: vegetables, fruit, meat, fish / seafood (`freshness_supported = true`).
- **Meal log (user decision 2026-11-26, added to Phase 1)**: a "Meals" tab where the user photographs a cooked dish; Gemini names the dish, its ingredients and estimated grams, and every calorie / nutrient figure is computed from USDA FoodData Central (`nutrition_foods`), never written by the LLM. The user edits the dish, ingredients and grams before saving to a per-user daily log, compared with an optional kcal/day target the user types in or takes over from the suggestion made of their body data (user decision 2026-12-13, replaces "no body or health data": height, weight, birth year, sex and activity are optional, seen by their owner alone, never sent to Gemini; Mifflin-St Jeor in `identity/domain/body.py`, nothing for anyone under 18).
- **Phase 2 (out of scope for now)**: dry goods, spices, packaged supermarket goods (`Pantry`, `freshness_supported = false`) and receipt OCR. Write no new code and download no dataset for this group until the fresh-food pipeline is done. Existing features (barcode via Open Food Facts, manual pantry entries) stay as they are.
- **2-Tier AI architecture for fresh food** (module `backend/app/modules/recognition/`, API `/vision/scans`; tables `ai_detections` and `freshness_assessments`):
  - **Tier 1 — Multi-class detection & tier routing (`YOLO11s`, imgsz 640)**: no single blind `food` class. YOLO11s detects the fresh food type / group directly, and its `detected_class` decides which Tier 2 branch the crop goes to. Model choice (user delegated, 2026-11-23): YOLO11s, not YOLO11n. The scan runs as a background job, so ~130 ms ONNX on CPU is fine, and 11s is clearly more accurate. Roboflow images are only 640×640, so imgsz 960 adds no detail. Classes: fresh-food types only (Phase 1); the final list comes from the merged datasets (`PLAN.md`, ML-2.1b).
  - **Tier 2 — Fruit freshness classifier only (round 2 since 2026-12-02: MobileNetV3-Large CE, Fresh only at p(Fresh) >= 0.5; round 1 EfficientNet-B0 CORAL in `ml/models_onnx/backup_r1/`)**: takes the crop of a box whose `detected_class` is one of the 7 classes it was trained on (banana, orange, papaya, tomato, cucumber, eggplant, bitter gourd; AgriFreshNET: wilting, bruise spots, skin colour). Every other food (other vegetables, meat, fish) gets no state: it is stored unchecked and the user may set one. It returns `predicted_food_name` + `food_confidence` and `freshness_label` (`Fresh` | `Semi-Fresh` | `Rotten`) + `freshness_confidence`, saved in `freshness_assessments`.
  - **Meat / fish branch: dropped** (2026-12-02; planned 2026-11-24 on FoodClass2, `Fresh` | `Rotten`): meat and fish are detected and named but not judged; list it under Limitations / future work. Every fruit classifier result is a suggestion the user confirms (since 2026-11-26: its external check on FoodClass2 was poor and its confidence is not trustworthy on real photos); the storage time comes from the purchase date + USDA FoodKeeper.
  - **Gemini cross-check** (user decision 2026-11-24): ONNX (Tier 1 + Tier 2) runs first; the photo plus the ONNX result then go to Gemini, which may confirm or correct the food name, give a second opinion on the classifier's state (fruit only; since 2026-12-02 Gemini's state for any other food is not used), and add boxes for foods ONNX missed (stored unchecked). Any disagreement between ONNX and Gemini (name or state) sets `needs_confirmation` and shows both opinions to the user.
  - Rule 4.1 still applies to every branch: the advice is hard-coded from the state, and low confidence goes to the user (HITL).
  - This supersedes the 2026-11-14 decision "the vision-LLM names the food first; YOLO class names are not used".

## 2. Context & Memory Routing (Read ONLY when relevant)
Do NOT load all files at once. Read only the files matching your current task:
- **Progress & Active Tasks** -> Read & update `@PLAN.md` at the start and end of every session.
- **Research Findings & Decisions** -> Read & update `@MEMORY.md` when resolving open technical questions.
- **ML / Dataset / Training (`/ml`)** -> Read `@ml/CLAUDE.md`.
- **Backend / API / RAG (`/backend`)** -> Read `@backend/CLAUDE.md`.
- **Frontend / 3D / PWA (`/frontend`)** -> Read `@frontend/CLAUDE.md` and UI tokens in `@frontend/DESIGN.md`.

## 3. Skills & Sub-Agents Mapping
- **Code Discipline (Global)**: Active via `ponytail` plugin — write minimal, surgical code; reuse existing utilities; zero speculative abstractions.
- **React & Next.js (`/frontend`)**: Use `.claude/skills/vercel-react-best-practices` (RSC by default, `"use client"` only for leaf interactive/3D/camera nodes).
- **Animations (`/frontend`)**: Use `.claude/skills/gsap-react` (always wrap in `useGSAP()` with `{ scope }` and `contextSafe()`).
- **CV Class Mapping (`/ml` & `/backend`)**: Use `.claude/skills/sfg-cv-mapping`.
- **Dataset Audit (`/ml`)**: Delegate dataset inspection and preprocessing scripts to sub-agent `data-auditor` (`.claude/agents/data-auditor.md`).
- **DDD & RAG Safety (`/backend`)**: Delegate architecture and food safety review to sub-agent `ddd-rag-reviewer` (`.claude/agents/ddd-rag-reviewer.md`).

## 4. Core Non-Negotiable Rules
1. **Food Safety Guardrail**: The freshness STATE comes only from the Tier 2 fruit classifier for the 7 classes it was trained on (see §1b); every other food stays unchecked unless the user sets a state (user decision 2026-12-02, replaces the 2026-11-24 rule that Gemini decides the state of the other classes), and every ONNX–Gemini disagreement goes to the user (list it under Limitations in the report). The ADVICE is always hard-coded from the state, never written by an LLM: `Rotten` -> advise discard; `Semi-Fresh` -> advise early use without promising fixed remaining days. Low classifier/YOLO confidence requires manual user confirmation (Human-in-the-loop). Kitchen assistant chat (user decision 2026-11-21, "two kinds"): general advice on storage, nutrition, cooking and the kitchen may come from the LLM, but every FIGURE must cite a tool source of the right kind — storage times -> USDA FoodKeeper or the user's kitchen, nutrient amounts -> USDA FoodData Central — and sentences with an uncited figure are removed by a deterministic check (`backend/app/modules/advisory/domain/assistant.py`). Use-soon / spoiled food never gets a storage time or day count; spoiled food also gets the app's fixed discard notice. The assistant only proposes writes (shopping list, nutrition profile); the user confirms each with a tap.
2. **API Contract Sync**: Never manually write TypeScript interfaces in `/frontend` for backend responses. Generate types from FastAPI's OpenAPI schema.
3. **Think & Verify**: State assumptions before coding. Run verification commands before finishing any task:
   - Backend: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
   - Frontend: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
4. **No Auto Commit** (user rule 2026-11-23): run `git commit` only when the user explicitly asks for it. Leave verified changes uncommitted and report them.
5. **Interview Until Understood** (user rule, strengthened 2026-11-27): before building any new feature, redesign or change of behaviour, interview the user with concrete questions (prefer `AskUserQuestion` with options + a recommended choice, previews for layouts) and keep asking, round after round, until the scope, data, design and priorities are clear. Do not start implementing while anything is still open; restate the agreed plan in a few lines first. Small fixes to a clearly reported bug may go ahead without an interview.
6. **Tests Before Commit** (user rule 2026-12-09): no commit that changes backend or frontend code, UI included, may go in without tests for what it adds or changes, and line coverage may not fall below **80 %** in either part (backend measured 84 % on 2026-12-09; `fail_under` in `backend/pyproject.toml`, `thresholds` in `frontend/vitest.config.ts`). Only commits that touch nothing but docs (`*.md`), `PLAN.md` / `MEMORY.md` or `graphify-out/` are exempt. How each kind is tested: backend with pytest; frontend logic, stores and components with Vitest + Testing Library (jsdom); the 3D scene through its logic (`canvas/reactions.ts`, store, camera maths) in unit tests, while what is drawn is checked with real-GPU screenshots and files that only draw WebGL are left out of coverage; deploy files (Dockerfiles, compose, Caddyfile, workflow, VPS script) by building the images, running the whole stack and a small automated check of the config. Before the first commit under this rule the existing frontend is backfilled to the same 80 % (user choice: nothing is committed until then, deploy files included). Enforced by Claude before every commit, not by CI.

## 5. Handoff Protocol ("chuyển giao")
When the user says **"chuyển giao"**, summarize the current conversation into a handoff note with these sections (plus **Bắt đầu phiên sau**, below):
- **Đã làm**: completed work, with file paths touched and verification results.
- **Chưa làm**: remaining tasks / next steps, in priority order.
- **Chưa chốt**: open decisions and questions awaiting the user.
Then: print the note in chat, write it to the `## Handoff` section at the bottom of `@PLAN.md` (replace the previous note; keep only the latest, stamped with its date), move verified facts/decisions into `@MEMORY.md`, and remind the user to run `/compact` (Claude cannot trigger it itself).
- **`@MEMORY.md` is organized by date**: one `## YYYY-MM-DD` section per handoff day (the actual date of the handoff). Write that day's work/facts/decisions only into that day's section; never append them to an older day's section. Several handoffs on the same day → merge into that day's section (no new section). Keep older days' sections as history.

The note must let a **brand-new session resume with zero chat history**:
- Add a 4th section **Bắt đầu phiên sau**: the exact first action (task ID, file path, command to run, or question to ask the user) so work can start immediately.
- Use full file paths and task IDs from `PLAN.md`; never write "như đã bàn", "file kia" or anything that needs the old conversation.
- State the current status of each touched artifact (ran / not run, verified / unverified) and where outputs live.

**Session start**: before anything else, read `## Handoff` in `@PLAN.md` and `@MEMORY.md`, give the user a 2–3 line recap of where things stand, then proceed with **Bắt đầu phiên sau** (or ask the open question listed there).

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
