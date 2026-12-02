---
version: 4.3-bento-mesh-glass
name: SFG-Bento-3D-Studio-Mesh
description: Bento dashboard for Smart Food Guardian on a flat warm light-grey canvas (#F3F3F1, no colour blobs since 2026-11-22), after the user's health-dashboard reference (2026-11-19). White soft-lift cards; a few vivid mesh-gradient cards with frosted rims (green-peach score, orange use-soon, pink scan); a dot-matrix hero figure; lime count chips; the chosen tab a lifted white pill on a grey track. The baked-light 3D kitchen sits in one white studio card with a pale peach-green wash and numbered pin badges.

colors:
  # Surfaces
  canvas: "#F3F3F1"            # Page background, html fallback, theme-color. Warm light grey under the drifting colour fields (2026-11-27)
  surface-card: "rgba(255, 255, 255, 0.70)"   # Every card: white glass, white/70 rim, inner top highlight. No backdrop blur (2026-11-21: re-blurring on every slide and scroll was the jank); cards inside a <dialog> are 0.97 opaque
  tile: "rgba(16, 16, 20, 0.04)"   # Rows and tiles inside a card (translucent, reads on any glass)
  pill: "rgba(16, 16, 20, 0.07)"   # Badges, hover step, input fill
  backdrop: "none: the canvas is flat (2026-11-22, the user removed the pink and purple blobs)"
  track: "rgba(28, 28, 30, 0.06)"   # Pill nav and segmented-control track (on canvas or on white)
  hairline: "rgba(16, 16, 20, 0.04)"

  # Ink
  ink: "#1C1C1E"               # Headings, values, primary button fill
  body: "#616166"              # Labels, secondary text. 6.1:1 on white, >= 4.9:1 on the tinted glass (measured 2026-11-27)
  muted: "#8E8E93"             # Placeholders, disabled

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

  # 3D scene palette (baked in frontend/scripts/build_kitchen_scene_v3.py, not used by the HTML layer).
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
  sans: "Plus Jakarta Sans (next/font, --font-jakarta, latin + vietnamese, variable 200-800)"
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

layout:
  rail: 56px                   # Left icon rail (desktop >= 1024)
  gutter: 16px                 # Between cards and around the page
  topbar: 56px
  split:                       # 3D studio card share of the content row, per tab (desktop)
    overview: 60%                # the kitchen is the hero of Home (2026-11-21)
    kitchen: 64%
    inventory: 42%
    calendar: 32%
    scanner: 32%
    recipes: 32%

components:
  card:                        # @utility card in globals.css
    background: "{colors.surface-card}"
    border: "1px solid {colors.hairline}"
    rounded: "{rounded.card}"
  pill-nav:                    # Top tabs: a grey track, p-1, the active tab a lifted white pill
    track: "{colors.track}"
    tab: { minHeight: 40px, padding: "0 16px", rounded: pill, size: 14px, weight: 500 }
    active: { background: "#FFFFFF", color: ink, shadow: "{shadows.lift}" }
  left-rail:                   # 56 px, transparent on canvas; logo mark, then tool icons, avatar at the bottom
    icon: { size: 20px, strokeWidth: 1.5, hit: 44px, rounded: pill }
  studio-card:                 # The 3D viewport: card + studio-glow, the WebGL canvas transparent on top
    rounded: "{rounded.card}"
  pin-badge:                   # Numbered 3D anchor: [01] Fridge pill, a 1px leader line, a 6px dot on the object
    idle: { background: "#FFFFFF", color: ink, number: "ink circle, white digits" }
    active: { background: "{colors.ink}", color: "#FFFFFF", number: "white circle, ink digits" }
    leader: "1px solid rgb(17 17 17 / 0.35), 28px"
  segmented-bar:               # Freshness per zone: 24 ticks 3x14 px, 2 px gap, tabular % on the right
    filled: "status colour by band (>= 70 fresh, 40-69 semi, < 40 rotten)"
    empty: "rgb(17 17 17 / 0.08)"
  segmented-control:           # View angle (Front / 3/4 / Top), fridge doors, zone filters: same as pill-nav, 36 px
  score-card:                  # Mesh by band: >= 70 mesh-fresh "On track", 40-69 mesh-ripe "Use soon first", < 40 mesh-spoil "Check your fridge"
    top: "title (ink) + lime item-count chip"
    middle: "dot-matrix figure + /100 (white, 24 px+), white status pill with ink text"
    bottom: "white ticks + three counts (white, on the deep band)"
  scan-tile: "mesh-scan, label top left in ink, white concentric rings (96/64/36 px) and the scan icon on the hot spot"
  action-tiles: "Quick Actions: scan = mesh-scan; recipe = tint-peach, calendar = tint-sky, inventory = tint-mint (pale radials, ink text, sheen)"
  scan-button: "phone tab bar: 56 px circle beside the pill, the Spoiled liquid (LiquidBackdrop score 0) under a white icon, a glass catch-light and rim over it, neutral shadow; no ring when Scan is the open tab (an ink ring looked heavy, 2026-11-27)"
  button-primary: { background: "{colors.btn-black}", color: "#FFFFFF", rounded: pill, minHeight: 44px, weight: 500 }
  button-secondary: { background: "{colors.pill}", color: ink, rounded: pill, minHeight: 44px }
  status-badge: { background: "{colors.pill}", dot: "status colour, 8px", text: ink, rounded: pill }
  field: { background: "{colors.pill}", rounded: 12px, minHeight: 44px, border: none }
---

## Rules

1. **Liquid glass over drifting colour, a few vivid meshes** (user decision 2026-11-27, reverses the flat page of 2026-11-22). Behind the page, one fixed layer of pale fields of green, orange and lime (`body::before`; no pink: it tinted the lower cards) drifts over 40 s (transform only; still under reduced motion); every surface is a liquid glass card (white 42% with a light catch at the top left, bright top rim, faint bottom rim, soft inner glow; still no backdrop blur on cards, since 2026-11-21, for performance: the colour behind is soft already; sheets and panels in a `<dialog>` are near-opaque). Strong colour lives in the mesh cards (score card, scan tile), the pale action tints, the lime chips, the status dots and ticks, and the 3D scene. Mesh and tint surfaces carry the `sheen` (a white wash over their top). The phone tab bar is glass too. **Real refraction** (user decision 2026-12-01, the whole app): every `card` and `glass` surface bends the backdrop in a band at its rim; the small `glass` bars also get a light colour split and a 4 px blur, the cards bend once without them (2026-12-02: the split on the big cards took the page to ~20 fps whenever anything moved) (`LiquidGlass` in `src/lib/LiquidGlass.tsx`, mounted once in Providers: it finds the panes as they mount and draws one displacement map per pane size). Not on cards inside a `<dialog>` (sheets stay solid so the page behind never shows through their text) nor on the mesh cards (opaque). Chromium only (Chrome, Edge, Android); Safari and Firefox keep the `glass` blur and clear cards. The chosen tab of the desktop tab bar and the chosen 3D view angle are ink pills with white text (2026-12-01).
2. **Dot-matrix hero, light figures elsewhere.** Only the Freshness Score and the Fridge health score (64 px, 2026-11-26) use Doto. Other figures are Plus Jakarta Sans Light 32-44 px with `tabular-nums`. Labels are 12-13 px medium in `body`. Weight 500 is the heaviest text.
3. **One primary action per view, black pill.** `btn-black` with white text, `rounded-full`. Secondary actions are `pill` grey; Suggest a recipe in Use first is a black pill too (user decision 2026-11-27, was sage). The chosen tab or segment is a lifted white pill on the grey track, never black. The scan action is the pink mesh on the Overview tile and the liquid phone tab-bar button; inside a card (Scan more in the fridge list) it is the black pill (2026-11-22).
4. **Text on a mesh follows its bands.** Ink only on the light top band; white figures (24 px+) only on the saturated middle band (3:1+); white small text only on the deep bottom band (4.5:1+). Chips on a mesh are solid (lime, or white with ink text). On mesh-scan the label is ink on the pale corner and the rings and icon are decoration.
5. **Status by dot or tick.** Freshness shows as an 8 px dot plus ink text in a `pill` badge, or as segmented ticks. Status text on white uses the `-ink` step. Advice text stays the hard-coded ADVICE table (food-safety rule).
6. **Icons:** lucide-react, `strokeWidth={1.5}` everywhere (line-art, matched to the light numerals), 18-20 px, ink or muted, decorative icons `aria-hidden`.
7. **Targets:** every control at least 44 px tall (tabs 40 px inside a 48 px track count as the track); focus ring `2px solid ink`, 2 px offset, following the control's corners (in `@layer base`, so a utility can turn it off). A field built as a pill with a bare input or a select laid over it (search, the scan row's name and pills, the meal grams) carries `focus-ring`: the ring goes round the whole pill and the bare control draws none (2026-11-27: a hard rectangle round the text box). Outlined rows inside scrolling lists use `ring-inset`, or the list cuts the ring at its sides. Pickers (2026-11-27): every `<select>` is `appearance: base-select`, its list a white glass panel (16 px radius, soft shadow, 40 px options, hover step, the chosen one semibold on a tint with a tick) that fades and drops 4 px in; the trigger's arrow is the lucide chevron and turns when open. Firefox keeps the native picker. The date picker cannot be restyled: `accent-color: ink` colours its chosen day.
8. **Motion:** GSAP via `useGSAP` + `contextSafe`. Livelier since 2026-11-26 (user decision): entrances pop with `POP` (`back.out(1.6)`, `src/lib/motion.ts`) in 0.45-0.6 s, staggered 40-60 ms; figures count up with `power3.out` (never an overshoot on a number); travel (camera, split) `power2.inOut`. Shared helpers: `popIn`, `useListMotion` (rows slide to their new place, new rows pop in), `leave` (a removed row slides out before the request), `Count`, `PillMark` (the chosen segment's pill slides between segments: a CSS `translate` transition, 0.5 s ease-out, no overshoot, since 2026-11-27, because the GSAP tween ran on the main thread and stuttered while React rendered the new tab). CSS transitions name their properties and share `cubic-bezier(0.22, 1, 0.36, 1)` at 160 ms. Hover is a surface step; small cards (`lift`) rise 4 px with a spring; press `scale(0.97)`. Everything collapses to 0 under `prefers-reduced-motion`, and endless loops never start there.
9. **Spacing:** 4 px grid, 16 px gutter, cards `p-5` (20) for content, `p-2` when they hold tiles. Concentric radius: `R_outer = R_inner + padding` (24 card, 16 tiles in `p-2`, 12 in `p-3`).
10. **Borders:** alpha only (`border-ink/6`, `divide-ink/8`), never a solid grey.
11. **Masked edges.** Every vertical scroll area (`overflow-y-auto`) fades its top and bottom 24 px instead of cutting rows: the `masked-edges` utility in `globals.css` = `mask-image: linear-gradient(to bottom, transparent 0%, black 24px, black calc(100% - 24px), transparent 100%)` plus `py-4` (padding-block 1rem) so the first and last rows start clear of the fade. It applies wherever the area scrolls: on desktop that is the tab panel body (Inventory food list, Calendar, Scanner, Recipes), the right column, Expiring Next and the Zone Analysis list (`lg:masked-edges`). Phones scroll the page instead, so no mask there. Panels that scroll on every screen size (the notifications popover, the Settings sheet, the waste report) keep their header fixed and mask only the body below it, never the `card` itself (the mask would fade the glass and its rim). No scroll area shows a scrollbar: `masked-edges` sets `scrollbar-width: none`, and the horizontal pill tracks use `scrollbar-none`. A scroll area that must keep its outer alignment cancels the padding with a negative margin (`lg:-my-4` on the right column).

## Layout

Desktop (>= 1024 px), one screen, no page scroll:

```text
+------+---------------------------------------------------------------+
| rail |  Smart Food Guardian    [Overview|Inventory|Calendar|...]     |  topbar 56
|  56  +---------------------------+-----------------------------------+
| logo |                           |                                   |
| bell |   3D STUDIO CARD          |   TAB CONTENT (bento / panel)     |
| gear |   (split % per tab)       |                                   |
|      |                           |                                   |
| user |   [Front | 3/4 | Top]     |                                   |
|      +---------------------------+                                   |
|      |   Consumption chart (Overview only)                          |
+------+---------------------------------------------------------------+
```

- **Left rail (56 px):** logo mark (ink circle, leaf), then Notifications (red dot when something needs attention), Settings (disabled until it exists), and the avatar at the bottom. The rail holds app tools, never tab destinations.
- **Top bar:** wordmark and today's date on the left, the pill nav in the middle. The active tab is `ink` with white text.
- **Content row:** the 3D studio card on the left, the tab content on the right. The split moves per tab (see `layout.split`); the `<Canvas>` is mounted once and never reloads, it only resizes.
- **Phones and tablets (< 1024 px):** see Mobile below. No rail, no pill nav, no split animation.

## Mobile (primary audience)

Most users are on a phone, so below 1024 px the app is a one-column, thumb-first layout:

- **Bottom tab bar** (2026-11-26, floating; liquid glass 2026-11-27): a clear 56 px `glass` pill 12 px off the edges (white 45 %, 14 px backdrop blur with saturation, bright top rim; real refraction since 2026-12-01, see principle 1), `env(safe-area-inset-bottom)` kept, `Home · Fridge · Calendar · Meals · Cook`, icons only (user decision 2026-11-27; each button's name is its `aria-label`), 24 px in `ink/75` (the glass takes the colour of what is under it), Fridge drawn as a fridge (lucide `Refrigerator`, also in the quick actions); the open tab's icon sits in a sliding 56 x 40 white pill (`data-pill`; around a whole 57 px tab it was nearly round); Scan is its own liquid circle to the right, in the thumb zone (DESIGN components.scan-button). Six items in one bar left a raised Scan off centre. The content scrolls on under the glass. The app root clips horizontal overflow (`overflow-x: clip`): a tab sliding in from the right widened the page for a moment and the phone re-fit its viewport, so the fixed bar jumped. The Home preview opens the fridge studio (Inventory) on a tap.
- **Top bar:** wordmark, date and the bell only. The page pads for the notch with `env(safe-area-inset-top)` (`viewport-fit=cover`) and for the tab bar at the bottom.
- **Home:** a 52dvh 3D hero with its pins (2026-11-21), covered by one button (`Open the 3D kitchen`), so a swipe over it scrolls the page instead of orbiting. Then Freshness Score, Expiring Next, Storage Zones, Quick Actions, Consumption, in that order: what needs action first.
- **Inventory:** the 52dvh fridge card (tap a door or the freezer to open it, the compartment bar at its foot) above the studio; a vertical swipe on the card scrolls the page.
- **Feature tabs** (Fridge, Calendar, Scan, Cook): the 3D card is hidden and the canvas stops rendering (`frameloop="never"`); the feature card takes the screen and scrolls with the page.
- **Performance:** on phones the canvas renders at dpr 1 and skips Bloom.
- **3D look and state** (user decision 2026-12-01, `KitchenScene.tsx`): a toy-look shader on every material (a highlight from a fixed key light on enamel, glaze, glass and fruit; a soft rim on the silhouettes; none on walls, floor and flat fronts), a light grade (saturation +0.08, contrast +0.05) and a tilt-shift (desktop 0.12, phone 0.05; only at the three overview angles, off in a close-up). The fridge has a glowing outline in its score band (>= 70 Fresh green, 40-69 Fairly fresh orange, below 40 Spoiled pink) that breathes while something is spoiled (30 fps, never under reduced motion); the pin board glows Fairly fresh orange while food is due today (Fairly fresh, or a date today or past). Hover shows a pointer cursor only: a soft white outline did not show on the cream room.
- **Scan:** the first button is `Take photo` (`capture="environment"` opens the rear camera directly).
- **Lists:** a food row puts name and shelf life on the first line and its controls on a second line below 640 px.

## Tabs

The app is `/` only. Moving between features is moving between tabs; the 3D camera follows.

| Tab | Split | Camera | Right side (src/components/ui/) |
| --- | --- | --- | --- |
| Overview | 42 / 58 | Front, 3/4 or Top (segmented control under the model) | `OverviewBento`: 2x2 bento, `Freshness Score` (mesh by score band, dot-matrix figure), `Expiring Next` (dated list, black `Cook now`), `Storage Zones` (segmented bars for Fridge, Freezer, Pantry), `Quick Actions` (pink mesh Start AI scan tile, Find a recipe, Open calendar, Browse inventory). Under the model: `Consumption` line chart (used vs discarded, 7 days) |
| Inventory | 42 / 58 | The closed fridge (pins only filter) | Fridge Preservation Studio (`src/components/fridge/`, 2026-11-21): `HealthCard` (score over fridge + freezer, mesh by band) and `ExpiringPriority` (black `Cook now`), `InventoryList` (search, filters All / Expiring / AI scanned / Packaged, a Map / List switch with Map first. `FridgeMap` (2026-11-22) draws the fridge flat: its compartments as full-width rows top to bottom (shelf, door bins, crisper, freezer), the pantry below, each zone header picking that compartment like a pin. A tile shows icon, name, a status dot and days left (use soon / spoiled show their advice, never days), and the amount, plus a ⋯ menu Use some / Use all / Discard. The List has the search and, beside it, one `Filters` button (2026-11-27; ink with a lime count while any filter is on) opening a popover box tethered to it (`.use-menu`, light-dismissed) with `Where` (Everywhere · Freezer n · Fridge n, the same state as the bar under the 3D fridge) and `Show` (All · Expiring · AI scanned · Packaged · Mine) as chips, `Reset` and `Done` and is chunked by compartment (Freezer, Fridge, then Pantry), the inner section (crisper, door shelf) in front of the days left, hidden on a phone so the days or the discard advice stay whole; each row a 36 px `Use` button (a popover anchored to it: Use some / Use all) and a `Trash2` icon for Discard (spoiled food: only a red Discard), days left in `tabular-nums`, amber within 3 days), `PreservationInspector` (USDA FoodKeeper by zone, rule-based not AI, move-to buttons, state override, history and re-check) in a sheet from the right that opens when a food is picked (2026-11-22). The whole right column scrolls (an inner list box under fixed KPI cards was tried and felt stuck, 2026-11-22). The studio card has a bar at its foot with three compartments, `01 Freezer`, `02 Fridge` and `03 Pantry` (user decision 2026-11-27: the shelf, crisper and door shelf are all in the fridge; the list still groups by those sections; the pantry, 2026-11-27, is the cabinet over the fridge and picking it moves the camera there), each with its set temperature and item count (no humidity: no such data); picking one filters the list, and the doors and freezer still open on their own click |
| Calendar | 32 / 68 | Pin board | `ExpiryCalendar` |
| Scanner | 32 / 68 | Scanner | `AIScanner` (measurement-style frame: corner ticks, mono coordinates, confidence per box) |
| Recipes | 32 / 68 | Stove | `RecipeWizard` (3 steps, tools and tastes as black/white pill toggles) |

- **Pins:** five numbered badges in the studio card: `01 Fridge`, `02 Stove`, `03 Pantry`, `04 Scanner`, `05 Calendar` (2026-11-27). A pin click (or a click on its object) opens that object's tab: Fridge to Inventory, Pantry to Inventory with the pantry compartment picked (the camera flies to the cabinet over the fridge and its doors swing open), Stove to Recipes, Scanner to Scanner, Calendar (the pin board) to Calendar. The Inventory tab shows no pins (they covered the doors, 2026-11-22): a click on a door or the freezer opens it, and the compartment bar filters the list. On a narrow studio card (portrait aspect) the pins show only their number. The 3D Kitchen tab was dropped 2026-11-22; its Scan History sits under the Scanner.
- **Freshness Score:** mean over all items with Fresh = 100, Use soon = 50, Spoiled = 0, rounded. Zone bars use the same formula per zone. It is an aggregate of classifier states, never a promise of days.
- Interface language is English everywhere, mock data included. Advice strings stay the hard-coded ADVICE table.
- Food-safety rule in the UI: only Fresh items show a day count or a date; Use soon and Spoiled show the ADVICE text. Spoiled items never appear in `Expiring Next` as "Cook now" and never feed a recipe.

## Motion

- **Horizontal spatial slide:** on a tab change the new right-side content enters from `x: 32 * direction` (direction = sign of the tab index change) with `autoAlpha 0 -> 1`, 0.32 s `power3.out`, its cards staggered 40 ms. The studio card takes the tab's split in one step (no width tween since 2026-11-21: resizing the WebGL canvas every frame was the tab-switch jank) while the camera flies to the tab's view in 1.0 s `power2.inOut`. The canvas is not remounted.
- **View angle:** Front / 3/4 / Top fly the camera in 0.9 s `power2.inOut`; the pressed segment turns ink at once (160 ms colour).
- **Split:** the studio column's `flex-basis` changes in one step, so the WebGL canvas resizes once; the camera zoom is damped per frame to follow the card's aspect. The 3D canvas renders on demand (`frameloop="demand"`): every tween that moves the scene calls `invalidate()`.
- **Ticks:** segmented bars fill tick by tick (stagger 12 ms) when they enter; the score counts up from 0 on first load and from the old value after an edit.
- **Fridge:** each door and the freezer drawer opens on its own click in the 3D card or from the Zone Analysis toggles (0.6 s `power3.inOut`); a point light comes on inside.
- **Scanner:** the particle analysis effect (`ScanParticles`) stays as built: grains in each object's silhouette, then boxes lock on with a small `back.out`.
- **Opening:** the camera starts high (`INTRO_POS`) and settles into 3/4 in 2.4 s `power3.out`; the top bar, then the cards fade up 12 px with a 60 ms stagger; pins land one by one. If the model never loads, the UI still appears after 4 s.
- **Shopping cart (2026-11-27):** its own sheet from the right (like Notifications), opened by a cart icon with the count to buy (rail on desktop, top bar on a phone); no longer a switch inside Inventory. The list is shared by the household: the same food added twice is one row with the amounts summed (g/kg, ml/l convert), its adders' initials shown once more than one person uses it. Rows are grouped by aisle (food category, dashed header with a count): a round tick (marks it bought only), the food icon, name, zone, a −/+ amount with its unit, remove. Bought rows sit in a Bought box at the foot with one black `Scan into the fridge` button; a stored scan takes the same names off the list. On top, `Ideas for you`: the user's own AI ideas as a horizontal strip of cards (icon, name, aisle, one-line reason without figures, −/+ amount, black + to add, × to drop); the `Ideas from AI` button asks once a day and hides after. A share icon in the sheet head opens `Receipt to send` in place of the cart (2026-11-27): a supermarket-style receipt drawn on a canvas on the device (app name, date and time, aisles, an empty tick box, a dotted leader and the amount per food, who wants it once more than one person adds, the note, the total; torn edges), the foods still to buy with a tick each (all picked at first), a note field, then `Share` (Web Share with the PNG, only where the browser can share files) and `Save picture`. The Scan button hides on this page.
- **Whose (2026-11-27):** in a shared kitchen only (two people or more, `useShared()`), a food shows who put it in as a small initials disc (`Who.tsx`: one pale fill per person, the full name for screen readers): beside the name in the list, `<name> put it in · <date>` in the Inspector, the name on each history line (states set, some used, some thrown away), a `Mine` filter after the status filters, and a `By person` block in the waste report (counts only, never a score or a rank). Joining a kitchen (Settings): only someone alone in their own kitchen; a member leaves first, an owner with members can neither join nor leave, and the join box is replaced by a line saying why. The rail has no gear: the avatar opens Settings.
- **Notes (toasts, 2026-11-27):** one place for the whole app, top right, stacked newest first (at most 4), in a `popover="manual"` region (`Toaster.tsx`, `lib/toast.ts`). Each note: an icon or the member's initials disc, the text, a × button, and a 3 px bar at its foot that runs out in 5 s from the moment that note appeared (the bar is the clock: pointer or focus on the note pauses it, and so does the page being off screen, e.g. another window over it, then it goes on from where it was). They say: your own writes (signed in, stocked, used, thrown away, scan saved, added to / bought in the cart, meal saved, settings saved, kitchen joined or left), others' changes in the kitchen (live, `KitchenSync.tsx` over `GET /households/me/events`), AI jobs done (scan ready to review, meal read, cart ideas) and failed writes in red. Successes and errors come from one response interceptor (`lib/notices.ts`); screens that show a failure in place (meal photo, recipes, the assistant, the scan) do not repeat it. Notes show over an open sheet too (user decision 2026-11-27, against the guide's advice to hold them): each new note reopens the popover so it sits on top of the top layer; while a sheet is open the rest of the page is inert, so a note's × cannot be pressed there and clicks fall through to the sheet, and it just runs out in 5 s.
- **Lists:** a used-up, thrown-away or deleted row slides right and fades, then the rows below close the gap with a spring; a bought shopping item slides down into Bought; new rows pop in. A new day or month slides its rows in from the side you moved to; the waste report's bars grow from zero.
- **Scanner (2026-11-26):** while the backend works a light line sweeps down the photo; when the result lands every box locks on one after another (`back.out`), holds 0.9 s and clears; the review rows pop in from the right; a tapped row's boxes spring onto the photo.
- **Loading (2026-11-26):** no "Loading…" text. Placeholders take the real layout (`Skeleton.tsx`): the whole app while it starts (`ShellSkeleton`), food / shopping / notification / meal rows (`RowsSkeleton`), scan thumbnails and the waste report. A soft light sweeps across the blocks as a wave (90 ms apart); a placeholder fades in only after 200 ms, so a fast answer never flashes it. Where the 3D kitchen is still loading, a line drawing of the fridge draws itself. Under reduced motion the blocks stay still.
- **404 (2026-11-26):** the missing page is a food gone off: a Spoiled liquid card (score 0), the Doto 404 drops in digit by digit and the last 4 sags; one action, back to the fridge.
- Every tween goes through `motionDuration()`, so `prefers-reduced-motion` jumps to the end state.

## UX laws

- **Fitts:** every tab, pin and icon button is at least 44 x 44 px (row actions in a list: 36 px, beside a 44 px row); the primary action of a view sits at the bottom right of its card.
- **Kitchen assistant:** opened from the rail (desktop: under Settings, 44 px, a tooltip on hover or focus) or from the phone header beside the bell. No floating button: it covered the end of every list (2026-11-22).
- **Hick / Miller:** a card offers 3-5 choices (pins 5, view angles 3, quick actions 3, zones 3). Lists longer than about 7 items are chunked by zone with a header and count.
- **Doherty:** the UI answers within 300 ms; only the camera and split travel longer, and the content has already landed by then.
