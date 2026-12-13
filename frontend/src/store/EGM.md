# frontend/src/store

## Overview
Two hooks that most of the interface reads. `useFoodStore` is the household's food as the screens see it; despite its name it is not a Zustand store but a selector over TanStack Query. `useSceneStore` is a real Zustand store of what is open: tab, camera station, sheet, dish, week pane.

## Interface
- `useFoodStore(select)` gives `items`, `isLoading`, `error` and `busy`. [useFoodStore.ts:useFoodStore]
- Its actions: `addFood(food)`, `setFreshness(id, freshness, rechecked)`, `moveFood(id, sectionId)`, `removeFood(id)`, `consumeFood(id)`, `takeSome(id)`, `discardFood(id)`. [useFoodStore.ts:addFood] [useFoodStore.ts:takeSome]
- `useInventorySummary()` is the query for the totals computed by the backend. [useFoodStore.ts:useInventorySummary]
- `FoodItem`, `Freshness`, `ItemState`, `FoodLocation`, `FoodState`, and the lists `FRESHNESS`, `LOCATIONS`, `CATEGORIES`; `toFoodItem(entry)` maps an API entry to a `FoodItem`. [useFoodStore.ts:toFoodItem] [useFoodStore.ts:CATEGORIES]
- `dateKey`, `inDays`, `daysUntil` work on local dates; `showsDays`, `byUrgency`, `freshnessScore` on states. [useFoodStore.ts:daysUntil] [useFoodStore.ts:freshnessScore]
- `useSceneStore` fields: `tab`, `angle`, `sheet`, `explore`, `recentered`, `tour`, `compartment`, `inspected`, `mealDraft`, `cookDish`, `cookView`, `weekPane`, `weekDay`. [useSceneStore.ts:SceneStore]
- Its actions: `setTab`, `select`, `selectCompartment`, `setAngle`, `setSheet`, `setExplore`, `recenter`, `setTour`, `inspect`, `setMealDraft`, `openDish`, `setCookView`, `setWeekPane`, `setWeekDay`, `openWeek`. [useSceneStore.ts:SceneStore]
- `TABS`, `TAB_IDS`, `Tab`, `panelOf(tab, view)`, `panelWidth(tab, short, screen, view)`: the tabs and the width of their panel. [useSceneStore.ts:TABS] [useSceneStore.ts:panelWidth]
- `HOTSPOTS`, `ANGLES`, `COMPARTMENTS` with their types and id lists, `viewOf(state)` (the camera station), and the types `CookView`, `WeekPane`, `View`, `Sheet`. [useSceneStore.ts:COMPARTMENTS] [useSceneStore.ts:viewOf]

## Invariants
- Days left are shown only for Fresh and Unchecked food, never for Semi-Fresh or Rotten (food-safety rule 1). [useFoodStore.ts:showsDays]
- An entry without a state is Unchecked, never assumed Fresh. [useFoodStore.ts:toFoodItem]
- The score is the mean of Fresh 100, Semi-Fresh 50 and Rotten 0 over assessed food only, as in the backend, and 0 when nothing is assessed. [useFoodStore.ts:SCORE]
- Urgency order is Rotten, Semi-Fresh, then Fresh and Unchecked together. [useFoodStore.ts:RANK]
- `removeFood` is only for an entry added by mistake; eating and throwing away use `consumeFood` and `discardFood`. [useFoodStore.ts:removeFood]
- Buttons that change stock stay disabled while `busy`, so a double tap does not send twice. [useFoodStore.ts:busy]
- `addFood` throws when no storage section matches the food's zone. [useFoodStore.ts:addFood]
- `takeSome` takes 1 unit when more than 1 is left, else half of the rest (at least 0.01). [useFoodStore.ts:takeSome]
- Calendar dates come from the local clock, not `toISOString`, which shifts to UTC. [useFoodStore.ts:dateKey]
- `CATEGORIES` must match the backend catalogue and the vision prompt; the section names in `COMPARTMENTS` must match the backend's default storage, and the first name is the "Move to" target. [useFoodStore.ts:CATEGORIES] [useSceneStore.ts:COMPARTMENTS]
- `setTab`, `select`, `selectCompartment` and `openWeek` all end explore mode; `setTab` also closes the week pane. [useSceneStore.ts:setTab] [useSceneStore.ts:openWeek]
- The panel never takes more than the screen minus 48 px; on a phone held sideways it is at most 416 px or 52 % of the screen. [useSceneStore.ts:panelWidth]

## Side Effects
- Every user of `useFoodStore` subscribes to the entries, storage and catalogue queries. [useFoodStore.ts:inventoryListEntriesOptions] [useFoodStore.ts:storageListLocationsOptions] [useFoodStore.ts:catalogListItemsOptions]
- Its actions create, update, delete, consume and discard entries through the generated client. [useFoodStore.ts:inventoryCreateEntryMutation] [useFoodStore.ts:inventoryUpdateEntryMutation] [useFoodStore.ts:inventoryDeleteEntryMutation] [useFoodStore.ts:inventoryConsumeEntryMutation] [useFoodStore.ts:inventoryDiscardEntryMutation]
- Every successful write invalidates all queries; nothing is updated ahead of the server. [useFoodStore.ts:refresh]
- The scene store lives in memory only. Raising `recentered` tells the camera to fly back. [useSceneStore.ts:recentered]

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
