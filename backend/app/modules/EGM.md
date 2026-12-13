# Modules

## Overview
The five bounded contexts of the backend. Each one splits into `domain` (pure rules and ports), `application` (use cases), `infrastructure` (SQLAlchemy tables, repositories, external services) and `interfaces` (FastAPI routers and schemas); notification has only the last two. The contexts are not isolated: all except notification import from other contexts directly, mostly use cases, repositories and ORM models, so one request can write tables of several contexts in one session. Shared setup lives in [../core/EGM.md](../core/EGM.md), and routers are mounted in `app/main.py`.

## Subdirectories & Boundaries
- advisory: [./advisory/EGM.md](./advisory/EGM.md) - shelf life, calendar, reminders, assistant chat, cook ideas, week menu, meal log, shopping ideas
- identity: [./identity/EGM.md](./identity/EGM.md) - accounts, sign-in, households, kitchen profile
- inventory: [./inventory/EGM.md](./inventory/EGM.md) - storage, catalogue, stock, outcomes, shopping list, reports, barcode
- notification: [./notification/EGM.md](./notification/EGM.md) - reminder and push-subscription tables, Web Push sender
- recognition: [./recognition/EGM.md](./recognition/EGM.md) - photo scans: detection, freshness state, review and confirm
