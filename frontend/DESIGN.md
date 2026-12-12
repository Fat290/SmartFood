---
version: 6.0-simple-hud
name: SFG-3D-Walkthrough-HUD
description: v5 (user decision 2026-12-05, Figma https://www.figma.com/design/56qwfqjRdNeLiU79YNPd1S): the 3D walk-through kitchen fills the whole screen (100vw x 100dvh) and every piece of UI floats over it as frosted glass (HUD); the camera flies to a station per tab and frames the room beside the panel. The v4.3 tokens below are kept. Before v5 — Bento dashboard for Smart Food Guardian on a flat warm light-grey canvas (#F3F3F1, no colour blobs since 2026-11-22), after the user's health-dashboard reference (2026-11-19). White soft-lift cards; a few vivid mesh-gradient cards with frosted rims (green-peach score, orange use-soon, pink scan); a dot-matrix hero figure; lime count chips; the chosen tab a lifted white pill on a grey track. The baked-light 3D kitchen sits in one white studio card with a pale peach-green wash and numbered pin badges.

colors:
  # Surfaces
  canvas: "#F3F3F1"            # Page background, html fallback, theme-color. Warm light grey under the drifting colour fields (2026-11-27)
  surface-card: "rgba(255, 255, 255, 0.58)"   # v5 HUD pane (`card`): white 58 % over a real 32 px backdrop blur (saturate 160 %), white/75 rim, top catch-light, drop shadow. A `card` inside a HUD pane (`.hud .card`) is a flat white/50 tile without its own blur; in a <dialog> it is solid
  # The nav bars alone are milkier since 2026-12-12 (user decision): white 48 %, dark 70 %, so a tab's name holds 4.5:1 over the dark shelf.
  # Clearer glass (user decisions 2026-12-09): less fill, the same blur. `card`, `panel` and `glass` are white 30 % in light mode
  # (tiles inside a pane 36 % / 26 %), smoked charcoal 60 % in dark mode; instead of a thicker fill the room seen through the
  # glass is lit (brightness 1.25) or dimmed (0.7, `--glass-lift`) so text keeps 4.5:1. Dialogs keep their thicker glass.
  # Toggle tracks are pressed in (`well`: an inner shadow under the top edge, a light catch under the bottom; in dark mode the
  # chosen segment is #4a4641 so it does not vanish into the track). Light muted #3d3d42, dark muted #c9c3b9
  tile: "rgba(16, 16, 20, 0.04)"   # Rows and tiles inside a card (translucent, reads on any glass)
  pill: "rgba(16, 16, 20, 0.07)"   # Badges, hover step, input fill
  backdrop: "none: the canvas is flat (2026-11-22, the user removed the pink and purple blobs)"
  track: "rgba(28, 28, 30, 0.06)"   # Pill nav and segmented-control track (on canvas or on white)
  hairline: "rgba(16, 16, 20, 0.04)"

  # Ink
  ink: "#1C1C1E"               # Headings, values, primary button fill
  body: "#333338"              # Labels, secondary text. Darker since 2026-12-08 (was #616166, 3.5:1 on the clear glass over the room): 7.1:1 at the glass's median, 4.6:1 over its darker parts
  muted: "#4E4E53"             # Placeholders, disabled, third-level notes (was #8E8E93: 1.8:1 on the glass, now 4.7:1 at its median)

  lime: "#E4F35C"              # Chips only: item count, "Best". Text on lime is ink

  # Status, taken from the three meshes; dots, ticks, bars. Status text on white uses the -ink step (>= 4.5:1)
  fresh: "#3FA047"
  semi: "#F07A1A"
  rotten: "#E0457A"
  fresh-ink: "#237A33"
  semi-ink: "#A8530A"
  rotten-ink: "#B02D5F"

  btn-black: "#1C1C1E"         # Primary action fill, text #FFFFFF, rounded-full

  # Mesh cards (@utility in globals.css). Each runs light at the top (ink text), saturated in the middle (white figure
  # 24 px+, >= 3:1) and deep at the bottom (white small text >= 4.5:1), with a frosted rim: inset 0 0 28px 4px white/25
  mesh-fresh: "linear(180deg, #F2CAA2, #B8CF6A 15%, #46A446 34%, #378F3A 66%, #2B7A33) + peach blooms top-left/right + green bloom centre"
  mesh-ripe: "linear(180deg, #CFD8E2, #F2A25E 15%, #E8650F 34%, #C9580D 66%, #B04C0C) + blue-grey side mist + orange bloom centre"
  mesh-spoil: "linear(180deg, #F9CFDC, #F08BB0 15%, #E04479 34%, #C2336A 66%, #A8285A) + pink bloom centre"
  mesh-scan: "radial(circle at 72% 72%, #E2457E, #F08BB0 30%, #F9CFDC 62%, #FCE6ED)"   # scan tile; label top left in ink
  studio-glow: "radial(60% 55% at 78% 92%, #F8D6B0 45%) + radial(55% 50% at 18% 12%, #C8E4B0 40%) over #FFFFFF"

  # 3D scene now: the closed kitchen of 2026-12-11 (§ v6 HUD, "3D room v8"). What follows is its history;
  # the model files of v1 to v7 were deleted on 2026-12-12 and are in git at d262d48.
  # 3D scene (v5, 2026-12-05): the user's walk-through kitchen, d:\3d\scenes\kitchen_walkthrough_sfg.blend (a copy of
  # kitchen_walkthrough.blend: walls recoloured sage #b5c9a6 and cream #f2ede4, the terracotta appliances butter
  # #f1dda6, floor checker and gingham sage; a pantry cabinet over the fridge and a pin board on the back wall added),
  # exported to public/models/kitchen_scene_v4.glb with a Cycles light map baked from its three area lights
  # (kitchen_lightmap_v4.jpg, 4096 px; _2k for phones; light / 4, shown at 3.2 x PI) and AgX tone mapping like the .blend.
  # The v3 palette below is the backup (kitchen_scene_v3.glb, built by scripts/build_kitchen_scene_v3.py).
  # v3 toy-box kitchen (2026-11-28, the user's second reference): a 4 x 4 m L-shaped diorama with thick walls and slab,
  # matt clay-like flat colours, chubby rounded edges on everything; only floor, splashback and cloth have a pattern
  # Sage and cream (2026-11-28): the coral first tried clashed with the app's lime and green; orange is left to food
  scene-wall: "#f2ede4"        # cream paint; cut faces of the walls #faf7f1, slab edge #b9c7a8
  scene-stripes: "#b5c9a6 / #f7f3ea"   # 8 cm stripes on the splashback (both walls)
  scene-checker: "#c9d6bc / #f7f3ea"   # 40 cm floor tiles, grout #e9e6dc
  scene-oak: "#d9b88c"         # worktops and shelves; trim #c4a072
  scene-cabinet: "#f7f3ec"     # white fronts, brass knobs #d4a64c
  scene-range: "#f1dda6"       # butter-yellow retro range under a muted brass hood #c9a46a
  scene-gingham: "#8fae7f / #f8f6f0"   # cloth and cushions
  scene-fridge: "#7ea35c"      # retro olive fridge (2026-11-28): small freezer door over the big door, chrome handles, magnets
  scene-steel: "#9a9ea3"

typography:
  sans: "Be Vietnam Pro (next/font, --font-sans-face, latin + vietnamese, weights 300-700; user decision 2026-12-09: drawn for Vietnamese diacritics, replaces Plus Jakarta Sans)"
  # Dark mode (user decisions 2026-12-09): follows the device, Settings › Appearance (Device / Light / Dark) and a quick
  # sun / moon button on the HUD override it per browser (localStorage sfg.theme; lib/theme.ts, the head script in
  # lib/themeScript.ts sets .dark before first paint). Warm charcoal: canvas #171615, `white` (the surface token) #2a2826,
  # ink #f2efea, body #d8d2c9, muted #bab4aa, -ink steps lighter (fresh #86d28f, semi #f7b27a, rotten #f6a6c3, soon #ecb575).
  # `paper` (#fff) and `coal` (#1c1c1e) never flip: text on coloured fills, the tour bubble. Mesh / tint / lime fills keep
  # light-mode text. White text on a rotten fill uses `rotten-strong` #c8386b (4.96:1). The 3D room crossfades to a
  # baked night light map over ~1 s (warm spots over the island, LED strips over the counters, a blue moon window)
  numerals: "same family, font-variant-numeric: tabular-nums on every figure"
  dot: "Doto (next/font, --font-doto): the hero score only. Below ~60 px its dots blur, so smaller figures stay in the sans"
  hero-figure:  { family: dot, size: "clamp(80px, 8vw, 120px)", weight: 600, lineHeight: 1 }   # Freshness Score, centred on the mesh
  display:      { size: 44px, weight: 300, lineHeight: 1.05, letterSpacing: -0.03em } # Tab title, large counts
  title:        { size: 20px, weight: 400, lineHeight: 26px, letterSpacing: -0.01em } # Section titles inside a tab
  card-title:   { size: 15px, weight: 500, lineHeight: 20px }                         # Card headers, row names
  body:         { size: 14px, weight: 400, lineHeight: 20px }
  label:        { size: 12px, weight: 500, lineHeight: 16px, color: muted }           # Captions, axis labels, units: never below 12

rounded:
  card: 24px                   # Every card, the 3D studio card
  inner: 16px                  # Rows / tiles inside a p-2 card (24 - 8)
  inner-sm: 12px               # Inside a p-3 card, fields
  pill: 9999px                 # Buttons, tabs, pin badges, segmented controls

shadows:
  card: "0 1px 2px rgb(16 16 20 / 0.04), 0 12px 32px -12px rgb(16 16 20 / 0.10)"
  lift: "0 1px 2px rgb(16 16 20 / 0.06), 0 4px 12px rgb(16 16 20 / 0.06)"   # active tab, pressed segment, scan button
  pin: "0 1px 2px rgb(16 16 20 / 0.08)"

layout:                        # v5 HUD (desktop >= 1024); see ## Layout

Desktop (>= 1024 px), v5 (2026-12-05), one screen, no page scroll; the room is the whole background:

```text
+----------------------------------------------------------------------------+
| (Smart Food Guardian)   [Home|Fridge|Calendar|Meals|Cook] (Scan)  +-------+ |
|                                                                   | PANEL | |
| (bell)         3D ROOM, camera at the tab's station,              | 440 / | |
| (cart)         framed left of the panel (lens shift)              | 680   | |
| (chat)            pins 01 Fridge 02 Stove 03 Pantry 04 Calendar   |       | |
| (avatar)                    [Front | 3/4 | Top]                   |       | |
|      [Storage zones] [Quick actions] [Consumption]   (Home only)  +-------+ |
+----------------------------------------------------------------------------+
```

- **Brand chip** top left (leaf in an ink circle, name, today's date). **Nav** centred over the free part of the room on a 2xl screen (>= 1536), centred on the page below that, where the panel then starts under it (top 96). **Scan** is the liquid pink circle right of the nav; it opens the scanner in the panel and does not move the camera.
- **Tool rail:** a vertical `glass` pill at the left edge, centred: bell, cart, assistant, avatar (Settings).
- **Right panel:** the tab's content in one frosted pane, 440 px for Home and Fridge, 680 px for Calendar, Meals, Cook and Scan; it hugs its content up to the screen height and scrolls inside with masked edges. Home: Freshness Score and Use first. Fridge: the Preservation Studio, stacked.
- **Over the room:** Home has its bento at the bottom left (Storage zones, Quick actions with 3 tiles, Consumption; the chart only from 2xl), 196 px tall, 24 px from the bottom, and the view angle bar 16 px above it. Fridge has the hint "Tap a door or the freezer to open it" and the compartment bar there instead. The API-unreachable alert sits top left over the room.
- **Meals (2026-12-05):** a `Day | Journey` switch. Day: left the week strip (Mon–Sun kcal bars, arrows by week, future days off), the kcal ring against the user's target (green, orange when over) and 4 macro bars; right the black Photo pill and the type-it-in pill, the draft card (meal type pills guessed from the hour, editable) and the meals grouped Breakfast / Lunch / Dinner / Snack with their photo or an icon. Journey: a month calendar of dish photos (first photo of the day, `meals · kcal` from sm up), the streak chip and logged-day count on top, a tap opens that day. **Photo (2026-12-11):** the photo just taken shows at once under the buttons (scrolled into view, the scanner's light sweep, a status pill) until the draft opens. Meals are logged for today only (user decision): a past day is view-only, one full-width button "Go to today to log a meal" replaces the camera and typing buttons.
- **Cook (2026-12-05):** `Dishes | Week menu`. Dishes is three steps again (user decision the same day) under a 3-segment progress bar: 1 Tools (tiles, from Settings › Cooking, a change applies to this suggestion only), 2 Taste (up to 2 kinds of dish, chip rows People 1–6 and Time ≤15 / ≤30 / ≤60 / Any with an icon instead of the label on phones, the use-soon food by name), `Suggest dishes`, 3 the dishes. The tab opens on step 3 when there are dishes, else step 1; `Other dishes` and the "kitchen changed" notice (no automatic new batch) both go back to step 1. Step 3: a `Saved (n)` toggle and the black `Other dishes` pill; a 2-column (3 from sm) grid of dish cards: 16:10 art (style icon on its tint, or the user's photo once cooked), name, minutes · at-home count, a `Uses n use-soon` chip, the ♥ in the corner. A card opens its detail in place: At home / To buy (add to cart) / staples, numbered steps, the black `Cooked it` pill, which turns into the review (tick + amount per kitchen food, photo) and then offers `Log in Meals` (opens the Meals draft). Week menu: one dinner per day, leftovers to use soon on top.
- **Phones and tablets (< 1024 px):** see Mobile below.

## Mobile (primary audience)

Most users are on a phone. v5 (2026-12-05): the room fills the screen behind everything here too.

- **Top:** the brand chip, and the tools (assistant, cart, bell, avatar) in one `glass` pill beside it; padded for the notch.
- **Bottom sheet:** the tab's content in one frosted sheet with a handle, always as tall as at full and pushed down by `transform` (no height animation: it reflowed the tab every frame). Below full a vertical swipe anywhere on it moves it (its content scrolls only at full, like a maps app; sideways scrolling still works); at full the handle brings it down; a tap on the handle steps up; a flick goes one snap on. Three snaps: peek (a 132 px strip over the tab bar), half (52dvh) and full (100dvh - 112 px). Home opens at peek, every other tab at half. The room's framing follows the tab, not the snap (user 2026-12-08: on a phone the room re-framing under a moving sheet stuttered): Home frames it for the peek strip, the other tabs for a half sheet, and pulling the sheet draws no 3D frame; at full the canvas stops drawing (`frameloop="never"`). The handle also takes a swipe that starts up to 24 px above the sheet's edge (it turned the room instead). On Home the sheet carries the whole bento in order (score, use first, zones, quick actions, chart); on Fridge the compartment bar heads it.
- **Bottom tab bar** floats over the sheet: a clear 56 px `glass` pill (`Home · Fridge · Calendar · Meals · Cook`, icons only, each name its `aria-label`, the open one in a sliding white pill) and the Scan liquid circle beside it.
- **Pins** show their number only (portrait screen).
- **Explore mode** (2026-12-05): an `Explore` glass pill (footprints) beside the Home angle bar on desktop, over the peek sheet on a phone. It fades out the panel, the bento, the angle bar and the tools (`inert`), keeping the brand chip, the nav (centred) and the tab bar, with no lens shift. One finger or the mouse drags the view (the room follows the pointer), scroll or pinch walks along it, a click on the floor (a white ring marks the spot) walks there at eye height (1.55 m); the room bounds and a 0.6 m clearance from anything in the way stop it; the front of the room is a wall (`Wall_Front_Fill`), so no turn shows the void outside, and entering moves the camera inside the walking box first. A bar at the bottom carries the hint, `Reset view` (back to the Home angle) and the black `Show panels` pill (Esc too). Clicking an object or a tab ends it and flies to that station.
- **Performance:** on phones the canvas renders at dpr 1, uses the 2k light map and skips Bloom.
- **Grade** (2026-12-11): the light map as baked, AgX, then contrast +0.08, saturation +0.14 and a soft vignette (offset 0.32, darkness 0.34); Bloom only above 2.2 (the window). N8AO ambient occlusion crashes with this three, so none.
- **3D look** (v5): the toy shader, tilt-shift, grade and outlines of 2026-12-01 went with the v3 room (they were off since 2026-12-02 and keyed to its materials). Hover shows a pointer cursor on what a click opens.
- **Scan:** the first button is `Take photo` (`capture="environment"` opens the rear camera directly).
- **Lists:** a food row puts name and shelf life on the first line and its controls on a second line when the row itself is under 32 rem (a container query: the 440 px desktop panel needs it too, 2026-12-05).

## Responsive (user decisions 2026-12-11)

| Screen | Content | Nav | Logo |
|---|---|---|---|
| Upright phone, < 768 px | bottom sheet, full width | icon bar + Scan at the foot | mark only |
| Upright tablet, 768-1023 px | bottom sheet, centred, at most 640 px | the same bar with names | mark + name |
| Phone held sideways (560-1023 px wide, at most 500 px high; `short:`) | side panel, `min(26rem, 52vw)`, full height | icon bar under the room | mark only |
| 1024-1279 px | side panel, 520 / 800 px | top, right after the mark | mark only |
| from 1280 px | side panel, 520 / 800 px | top, centred | mark + name |

What is inside a panel follows the panel's width (`@container`), not the screen's. Sheets (cart, bell, settings, kitchen, assistant) fill a phone and are side sheets from 640 px (the assistant from 768). No text under 12 px, none cut where it carries advice ("check it before eating"), no scrollbar, no sideways scroll at 360 px. Both themes are checked at 360, 390, 768, 844x390, 1024, 1180, 1280, 1440 and 1920 px.

## v6 Simple HUD (user decision 2026-12-05, Figma page "v6 — Simple HUD")

Supersedes the v5 Home layout, pins and angle bar below; the v5 tokens and stations stay.

- **Surfaces:** the right panel (desktop, top-24, `--panel` wide) and the phone sheet use the `panel` utility: near-solid white (94 %), 16 px blur, radius 28. Inside it a `card` without a mesh is a flat tile; mesh cards (the fridge health card) keep their mesh.
- **Navigation:** the labelled tab bar is primary (desktop: one glass pill centred at the top with the Scan button in it; phone: a bottom bar of icons only (user 2026-12-05; names kept for screen readers) beside the icon-only Scan circle). The bell, cart, assistant and avatar sit in one glass pill at the top right. Clicking a 3D object still opens its tab; on desktop the hovered object gets a white `Outline` (postprocessing). No numbered pins, no Front / 3/4 / Top bar, no tool rail, no bottom dock. `Explore the kitchen` stays (bottom left on Home).
- **Home (`ui/HomePanel.tsx`):** greeting (morning / afternoon / evening + name), the fridge `HealthCard` (fridge + freezer, kept from the old Home at the user's request), "To do today" (at most 4 rows, one action each: Spoiled → Discard, Use soon → Recipe ideas, Fresh near its date → Used, an unchecked fresh food → Check, which opens it in the Fridge tab), the black `Scan food` button and "or add an item by hand". An empty kitchen shows a 3-step start card instead. **Closed loop (user decisions 2026-12-08):** "To do today" opens with at most two action cards, then at most 2 rows for food only the user can settle (near or past its date whether checked or not, as the bell reminds, since 2026-12-12; then unchecked fresh food). Card 1, when food is to use soon: the dish among the Cook ideas that takes the most of it with "Cook now" (the Cook tab opens on that dish, the burner lights); with no such dish it asks the Cook tab for ideas. Card 2, when food is spoiled: "Clear out & add to cart" throws all of it away and puts the names on the shopping list; nothing is sent while its note shows (5 s) and the note's Undo calls it off. The Cook tab's "I cooked this" keeps its review step (untick, amounts, photo, then the optional meal log): the user chose not to make it one tap. **Consumption panel (user decision 2026-12-08):** on desktop the used / thrown-away chart leaves the Home panel for a glass panel of its own at the bottom left over the room (26 rem wide, above the Explore button; hidden while the kitchen is empty); on phones it stays in the sheet under the health card. The chart (`ConsumptionChart` in `ui/OverviewBento.tsx`, also Settings › Reports) is two smooth stacked areas of the running totals over the range (user decision 2026-12-08: daily counts are mostly zero, so daily areas never met and nothing looked stacked), with a strong fading fill on the light glass, used green under thrown away pink (hand-drawn SVG, no chart library). The lines flow: each rise eases in over the quiet days before it instead of stepping up on its day (user decision 2026-12-08, knowing the line then shows growth on days when nothing happened; the pointer reads the true day). The bands rise from the baseline in 0.9 s when the chart appears or the range changes and the total counts up (none under reduced motion); a large light total with the share thrown away, a 7 / 30 days switch (`last_30_days` of `GET /inventory/summary`), the Report button, and the pointer or a touch reads one day (guide line, dots, dark pill).
- **Fridge tab:** 4 zone tiles (All, Freezer, Fridge, Pantry: count + a state-mix bar) that filter, the list titled "In your kitchen" with status chips (All, Use soon, Spoiled, Not checked), the Preservation Inspector, and a lime hint on opening the fridge door in the room.
- **Food detail (user decision 2026-12-05):** tapping a food in the Fridge list opens its Preservation Inspector inside that row (one column), and the row scrolls to the top of the list; a second tap closes it, one food open at a time. Nothing is open by default.
- **Glass (user decision 2026-12-05, "transparent like the navbar"):** the right panel, the phone sheet and the pop-up sheets (notifications, cart, settings, assistant) are the nav bar's clear glass: white 45-50 %, blur 20 px (panel) / 28 px (pop-up sheets, to smear the page text behind on a phone), saturate 180 %, bright rim. Big cards inside are a thinner pane (white 38-55 %, rim, no second blur), not flat grey tiles.
- **Home chart and sizes (user decision 2026-12-05):** Home shows the used / thrown away chart (paired columns per day, 7 days, waste rate in the lead) under the fridge health card. Panels are ~20 % wider: 520 px (Home, Fridge), 800 px (the others). On a phone the brand chip is the logo alone.
- **Settings:** a `Reports` group holds the consumption chart (used vs discarded, 7 days); Account has "Show the tour again".
- **Tool bar and Shared kitchen (2026-12-08, user decision; Figma page "v8 — Tool bar + Shared kitchen"):** the tools top right rest as the avatar alone in its glass pill, with a pink dot when a reminder or something to buy waits; the pointer, keyboard focus or a tap opens them to the left (bell, cart, assistant, shared kitchen, avatar), each with its name in an ink pill under it; they close 0.4 s after the pointer leaves, on Escape, on a tap elsewhere or once a button opened its sheet, and stay open while the assistant is open or the tour runs (`ToolBar` in `AppShell.tsx`). The shared kitchen is a sheet of its own (`ui/KitchenSheet.tsx`, 768 px, two columns from `md`, one column below; no longer a group of Settings): left the kitchen's name (an inline title the owner edits), the invite code on a lime plate with a black copy button, the members with what each did in 30 days (added, used, thrown away: counts, no rank) and joining / leaving; right the activity of the last 7 days (`GET /inventory/activity`: food put in, used, thrown away, put on the shopping list), a heading per day, what one person did to several foods within ten minutes as one line (`lib/activity.ts`). Each column scrolls on its own with masked edges (one scroll on a phone), people are the `Who` discs, amounts carry the translated unit.
- **Room interaction (user decision 2026-12-05):** Home opens on a wider view from the front-right corner (the whole room, the island no longer fills it); on Home a drag or one-finger swipe orbits the camera round its aim, clamped above the floor and inside the walls, and the angle stays until another tab opens or Home is tapped again (a second tap on any open tab flies its camera back). In any other tab a click on an empty part of the room (wall, floor, ceiling) returns to Home; objects with a tab still open it, fridge doors still toggle, a drag is not a click. The Scan button is green liquid (`LiquidBackdrop` at score 100 on `bg-fresh`).
- **Plain state labels:** Fresh / Use soon / Spoiled / Not checked (VI: Còn tươi / Dùng sớm / Đã hỏng / Chưa kiểm tra).
- **3D room v6 "cosy toy" (user decision 2026-12-05):** rounded blocks at real proportions, brighter mint + cream + painted wood, peach knobs and accents; a 1.6 × 0.9 m island with three peach stools; toy pot and pan on the stove, kettle and spice jars, a mint toaster, a wall clock and two fruit pictures; herbs on the window sill, a toy floor plant by the window; no pendant lamps, fruit tray or chopping board. The stove is off; in the Cook view the front-left knob turns, blue gas flames lick out under the pot and steam rises (reduced motion: still flames, no steam). Lighting (user 2026-12-05: "a bit darker, with object shadows"): a low sun through the right window throws window patches and the island and stool shadows on the floor, the area fills are dimmed, and baked ambient occlusion (55 %) grounds every object; the bake is shown at 2π.
- **3D room v7 (user decisions 2026-12-07):** the room is 0.5 m wider and deeper and 0.3 m higher (a tall white cabinet fills the gap beside the fridge); the pin board and the two pictures hang on the left wall, a small oak shelf with plants takes the back-left corner; the fridge is stocked (glass shelves with white trim, two crispers, door bins, warm 3000 K light). The sink is a deep rounded farmhouse basin (27 cm) with a brass bridge tap (swan neck, two cross handles), a wooden dish rack, a soap pump with a sponge dish and a brass rail with three mugs and a wooden spoon. **Touch:** every object answers a tap: a light bounce by default, and its own behaviour for the tap (water runs, handles turn), kettle (steam), toaster (toast pops), clock (hands race, then show the real time), plants (sway), pictures, mugs and spoon (swing), stools (spin), stove knobs (twist), cabinet doors and drawers (nudge), hood (lamp), oven (door opens). The fridge, stove, island, pin board and pantry still open their tab first; in Explore mode everything reacts. One-shot reactions are skipped under reduced motion; switches still work. **Light:** as deep as the .blend's viewport: direct light and sun patches at full strength, little bounced light, strong contact shadows, no flat fill from the environment (it only mirrors: brass, chrome, glaze); the fridge enamel shows glossy streaks of the lamps. **Fire and water (user decisions 2026-12-08):** the stove burns like real gas in the Cook view: a ring of small blue teardrop flames with a brighter core and a slightly orange tip, a gentle flicker, a soft blue glow under the pot, thin wisps of steam that fade as they rise (reduced motion: still flames, no steam). The tap floods the sink: the water rises for about 8 s, then spills over the front rim as a thin sheet and a puddle spreads on the floor; a second tap shuts it, the basin drains in about 4 s and the puddle dries.
- **3D room v8 "closed kitchen" (user decisions 2026-12-11; replaces v7):** a real room of 5.4 x 4.8 x 2.9 m after the user's picture: white beadboard cabinets, oak pantry wall, sage fridge, terracotta plaster hood, cream tiles, an island with three stools, two lamps over it, pictures, a wall calendar and a large plant. **Light (user: "no depth, no shadows, too glaring"):** low sun through the window draws its panes and the stools on the floor, warm strips under the cabinets, dark corners under furniture, whites that never burn out; at night the two lamps, the strips and a cold moon. **Fridge:** picking the Fridge or Freezer compartment opens that door, leaving shuts it; a tap on a door or drawer works too. A door or drawer never makes the user wait (user 2026-12-12): tapped again on the way, it turns round at once, and a tap into an open cupboard, where its door was, shuts it. The household's own food stands in its compartment, goes in and out with a small move, and a tap on it opens its details; an empty kitchen shows samples. **Motion:** leaves, lamps and steam move for about 8 s after the camera settles, then rest.
- **Tour (`ui/Tour.tsx`):** first run only (`localStorage sfg.tourDone`), 2.6 s after load, 3 steps on the `data-tour` targets `tabs`, `scan`, `assistant`: the room dims, the target gets a lime ring, a dark bubble explains it; Skip / Next, Escape closes.

## Tabs

The app is `/` only. Moving between features is moving between tabs; the 3D camera follows.

v5 stations (the Cam_Pos_* / Cam_Target_* empties of the .blend; numbers in `KitchenScene.tsx` VIEWS): Home = Front, 3/4 or Top; Fridge = the fridge (the pantry cabinet when 03 Pantry is picked, its flap lifts); Calendar = the pin board; Meals = the island; Cook = the stove; Scan = no move. The Split column below is v4 history (now the panel width, see layout.panel).

| Tab | Split | Camera | Right side (src/components/ui/) |
| --- | --- | --- | --- |
| Overview | 42 / 58 | Front, 3/4 or Top (segmented control under the model) | `OverviewBento`: 2x2 bento, `Freshness Score` (mesh by score band, dot-matrix figure), `Expiring Next` (dated list, black `Cook now`), `Storage Zones` (segmented bars for Fridge, Freezer, Pantry), `Quick Actions` (pink mesh Start AI scan tile, Find a recipe, Open calendar, Browse inventory). Under the model: `Consumption` line chart (used vs discarded, 7 days) |
| Inventory | 42 / 58 | The closed fridge (pins only filter) | Fridge Preservation Studio (`src/components/fridge/`, 2026-11-21): `HealthCard` (score over fridge + freezer, mesh by band) and `ExpiringPriority` (black `Cook now`), `InventoryList` (search, filters All / Expiring / AI scanned / Packaged, a Map / List switch with Map first. `FridgeMap` (2026-11-22) draws the fridge flat: its compartments as full-width rows top to bottom (shelf, door bins, crisper, freezer), the pantry below, each zone header picking that compartment like a pin. A tile shows icon, name, a status dot and days left (use soon / spoiled show their advice, never days), and the amount, plus a ⋯ menu Use some / Use all / Discard. The List has the search and, beside it, one `Filters` button (2026-11-27; ink with a lime count while any filter is on) opening a popover box tethered to it (`.use-menu`, light-dismissed) with `Where` (Everywhere · Freezer n · Fridge n, the same state as the bar under the 3D fridge) and `Show` (All · Expiring · AI scanned · Packaged · Mine) as chips, `Reset` and `Done` and is chunked by compartment (Freezer, Fridge, then Pantry), the inner section (crisper, door shelf) in front of the days left, hidden on a phone so the days or the discard advice stay whole; each row a 36 px `Use` button (a popover anchored to it: Use some / Use all) and a `Trash2` icon for Discard (spoiled food: only a red Discard), days left in `tabular-nums`, amber within 3 days), `PreservationInspector` (USDA FoodKeeper by zone, rule-based not AI, move-to buttons, state override, history and re-check) in a sheet from the right that opens when a food is picked (2026-11-22). The whole right column scrolls (an inner list box under fixed KPI cards was tried and felt stuck, 2026-11-22). The studio card has a bar at its foot with three compartments, `01 Freezer`, `02 Fridge` and `03 Pantry` (user decision 2026-11-27: the shelf, crisper and door shelf are all in the fridge; the list still groups by those sections; the pantry, 2026-11-27, is the cabinet over the fridge and picking it moves the camera there), each with its set temperature and item count (no humidity: no such data); picking one filters the list, and the doors and freezer still open on their own click |
| Calendar | 32 / 68 | Pin board | `ExpiryCalendar` |
| Scanner | 32 / 68 | Scanner | `AIScanner` (measurement-style frame: corner ticks, mono coordinates, confidence per box) |
| Recipes | 32 / 68 | Stove | `RecipeWizard` (3 steps, tools and tastes as black/white pill toggles) |

- **Pins (v5):** four numbered badges over the room, `01 Fridge`, `02 Stove`, `03 Pantry`, `04 Calendar` (the Hotspot_* empties of the .blend); a click on the island opens Meals. History: five numbered badges in the studio card: `01 Fridge`, `02 Stove`, `03 Pantry`, `04 Scanner`, `05 Calendar` (2026-11-27). A pin click (or a click on its object) opens that object's tab: Fridge to Inventory, Pantry to Inventory with the pantry compartment picked (the camera flies to the cabinet over the fridge and its doors swing open), Stove to Recipes, Scanner to Scanner, Calendar (the pin board) to Calendar. The Inventory tab shows no pins (they covered the doors, 2026-11-22): a click on a door or the freezer opens it, and the compartment bar filters the list. On a narrow studio card (portrait aspect) the pins show only their number. The 3D Kitchen tab was dropped 2026-11-22; its Scan History sits under the Scanner.
- **Freshness Score:** mean over all items with Fresh = 100, Use soon = 50, Spoiled = 0, rounded. Zone bars use the same formula per zone. It is an aggregate of classifier states, never a promise of days.
- Interface language is English everywhere, mock data included. Advice strings stay the hard-coded ADVICE table.
- Food-safety rule in the UI: only Fresh items show a day count or a date; Use soon and Spoiled show the ADVICE text. Spoiled items never appear in `Expiring Next` as "Cook now" and never feed a recipe.

## Motion

- **v5:** the panel's content slides in from the side of the new tab (x 32, 0.32 s); the panel width changes in one step and the room's lens shift follows it, damped per frame (no canvas resize); the camera flies to the station in 1.1 s `power2.inOut` (0.9 s between Home angles). Opening: the camera starts high and to the right (`INTRO_POS`) and settles into Front in 2.2 s `power3.out`; the bars drop in, the panes pop up; the pins land after 1.8 s. v4 history: **Horizontal spatial slide:** on a tab change the new right-side content enters from `x: 32 * direction` (direction = sign of the tab index change) with `autoAlpha 0 -> 1`, 0.32 s `power3.out`, its cards staggered 40 ms. The studio card takes the tab's split in one step (no width tween since 2026-11-21: resizing the WebGL canvas every frame was the tab-switch jank) while the camera flies to the tab's view in 1.0 s `power2.inOut`. The canvas is not remounted.
- **View angle:** Front / 3/4 / Top fly the camera in 0.9 s `power2.inOut`; the pressed segment turns ink at once (160 ms colour).
- **Split:** the studio column's `flex-basis` changes in one step, so the WebGL canvas resizes once; the camera zoom is damped per frame to follow the card's aspect. The 3D canvas renders on demand (`frameloop="demand"`): every tween that moves the scene calls `invalidate()`.
- **Ticks:** segmented bars fill tick by tick (stagger 12 ms) when they enter; the score counts up from 0 on first load and from the old value after an edit.
- **Fridge:** the door of the chosen compartment opens by itself and shuts when the tab is left; doors, drawers and baskets also open on a tap; a lamp comes on inside.
- **Scanner:** the particle analysis effect (`ScanParticles`) stays as built: grains in each object's silhouette, then boxes lock on with a small `back.out`.
- **Opening:** the camera starts high (`INTRO_POS`) and settles into 3/4 in 2.4 s `power3.out`; the top bar, then the cards fade up 12 px with a 60 ms stagger; pins land one by one. If the model never loads, the UI still appears after 4 s.
- **Shopping cart (2026-11-27):** its own sheet from the right (like Notifications), opened by a cart icon with the count to buy (rail on desktop, top bar on a phone); no longer a switch inside Inventory. The list is shared by the household: the same food added twice is one row with the amounts summed (g/kg, ml/l convert), its adders' initials shown once more than one person uses it. Rows are grouped by aisle (food category, dashed header with a count): a round tick (marks it bought only), the food icon, name, zone, a −/+ amount with its unit, remove. Bought rows sit in a Bought box at the foot with one black `Scan into the fridge` button; a stored scan takes the same names off the list. On top, `Ideas for you`: the user's own AI ideas as a horizontal strip of cards (icon, name, aisle, one-line reason without figures, −/+ amount, black + to add, × to drop); the `Ideas from AI` button asks once a day and hides after. A share icon in the sheet head opens `Receipt to send` in place of the cart (2026-11-27): a supermarket-style receipt drawn on a canvas on the device (app name, date and time, aisles, an empty tick box, a dotted leader and the amount per food, who wants it once more than one person adds, the note, the total; torn edges), the foods still to buy with a tick each (all picked at first), a note field, then `Share` (Web Share with the PNG, only where the browser can share files) and `Save picture`. The Scan button hides on this page.
- **Whose (2026-11-27):** in a shared kitchen only (two people or more, `useShared()`), a food shows who put it in as a small initials disc (`Who.tsx`: one pale fill per person, the full name for screen readers): beside the name in the list, `<name> put it in · <date>` in the Inspector, the name on each history line (states set, some used, some thrown away), a `Mine` filter after the status filters, and a `By person` block in the waste report (counts only, never a score or a rank). Joining a kitchen (Settings): only someone alone in their own kitchen; a member leaves first, an owner with members can neither join nor leave, and the join box is replaced by a line saying why. The rail has no gear: the avatar opens Settings.
- **Notes (toasts, 2026-11-27):** one place for the whole app, top right, stacked newest first (at most 4), in a `popover="manual"` region (`Toaster.tsx`, `lib/toast.ts`). Each note: an icon or the member's initials disc, the text, a × button, and a 3 px bar at its foot that runs out in 5 s from the moment that note appeared (the bar is the clock: pointer or focus on the note pauses it, and so does the page being off screen, e.g. another window over it, then it goes on from where it was). They say: your own writes (signed in, stocked, used, thrown away, scan saved, added to / bought in the cart, meal saved, settings saved, kitchen joined or left), others' changes in the kitchen (live, `KitchenSync.tsx` over `GET /households/me/events`), AI jobs done (scan ready to review, meal read, cart ideas) and failed writes in red. Successes and errors come from one response interceptor (`lib/notices.ts`); screens that show a failure in place (meal photo, recipes, the assistant, the scan) do not repeat it. Notes show over an open sheet too (user decision 2026-11-27, against the guide's advice to hold them): each new note reopens the popover so it sits on top of the top layer; while a sheet is open the rest of the page is inert, so a note's × cannot be pressed there and clicks fall through to the sheet, and it just runs out in 5 s. Since 2026-12-08 a note may carry one button (`action`) and may hold back a write until it goes (`onGone`: time ran out, x, pushed out by newer notes, or the page is left): "Undo" on the clear-out note; "Buy again" on "Used X" / "Threw away X" once nothing of X is left. The cart badge counts the food its sheet offers to buy again (at most 6) on top of the open list items. The assistant shows three one-tap questions picked from: food to use soon, spoiled food, kcal left today against the user's target, the open tab (Cook, Calendar), then the general ones.
- **Lists:** a used-up, thrown-away or deleted row slides right and fades, then the rows below close the gap with a spring; a bought shopping item slides down into Bought; new rows pop in. A new day or month slides its rows in from the side you moved to; the waste report's bars grow from zero.
- **Scanner (2026-11-26):** while the backend works a light line sweeps down the photo; when the result lands every box locks on one after another (`back.out`), holds 0.9 s and clears; the review rows pop in from the right; a tapped row's boxes spring onto the photo.
- **Loading (2026-11-26):** no "Loading…" text. Placeholders take the real layout (`Skeleton.tsx`): the whole app while it starts (`ShellSkeleton`), food / shopping / notification / meal rows (`RowsSkeleton`), scan thumbnails and the waste report. A soft light sweeps across the blocks as a wave (90 ms apart); a placeholder fades in only after 200 ms, so a fast answer never flashes it. Where the 3D kitchen is still loading, a line drawing of the fridge draws itself. Under reduced motion the blocks stay still. Since 2026-12-08 a small blurred still of the room (`public/models/kitchen_poster.webp`, a Home screenshot without the UI, 480 px, blurred) lies under the 3D canvas, so the glass panes have something to frost while the room loads (on the flat canvas they read as plain white); the drawn room covers it.
- **404 (2026-11-26):** the missing page is a food gone off: a Spoiled liquid card (score 0), the Doto 404 drops in digit by digit and the last 4 sags; one action, back to the fridge.
- Every tween goes through `motionDuration()`, so `prefers-reduced-motion` jumps to the end state.

## UX laws

- **Fitts:** every tab, pin and icon button is at least 44 x 44 px (row actions in a list: 36 px, beside a 44 px row); the primary action of a view sits at the bottom right of its card.
- **Kitchen assistant:** opened from the rail (desktop: under Settings, 44 px, a tooltip on hover or focus) or from the phone header beside the bell. No floating button: it covered the end of every list (2026-11-22).
- **Hick / Miller:** a card offers 3-5 choices (pins 5, view angles 3, quick actions 3, zones 3). Lists longer than about 7 items are chunked by zone with a header and count.
- **Doherty:** the UI answers within 300 ms; only the camera and split travel longer, and the content has already landed by then.
