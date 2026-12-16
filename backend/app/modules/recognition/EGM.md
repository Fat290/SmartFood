# Recognition

## Overview
Two photo tasks (user decision 2026-12-15). The shopping scan: a photo is cleaned, stored and named in the background by Gemini; the user reviews the result, and the confirmed items become inventory entries, unchecked unless the user sets a state. The freshness check: the user picks a food and photographs one piece; that food's ONNX classifier judges a square of the photo, in the middle or around the point the user tapped, and nothing is stored.

## Subdirectories & Boundaries
- application: [./application/EGM.md](./application/EGM.md) - open, run, read and confirm a scan; keep corrected crops
- domain: [./domain/EGM.md](./domain/EGM.md) - scan entities, the AI and storage ports, and the human-confirmation rules
- infrastructure: [./infrastructure/EGM.md](./infrastructure/EGM.md) - upload cleaning, scan tables and repository, photo storage, and the AI adapters below it
- interfaces: [./interfaces/EGM.md](./interfaces/EGM.md) - the /vision/scans routes and the scan quotas
