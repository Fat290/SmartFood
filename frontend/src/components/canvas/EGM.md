# frontend/src/components/canvas

## Overview
The WebGL part of the app: the full-screen 3D kitchen behind the interface (React Three Fiber), its moving doors and drawers, the household's real foods inside the fridge, and a small animated colour background for cards. `parts.ts` and `foodModels.ts` hold the rules as plain code and are unit tested; the files that only draw are left out of coverage and checked with screenshots on a real GPU.

## Interface
- `KitchenCanvas` is what the app mounts: a browser-only dynamic import of `KitchenScene`. [KitchenCanvas.tsx:KitchenCanvas]
- `KitchenScene()` (default export) draws the canvas, camera, controls, room, food and effects. [KitchenScene.tsx:KitchenScene]
- `FridgeFoods({ kitchen, parts, onMove })` puts the household's foods in their compartments; `DRACO` is the path of the self-hosted decoder. [FridgeFoods.tsx:FridgeFoods] [FridgeFoods.tsx:DRACO]
- `kitchenParts(scene, clips, still, onMove)` controls every door, drawer, hob and tap, and returns `want`, `at`, `tap`, `isOpen`, `breathe`, `update` (type `KitchenParts`); `partOf(object)` names the part a mesh belongs to. [parts.ts:kitchenParts] [parts.ts:partOf]
- `FOOD_MODELS`, `FoodModel`, `modelOf({ name, category })`: the 25 food models, their sizes, and which one stands for a food. [foodModels.ts:FOOD_MODELS] [foodModels.ts:modelOf]
- `Area`, `SHELVES`, `CRISPERS`, `DOOR_BINS`, `FREEZER`, `Slot`, `SAMPLES`, `restock(before, foods)`: where food can stand and who stands where. [foodModels.ts:SHELVES] [foodModels.ts:restock]
- `LiquidBackdrop({ score })` (default export) is the animated background, and `paletteAt(score)` gives its colours. [LiquidBackdrop.tsx:LiquidBackdrop] [LiquidBackdrop.tsx:paletteAt]

## Invariants
- A moving node in the GLB names its clips in its glTF extras (`open_clip`, `close_clip`, optional `loop_clip`, `needs_open`, `loop_clips`), so a new door needs no code. Every clip named there must exist in the file. [parts.ts:kitchenParts] [parts.ts:start]
- A part's name is its open clip without `_Open` or `_On`, and `needs_open` must hold such a name. [parts.ts:partName]
- A part opens only when the part it needs is open and at rest, and shuts only after the parts that need it. [parts.ts:step]
- The GLB is saved with both fridge doors open: every close clip is played to its end at start, before the tap areas are measured. [parts.ts:doorway]
- The scene depends on names in the GLB: node `Floor`, light `Fridge_Light`, several materials (`M_Glass`, `M_Glow`, ...), and the node prefixes that map a click to a tab. [KitchenScene.tsx:OPENS]
- Each food GLB must hold the clips `Drop_In` and `Take_Out`. [FridgeFoods.tsx:Food]
- `FOOD_MODELS` keys and sizes must match the files in `public/models/foods/`, because placement uses the sizes. [foodModels.ts:FOOD_MODELS]
- In the list of names the first match wins, so a longer name stands before a shorter one. [foodModels.ts:NAMES]
- Foods that stay keep their place; a food without a free spot, and all pantry food, appear only in the list. [foodModels.ts:restock]
- The canvas draws on demand, so anything that moves the scene must call `invalidate()`. It stops while a phone sheet covers it. [KitchenScene.tsx:PauseWhenCovered]
- Time steps must be capped, because the first frame after a pause carries the whole pause. [KitchenScene.tsx:CameraRig]
- Shadow maps do not update by themselves: code that moves something with a shadow calls `redraw`. [KitchenScene.tsx:redraw]
- The room's light is baked (maps stored / 3, panorama / 4, second UV set), and every lamp in the model except `Fridge_Light` stays hidden. [KitchenScene.tsx:setupLight] [KitchenScene.tsx:LIGHTMAP_INTENSITY] [KitchenScene.tsx:ENV_INTENSITY]
- `NoNegative` must sit right after `BrightnessContrast`, or a real GPU draws white specks in deep shadows. [KitchenScene.tsx:NoNegative]
- Phones get a pixel ratio of 1, the 2048 px light map, and no outline, bloom or fridge shadow; other screens a ratio of at most 1.5. [KitchenScene.tsx:KitchenScene]
- Under reduced motion parts and foods jump to their end, loops do not run, and the background draws still frames. [parts.ts:still] [LiquidBackdrop.tsx:LiquidBackdrop]
- The background's colours are checked for contrast with the text over them. [LiquidBackdrop.tsx:STOPS]

## Side Effects
- Loads `/models/kitchen_walkthrough.glb`, `kitchen_light.jpg` (phones `_2k`) and `kitchen_env.jpg` at start, and the night versions the first time dark mode is on. [KitchenScene.tsx:MODEL_URL] [KitchenScene.tsx:lightFiles] [KitchenScene.tsx:setNight]
- Loads `/models/foods/<model>.glb` for each food shown. [FridgeFoods.tsx:Food]
- Reads the food store, and changes the slots only when a loaded, error-free list arrives. [FridgeFoods.tsx:useFoodStore]
- Follows the scene store: the camera flies to the station of the view, and doors open or shut with it. [KitchenScene.tsx:flyTo] [KitchenScene.tsx:follow]
- A click on the room writes the tab, hotspot or inspected food to the scene store. [KitchenScene.tsx:KitchenModel]
- Explore mode and the drag on Home add pointer (and wheel) listeners to the canvas and window, and remove them on leaving. [KitchenScene.tsx:ExploreControls] [KitchenScene.tsx:HomeOrbit]
- Every drawn frame calls `glassMoving()`, so the big glass panes only blur while the room moves. [KitchenScene.tsx:glassMoving]
- `LiquidBackdrop` opens its own WebGL context and animates only while on screen; without WebGL the CSS background shows. [LiquidBackdrop.tsx:LiquidBackdrop]

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
