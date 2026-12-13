# Inventory

## Overview
The kitchen's stock: storage places, the food catalogue, stock entries with their freshness history, used and discarded records, the shared shopping list, the waste report, the activity feed and barcode lookup. Other contexts read and change stock through this context's use cases and repositories, so its ownership checks and row lock apply to them too.

## Subdirectories & Boundaries
- application: [./application/EGM.md](./application/EGM.md) - stock, outcomes, dashboard summary, shopping list, waste report, activity and barcode use cases
- domain: [./domain/EGM.md](./domain/EGM.md) - stock entities, urgency and advice rules, waste report and unit conversion
- infrastructure: [./infrastructure/EGM.md](./infrastructure/EGM.md) - storage, catalogue, stock and shopping tables, their repositories and the Open Food Facts client
- interfaces: [./interfaces/EGM.md](./interfaces/EGM.md) - the /storage, /catalog, /inventory and /shopping routes
