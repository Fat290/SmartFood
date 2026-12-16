# SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router

## 1. Project Overview
AI-powered household fridge & food management web application:
- **AI Pipeline**: Input Image -> YOLO11 (detect bbox + food type) -> Crop ROI -> Freshness Classifier (`Fresh`, `Semi-Fresh`, `Rotten`) -> Rule-based Remaining Shelf-Life (USDA FoodKeeper) & RAG Advisory.
- **Monorepo Structure**: `/ml` (CV training & ONNX export; local only, git-ignored since 2026-11-22), `/backend` (FastAPI DDD), `/frontend` (Next.js App Router, Three.js, GSAP, PWA). The git repository holds backend, frontend and the root docs.

## 1b. Current Focus: Fresh Food Vision First (user decision 2026-11-23)
- **Phase 1 (absolute priority)**: fresh food only: vegetables, fruit, meat, fish / seafood (`freshness_supported = true`).
- **Meal log (user decision 2026-11-26, added to Phase 1)**: a "Meals" tab where the user photographs a cooked dish; Gemini names the dish, its ingredients and estimated grams, and every calorie / nutrient figure is computed from USDA FoodData Central (`nutrition_foods`), never written by the LLM. The user edits the dish, ingredients and grams before saving to a per-user daily log, compared with an optional kcal/day target the user types in or takes over from the suggestion made of their body data (user decision 2026-12-13, replaces "no body or health data": height, weight, birth year, sex and activity are optional, seen by their owner alone, never sent to Gemini; Mifflin-St Jeor in `identity/domain/body.py`, nothing for anyone under 18).
- **Phase 2 (out of scope for now)**: dry goods, spices, packaged supermarket goods (`Pantry`, `freshness_supported = false`) and receipt OCR. Write no new code and download no dataset for this group until the fresh-food pipeline is done. Manual pantry entries stay as they are; the barcode tab (Open Food Facts) was removed from the app on 2026-12-15 (user), its backend route `GET /catalog/barcode/{code}` is left unused.
- **Two scan tabs (user decision 2026-12-15, replaces the 2-tier YOLO + classifier + Gemini cross-check pipeline of 2026-11-23 / 2026-11-24)**, module `backend/app/modules/recognition/`:
  - **Shopping tab** (`/vision/scans`, tables `ai_scans`, `ai_detections`, `freshness_assessments`): Gemini alone names, groups and counts the foods in a photo; it judges NO freshness. Every item is stored unchecked unless the user sets a state; the date comes from USDA FoodKeeper for the chosen zone.
  - **Freshness tab** (`GET /vision/freshness/foods`, `POST /vision/freshness`): two sub-tabs, Fruit and veg / Meat and fish (user decision 2026-12-16, no food picker). Fruit and veg: the user photographs one piece; one two-output ONNX model (notebook `ml/scripts/03b_freshness44_two_head.ipynb`, Freshness44, MobileNetV3-Large, installed temporarily from Kaggle run 1 until the rerun) names it (21 foods, or Other, which gets no state) and judges Fresh / Rotten on a square of the photo (`GUIDE` = 0.7 of the shorter side, `recognition/domain/freshness.py`), in the middle until the user taps the photo to move it (`x`, `y`) or drags a handle to resize it (`width`, `height`: corners change both, the middle of an edge one; each side at least 0.3 of the shorter side; a rectangle is padded to a square in its own mean colour before the model sees it; judged again on letting go; user decisions 2026-12-16). The result shows the name with its %, the state with the fixed advice ("Unclear" under 0.7) and two bars. Nothing is stored. The old 7-food classifier (round 2) is in `ml/models_onnx/backup_r2/`, round 1 in `backup_r1/` (the backend code that read them is in git before 2026-12-16). Meat and fish say "no model yet" until a meat / fish model that passes the masking check is installed (notebook `ml/scripts/02b_meat_fish.ipynb`; round 1 of 2026-11-26 judged the background). The "Re-check" of a kitchen item uses the same endpoint and suggests the state only when the model names that same food (otherwise "the photo looks more like X").
  - YOLO11s (rounds r5–r7) is out of the app; notebooks, models and measurements stay in `ml/` for the report (alone it found 19–29 of 85 market foods).
  - Rule 4.1 still applies: the advice is hard-coded from the state, and under 0.7 the freshness tab gives no state (the user judges).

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
1. **Food Safety Guardrail**: The freshness STATE comes only from a freshness classifier in the freshness tab, for the foods it was trained on (see §1b); everything the shopping scan finds stays unchecked unless the user sets a state (user decision 2026-12-15; Gemini never judges freshness). The ADVICE is always hard-coded from the state, never written by an LLM: `Rotten` -> advise discard; `Semi-Fresh` -> advise early use without promising fixed remaining days. Low classifier/YOLO confidence requires manual user confirmation (Human-in-the-loop). Kitchen assistant chat (user decision 2026-11-21, "two kinds"): general advice on storage, nutrition, cooking and the kitchen may come from the LLM, but every FIGURE must cite a tool source of the right kind — storage times -> USDA FoodKeeper or the user's kitchen, nutrient amounts -> USDA FoodData Central — and sentences with an uncited figure are removed by a deterministic check (`backend/app/modules/advisory/domain/assistant.py`). Use-soon / spoiled food never gets a storage time or day count; spoiled food also gets the app's fixed discard notice. The assistant only proposes writes (shopping list, nutrition profile); the user confirms each with a tap.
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
