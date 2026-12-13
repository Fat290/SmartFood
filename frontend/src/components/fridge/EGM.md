# frontend/src/components/fridge

## Overview
The Fridge tab: zone tiles, the food list, and the inspector of one food. `HealthCard` is also shown on Home.

## Interface
- `FridgeStudio()` is the tab itself. [FridgeStudio.tsx:FridgeStudio]
- `CompartmentBar()` shows four tiles (all, freezer, chiller, pantry); a tap filters the list. [CompartmentBar.tsx:CompartmentBar]
- `InventoryList({ items, loading, selectedId, onSelect, detail })` is the searchable list, grouped by compartment, with use and discard buttons. [InventoryList.tsx:InventoryList]
- `PreservationInspector({ item })` shows the FoodKeeper storage time of one food per zone, with move, state, re-check and remove controls. [PreservationInspector.tsx:PreservationInspector]
- `HealthCard({ items })` shows the freshness score and the count per state. [HealthCard.tsx:HealthCard]
- `priorityOf(items)` returns the foods to use first. [ExpiringPriority.tsx:priorityOf]
- `compartmentOf`, `sectionsOf`, `sectionOf`, `itemsIn`, `sectionForZone` map foods and the API's storage tree to compartments. [compartments.ts:compartmentOf] [compartments.ts:sectionForZone]

## Invariants
- Spoiled food never appears in the use-first list, and its row offers only the discard button. [ExpiringPriority.tsx:priorityOf] [InventoryList.tsx:Row]
- When the advice has no zones (spoiled and use-soon food), the inspector shows only the fixed advice text, never a storage time. [PreservationInspector.tsx:PreservationInspector]
- "Use first" by date means at most 3 days to the best-before date; passed dates count too. [ExpiringPriority.tsx:SOON_DAYS]
- A move is offered only to a zone with a use-by date that is not passed and a matching section in the household. [PreservationInspector.tsx:movable]
- A move runs in a fixed order: change the section, recalculate the prediction the calendar reads, then refresh. [PreservationInspector.tsx:move]
- The user may set any of the three states by hand, but cannot choose Unchecked. [PreservationInspector.tsx:setFreshness]
- The inspector's remove button is for an entry added by mistake. [PreservationInspector.tsx:removeFood]
- Use, discard and remove stay disabled while the food store is busy. [InventoryList.tsx:busy]
- The health score is never a day count, and shows "--" when no food is checked. [HealthCard.tsx:HealthCard]
- One food is inspected at a time; picking it again closes it. [FridgeStudio.tsx:setPicked]

## Side Effects
- Reads storage advice and storage locations, and asks for a new prediction after a move, then invalidates every query. [PreservationInspector.tsx:advisoryStorageAdviceOptions] [PreservationInspector.tsx:storageListLocationsOptions] [PreservationInspector.tsx:advisoryCalculatePredictionsMutation]
- Changes stock through the food store's `setFreshness`, `moveFood`, `removeFood`, `consumeFood` and `discardFood`. [PreservationInspector.tsx:useFoodStore] [InventoryList.tsx:leave]
- Writes the compartment, the inspected food and the tab to the scene store. [CompartmentBar.tsx:selectCompartment] [FridgeStudio.tsx:setPicked] [InventoryList.tsx:setTab]
- Scrolls the opened row into view and animates rows with GSAP. [InventoryList.tsx:scrollIntoView] [InventoryList.tsx:useGSAP]

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
