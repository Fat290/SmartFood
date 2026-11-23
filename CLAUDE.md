# SMART FOOD GUARDIAN (SFG) — Master Context & Harness Router

## 1. Project Overview
AI-powered household fridge & food management web application:
- **AI Pipeline**: Input Image -> YOLO11 (detect bbox + food type) -> Crop ROI -> Freshness Classifier (`Fresh`, `Semi-Fresh`, `Rotten`) -> Rule-based Remaining Shelf-Life (USDA FoodKeeper) & RAG Advisory.
- **Monorepo Structure**: `/ml` (CV training & ONNX export; local only, git-ignored since 2026-11-22), `/backend` (FastAPI DDD), `/frontend` (Next.js App Router, Three.js, GSAP, PWA). The git repository holds backend, frontend and the root docs.

## 1b. Current Focus: Fresh Food Vision First (user decision 2026-11-23)
- **Phase 1 (absolute priority)**: fresh food only: vegetables, fruit, meat, fish / seafood (`freshness_supported = true`).
- **Phase 2 (out of scope for now)**: dry goods, spices, packaged supermarket goods (`Pantry`, `freshness_supported = false`) and receipt OCR. Write no new code and download no dataset for this group until the fresh-food pipeline is done. Existing features (barcode via Open Food Facts, manual pantry entries) stay as they are.
- **2-Tier AI architecture for fresh food** (module `backend/app/modules/recognition/`, API `/vision/scans`; tables `ai_detections` and `freshness_assessments`):
  - **Tier 1 — Multi-class detection & tier routing (`YOLO11s`, imgsz 640)**: no single blind `food` class. YOLO11s detects the fresh food type / group directly, and its `detected_class` decides which Tier 2 branch the crop goes to. Model choice (user delegated, 2026-11-23): YOLO11s, not YOLO11n. The scan runs as a background job, so ~130 ms ONNX on CPU is fine, and 11s is clearly more accurate. Roboflow images are only 640×640, so imgsz 960 adds no detail. Classes: fresh-food types only (Phase 1); the final list comes from the merged datasets (`PLAN.md`, ML-2.1b).
  - **Tier 2 — Specialized freshness assessment (MobileNetV3-Large / EfficientNet-B0)**: takes the crop plus `detected_class` and routes it to a specialized branch. The meat / fish branch reads muscle pigment and surface sheen; the vegetable / fruit branch (AgriFreshNET) reads wilting, bruise spots and skin colour. It returns `predicted_food_name` + `food_confidence` and `freshness_label` (`Fresh` | `Semi-Fresh` | `Rotten`) + `freshness_confidence`, saved in `freshness_assessments`.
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
1. **Food Safety Guardrail**: The freshness STATE comes from the Tier 2 classifier for the routed classes (today the 7 in `freshness_routing.json`; Phase 1 widens it to the fresh-food groups of §1b); for all other YOLO classes a vision-LLM fallback decides the state directly (user decision 2026-11-09 — no confirmation step; list it under Limitations in the report). The ADVICE is always hard-coded from the state, never written by an LLM: `Rotten` -> advise discard; `Semi-Fresh` -> advise early use without promising fixed remaining days. Low classifier/YOLO confidence requires manual user confirmation (Human-in-the-loop). Kitchen assistant chat (user decision 2026-11-21, "two kinds"): general advice on storage, nutrition, cooking and the kitchen may come from the LLM, but every FIGURE must cite a tool source of the right kind — storage times -> USDA FoodKeeper or the user's kitchen, nutrient amounts -> USDA FoodData Central — and sentences with an uncited figure are removed by a deterministic check (`backend/app/modules/advisory/domain/assistant.py`). Use-soon / spoiled food never gets a storage time or day count; spoiled food also gets the app's fixed discard notice. The assistant only proposes writes (shopping list, nutrition profile); the user confirms each with a tap.
2. **API Contract Sync**: Never manually write TypeScript interfaces in `/frontend` for backend responses. Generate types from FastAPI's OpenAPI schema.
3. **Think & Verify**: State assumptions before coding. Run verification commands before finishing any task:
   - Backend: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest`
   - Frontend: `cd frontend && pnpm tsc --noEmit`
4. **Interview When Unsure**: When information is missing or ambiguous (scope, data, design choice, priorities), do NOT guess. Interview the user with concrete questions (prefer `AskUserQuestion` with options + a recommended choice) before acting.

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