# frontend/src/lib

## Overview
Helpers without a screen of their own: the signed-in flag, language, theme, motion, short notes after a write, photo checks, the week-menu and calendar rules, PWA install, screen-size hooks, and the glass effect. Tests sit beside the code, including `deploy.test.ts`, which checks the repository's deploy files.

## Interface
- `isSignedIn()`, `setSignedIn(on)`, `useSignedIn()`: a non-secret flag that this browser is signed in; `undefined` means not known yet. `errorText(e)` turns a failed API call into one readable message. [auth.ts:useSignedIn] [auth.ts:errorText]
- `LOCALES`, `Locale`, `currentLocale()`, `setLocale(locale)`, `useLocale()`, `I18nProvider({ children })`: the app language (`en`, `vi`). [i18n.tsx:I18nProvider]
- `useLabels()` returns the translated names of states, advice, zones, tabs, 3D parts, categories and sections; `useWindowText()` translates a FoodKeeper storage time. [i18n.tsx:useLabels] [i18n.tsx:useWindowText]
- `Theme`, `THEMES`, `currentTheme()`, `isDark()`, `applyTheme()`, `setTheme(theme)`, `useTheme()`, `useDark()`: system, light or dark mode. `THEME_KEY` and `THEME_SCRIPT` are the storage key and the script that runs before the first paint. [theme.ts:setTheme] [themeScript.ts:THEME_SCRIPT]
- `motionDuration(seconds)`, `POP`, `popIn(targets, vars, from)`, `useListMotion(scope, key)`, `leave(el, action)`, and the shared `gsap`, `Flip`, `useGSAP`. [motion.ts:motionDuration] [motion.ts:useListMotion] [motion.ts:leave]
- `Toast`, `useToasts`, `toast(t)`: the list of short notes; a note may carry one action button and a held-back write. [toast.ts:toast]
- `successNotice(method, path, body, data)`, `errorNotice(path)`, `quietly(run)`: which note an API write shows. [notices.ts:successNotice] [notices.ts:quietly]
- `PHOTO_TYPES`, `preparePhoto(file)`: checks and shrinks a photo before upload, or returns `"type"` or `"size"` when it is refused. [image.ts:preparePhoto]
- Week menu, days and places: `Slot`, `SLOTS`, `dayDate`, `weekOf`, `mealAt`, `isOpen`, `freeMeals`, `mealForFood`. [plan.ts:mealForFood]
- Week menu, dishes and shopping: `isNote`, `needed`, `missing`, `canCook`, `shoppingOf`, `notInCart`, `mealsByFood`, `stepOf`. [plan.ts:shoppingOf]
- `planAhead()` is the query for the menu from yesterday to six days ahead; `useCalendar(days)` loads the calendar of every month touched. [plan.ts:planAhead] [plan.ts:useCalendar]
- `isIos()`, `standalone()`, `useInstallWay()`, `installApp()`, `openedAt()`, `watchVersion(current)`: PWA install, icon shortcuts and the new-version note. [pwa.ts:useInstallWay] [pwa.ts:watchVersion]
- `useSwipe(can, turn)` returns the ref that lets an element turn its calendar page with a swipe or a sideways trackpad scroll. [useSwipe.ts:useSwipe]
- `useIsMobile()`, `useIsShort()`, `useIsSmall()`: the bottom-sheet layout, a phone held sideways, and any screen below 1024 px. [useIsMobile.ts:useIsMobile]
- `activityLines(events)` groups the kitchen's event feed into lines (`ActivityLine`). [activity.ts:activityLines]
- `LiquidGlass()` gives glass panes real refraction, and `glassMoving(hold)` tells it that something moves. [LiquidGlass.tsx:LiquidGlass] [LiquidGlass.tsx:glassMoving]
- [api](./api/EGM.md): settings of the generated API client.

## Invariants
- The session is an httpOnly cookie no script can read: localStorage may hold only the signed-in flag, never a token. [auth.ts:setSignedIn]
- Advice is a fixed text per freshness state and is only translated here, never generated (food-safety rule 1). [i18n.tsx:useLabels]
- A food to use soon has no date and may be given a meal today only (food-safety rule 1). [plan.ts:mealForFood]
- A dish can be marked cooked only if it is not cooked yet, is not a note, and is for today or yesterday, as in the backend. [plan.ts:canCook]
- Today's meals close at 10, 14 and 24 o'clock (breakfast, lunch, dinner), as in the backend. [plan.ts:OVER]
- Days are read at local noon, because a bare date is parsed as UTC and can slip to another weekday; weeks start on Monday. [plan.ts:dayDate] [plan.ts:weekOf]
- Photo limits mirror the backend: JPEG, PNG or WebP; above 2 MB a photo is redrawn at no more than 1920 px a side; the result is refused above 10 MB. [image.ts:preparePhoto]
- Every tween takes its length from `motionDuration`, which is 0 when the user asks for reduced motion. [motion.ts:motionDuration]
- For `useListMotion`, rows need `data-flip` ids, the scope must be their `relative` parent, and `key` must name the data, not the filter. [motion.ts:useListMotion]
- `useSwipe` takes touch and pen only (a mouse keeps the arrows), turns only where `can(dir)` allows, swallows the click that ends a swipe, and turns once per trackpad gesture, ignoring its momentum. [useSwipe.ts:useSwipe]
- If the action given to `leave` fails, the row comes back and the error is thrown again. [motion.ts:leave]
- A new write endpoint needs its own rule in `successNotice`, or it stays silent. Paths in `QUIET` and `OWN_ERROR` show their result on their own screen. [notices.ts:QUIET] [notices.ts:OWN_ERROR]
- At most 4 notes show, and the same note within 2 s is dropped, but a note with `onGone` is never dropped: its held-back write must run whenever it leaves without its button pressed. [toast.ts:MAX] [toast.ts:onGone]
- `THEME_SCRIPT` follows the same rules as `applyTheme` and stays in its own file, so the server layout can import it without client hooks. [themeScript.ts:THEME_SCRIPT]
- `SHORT` must equal the `short` variant in `src/app/globals.css`; the size hooks return false on the server. [useIsMobile.ts:SHORT]
- The install prompt is caught as the module loads, because Chrome fires it once, often before React draws, and it works once. [pwa.ts:installApp]
- Big glass panes bend only at rest, refraction runs only when the user agent contains `Chrome/`, and panes inside a dialog are skipped. [LiquidGlass.tsx:glassMoving] [LiquidGlass.tsx:skip]
- Event lines join only for the same kind and person within 10 minutes, and the input must be newest first. [activity.ts:TOGETHER]
- Storage reads and writes are wrapped in try/catch, so private mode falls back instead of crashing. [auth.ts:isSignedIn] [i18n.tsx:currentLocale] [theme.ts:currentTheme]

## Side Effects
- localStorage: `sfg.signedIn` (written or removed), `sfg.token` (old key, removed) and `sfg.chat` (removed at sign-out). [auth.ts:setSignedIn]
- localStorage: `sfg.locale` and `sfg.theme`. [i18n.tsx:setLocale] [theme.ts:setTheme]
- Signing out in one tab signs out the others, through the window `storage` event. [auth.ts:subscribe]
- Sets the page's `lang` and leaves the language in CacheStorage `sfg-prefs` for the service worker. [i18n.tsx:I18nProvider]
- Toggles the `dark` class, the colour scheme and the `theme-color` tag. [theme.ts:applyTheme]
- Reads GET /cook/plan and GET /advisory/calendar through the generated client. [plan.ts:planAhead] [plan.ts:useCalendar]
- The "buy again" button on a note adds the food to the shopping list. [notices.ts:shoppingAddItem]
- Asks `/version` every 30 minutes and when the page becomes visible, and shows one lasting note when it differs. [pwa.ts:watchVersion]
- Adds window listeners on import: `beforeinstallprompt`, `appinstalled` and `pagehide` (which sends the writes still held back by notes). [pwa.ts:beforeinstallprompt] [toast.ts:pagehide]
- Registers GSAP's plugins on import. [motion.ts:registerPlugin]
- Watches the page for glass panes with observers and writes their `backdropFilter`. [LiquidGlass.tsx:LiquidGlass]
- Redraws photos through a canvas in the browser when they are too big. [image.ts:preparePhoto]

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
