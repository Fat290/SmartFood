# frontend/src/components/ui

## Overview
The interface over the 3D kitchen. `AppShell` is the single screen: navigation, one panel per tab, and the sheets (dialogs) opened from its tool bar. Each tab or sheet is a file here; small shared pieces (`Skeleton`, `PillMark`, `Who`, `Count`) sit beside them. The Fridge tab is in `../fridge`.

Server data comes from TanStack Query with the generated client. Shared food data and actions come from `useFoodStore`; what is open comes from `useSceneStore`.

## Interface

Shell and entry:
- `AppShell()` is the whole app screen. [AppShell.tsx:AppShell]
- `AuthGate({ children })` shows the children when signed in, the sign-in screen when signed out, and a skeleton while that is unknown. [SignIn.tsx:AuthGate]
- `Toaster()` draws the notes of `useToasts`, inside the topmost modal dialog while one is open (the rest of the page is inert); `Tour()` is the three-step first-run guide, started only once `me.onboarded` is true; `Onboarding()` asks a new account its allergies, body, eating and kitchen (each step saved on Next, nothing on Skip) and is opened again from Settings > Cooking (`setOnboarding(true)`). [Toaster.tsx:Toaster] [Toaster.tsx:topModal] [Tour.tsx:Tour] [Onboarding.tsx:Onboarding]
- `KitchenSync()` draws nothing and keeps the app live from the household's event stream. [KitchenSync.tsx:KitchenSync]
- `NotFound()` and `Privacy()` are the 404 page and the privacy policy. [NotFound.tsx:NotFound] [Privacy.tsx:Privacy]

Tabs:
- `HomePanel()` is the Home tab; `PRIMARY` is the class list of its black button. [HomePanel.tsx:HomePanel] [HomePanel.tsx:PRIMARY]
- `AIScanner({ aside })` (Shopping) uploads a photo, polls the analysis, and saves the foods the user confirmed, with no freshness state; "Type items in, no photo" opens the same list empty (rows typed before a photo stay and are stored with the scan), a typed row's name offers chips from `GET /vision/foods` (catalogue, Vietnamese names, FoodKeeper titles) that fill zone, date, unit and category, and the list is saved by `POST /vision/by-hand`; `FreshnessCheck()` (Freshness) has two sub-tabs: Fruit and veg shows the model's food name (or Other, not judged) and verdict on the photo's middle square (a tap moves it; a dragged corner changes both sides, the middle of an edge one, + / - both; it is judged again) and stores nothing; Meat does the same with the meat model (a fish is Other; a note says it learned from raw beef, chicken and mutton, no pork), switching group drops the photo; `ScanHistory()` lists the last three scans. The barcode tab was removed on 2026-12-15 (user). [AIScanner.tsx:AIScanner] [FreshnessCheck.tsx:FreshnessCheck] [ScanHistory.tsx:ScanHistory]
- `ScanParticles({ src, boxes, minDuration, onDone })` is the animation over the photo, with its box type `ParticleBox`. [ScanParticles.tsx:ScanParticles] [ScanParticles.tsx:ParticleBox]
- `ExpiryCalendar()` is the month calendar of food due, used and thrown away. [ExpiryCalendar.tsx:ExpiryCalendar]
- `MealLog({ day, onDay })` is one day of the Meals tab, with the date helpers `isoDay` and `shiftDay`; `MealJourney({ onPick })` is its month view. [MealLog.tsx:MealLog] [MealLog.tsx:isoDay] [MealLog.tsx:shiftDay] [MealJourney.tsx:MealJourney]
- `CookIdeas()` is the Cook tab's "today" view: tools, taste, dishes, then one dish. [CookIdeas.tsx:CookIdeas]
- `WeekMenu({ lead })` is the kitchen's week menu; `DueFood({ name, soon, planned })` is one food that reaches its date. [WeekMenu.tsx:WeekMenu] [WeekMenu.tsx:DueFood]
- `WeekPanes({ plan, days, at })` draws the pane open over the week menu; `PlaceDish({ dish, servings, at, onClose, onPlaced })` puts a dish on a meal; `useWhen()`, `statusOf(meal, today)`, `BTN`, `DARK` and `LIGHT` are shared helpers. [WeekPanes.tsx:WeekPanes] [WeekPanes.tsx:PlaceDish] [WeekPanes.tsx:statusOf]

Sheets, all controlled by the caller:
- `ShoppingSheet({ open, onClose })` is the shared cart (the file is `ShoppingList.tsx`); `ShoppingReceipt({ items, showWho })` draws it as a picture. [ShoppingList.tsx:ShoppingSheet] [ShoppingReceipt.tsx:ShoppingReceipt]
- `NotificationsSheet({ open, onClose })` lists the reminders. [NotificationsSheet.tsx:NotificationsSheet]
- `KitchenSheet({ open, onClose })` is the shared kitchen: members, invite code, activity. [KitchenSheet.tsx:KitchenSheet]
- `SettingsSheet({ open, onClose })` has the groups profile, cooking, notifications and report. The profile group is built from `ProfileCard({ me })`, `Password({ me })`, `GoogleLink({ me })`, `Devices()` and `Body()`. [SettingsSheet.tsx:SettingsSheet] [Profile.tsx:ProfileCard] [Profile.tsx:Password] [Profile.tsx:GoogleLink] [Profile.tsx:Devices] [Profile.tsx:Body]
- `WasteReport({ open, onClose })` is the monthly waste report with a CSV download. [WasteReport.tsx:WasteReport]
- `KitchenAssistant({ open, onOpenChange })` is the chat. [KitchenAssistant.tsx:KitchenAssistant]
- `ReplyText({ text })` lays a reply out from the model's plain text (user decision 2026-12-20, no Markdown): "- " lines a bulleted list, "1. " lines numbered steps, a line ending in ":" a small heading; the [n] and "Source [n]" markers are dropped. [KitchenAssistant.tsx:ReplyText] [KitchenAssistant.tsx:blocksOf]

Pieces used by several screens:
- `EntryCheck({ item })` shows a food's history and lets the user check it again with the freshness model when it knows that food (`foodKeyOf`), suggesting a state only when the model names the same food; a food it does not know gets no photo button. [EntryCheck.tsx:EntryCheck] [FreshnessCheck.tsx:foodKeyOf]
- `FRESH_DOT`, `foodIcon(item)` and `useShelfLife()` give a food's dot, icon and shelf-life text. [FridgeInventory.tsx:useShelfLife] [FridgeInventory.tsx:foodIcon]
- `CardHead`, `StatusPill`, `Ticks`, `BANDS`, `LiquidBackdrop` and `ConsumptionChart()`. [OverviewBento.tsx:CardHead] [OverviewBento.tsx:BANDS] [OverviewBento.tsx:ConsumptionChart]
- `Bone`, `RowsSkeleton`, `FridgeSketch` and `ShellSkeleton` are the loading placeholders. [Skeleton.tsx:Bone] [Skeleton.tsx:ShellSkeleton]
- `PillMark({ active, look })` slides to the chosen segment; `Count({ value, decimals, className })` is a counting number; `Who({ name, photo, size })`, `Photo({ url })`, `initials(name)` and `useShared()` show people. [PillMark.tsx:PillMark] [Count.tsx:Count] [Who.tsx:Who] [Who.tsx:useShared]
- `InstallApp()`, `InstallCard()`, `PushToggle()`, `LanguageSwitch()` and `DeleteAccount()` are the settings' controls. [InstallApp.tsx:InstallApp] [InstallApp.tsx:InstallCard] [PushToggle.tsx:PushToggle] [LanguageSwitch.tsx:LanguageSwitch] [DeleteAccount.tsx:DeleteAccount]
- `Field(...)` is a labelled input with its message under it, and `useFieldErrors(form, wording)` checks a form's inputs; `NEW_PASSWORD` is the rule for a new one. [Field.tsx:Field] [Field.tsx:useFieldErrors] [Field.tsx:NEW_PASSWORD]

## Invariants

Food safety and confirmation by the user:
- A detection starts ticked only when the backend does not ask for confirmation, and nothing is saved while a row is unconfirmed or unnamed. The guard is in the disabled button, not in `save()`. [AIScanner.tsx:fromItem] [AIScanner.tsx:blocked]
- The shopping scan saves every row unchecked (`freshness: null`) with its best-before date; a state is set later by the user. [AIScanner.tsx:save]
- Semi-Fresh and Rotten food shows its fixed advice, never a day count. [FridgeInventory.tsx:useShelfLife] [ExpiryCalendar.tsx:ExpiryCalendar]
- Rotten food offers only discard: in the calendar, in the reminders, and it is left out of the week menu's due foods. [ExpiryCalendar.tsx:Day] [NotificationsSheet.tsx:NoteCard] [WeekMenu.tsx:dueOn]
- Advice lines in reminders, Home tasks and the chat's spoiled-food notice are the app's own texts, never the model's words. [NotificationsSheet.tsx:NoteCard] [HomePanel.tsx:useTasks] [KitchenAssistant.tsx:Reply]
- A photo used for a re-check only suggests a state; the user taps the state to save. Under 0.7 the model gives no state and the result says "Unclear" (rule 4.1); the advice is the fixed text per state. [EntryCheck.tsx:EntryCheck] [FreshnessCheck.tsx:FreshnessResult]
- The assistant only proposes changes to the cart or the profile; each is written when the user taps it, and a profile change only adds. [KitchenAssistant.tsx:Action] [KitchenAssistant.tsx:merge]
- AI shopping ideas enter the shared cart only when the user adds them. [ShoppingList.tsx:Cart]
- Stock is taken for a cooked dish only after the user reviews the amounts. A same-named dish on today's menu is then marked cooked with no amounts, so nothing is taken twice. [CookIdeas.tsx:CookDone] [CookIdeas.tsx:onMenu] [WeekPanes.tsx:MealCooked]
- Food to use soon is offered a meal today only, dated food only up to its date. [WeekPanes.tsx:mealForFood] [WeekPanes.tsx:homeOn]
- "Clear out" sends nothing while its note shows: the calls run in the note's `onGone`, and Undo stops them. The flag lives outside the card, because a tab change unmounts the card. [HomePanel.tsx:ClearCard] [HomePanel.tsx:useClearing]

Numbers and limits that mirror the backend:
- A meal draft's nutrition is scaled from USDA values per 100 g exactly as the backend does on save; ingredients without a USDA food add nothing and are counted in a warning. [MealLog.tsx:scaled] [MealLog.tsx:uncounted]
- Meals are logged for today only, and the photo is uploaded only after the meal is saved. [MealLog.tsx:MealLog] [MealLog.tsx:save]
- Grams per ingredient are 1 to 3000. [MealLog.tsx:MAX_GRAMS]
- A chat question has 3 to 500 characters. The stream makes one attempt only, because a retry would send the question again. [KitchenAssistant.tsx:MIN_QUESTION] [KitchenAssistant.tsx:sseMaxRetryAttempts]
- At most 2 dish styles can be picked, and dishes are never generated again without the user asking. [CookIdeas.tsx:MAX_STYLES] [CookIdeas.tsx:restart]
- The week menu goes 4 weeks back and ahead; cooked or past meals cannot be dragged, and a meal moves only to a place that is still open. [WeekMenu.tsx:WEEKS_AHEAD] [WeekMenu.tsx:canDrop] [WeekPanes.tsx:SlotPicker]
- For a later week the plan is still read from today on, so the shopping needs count the meals in between. [WeekMenu.tsx:cookGetPlanOptions]
- Household size is 1 to 20, reminders come 1 to 3 days ahead, and the cooking profile asks for no health conditions. [SettingsSheet.tsx:household_size] [SettingsSheet.tsx:Reminders] [SettingsSheet.tsx:Nutrition]
- Tool ids in Settings and in the Cook tab must stay the same. [SettingsSheet.tsx:TOOLS]

Account and session:
- Every sign-in clears the query cache before the flag is set, so nothing of another account survives; the token in the answer is not kept. [SignIn.tsx:SignInScreen]
- Sign-out goes through the backend (the cookie is httpOnly), and signs out locally even if the call fails. [SettingsSheet.tsx:authLogout]
- The demo login exists only in development. Google's sign-in script is initialised once per page, in the language of that first load. [SignIn.tsx:DEMO] [SignIn.tsx:gsiInitialized]
- The sign-in card has five steps: signin, register, verify, forgot, reset. A sign-up, and a sign-in answered 403 `email_unverified`, go to verify for the mailed code; "Send a new code" repeats the request that asked for it. Messages stand under their input; "Forgot password" shows only when the server can mail a code. [SignIn.tsx:SignInScreen] [Field.tsx:Field]
- Deleting the account needs the account's own email typed in. [DeleteAccount.tsx:right]
- `Who` finds a member's picture by name in the household; when two members share a name both keep their initials. [Who.tsx:Who]
- Body data is shown to its owner only, with the note that the kcal levels are an estimate. A level becomes the Meals target only when the user taps it. [Profile.tsx:Body] [Profile.tsx:Suggestion]
- A Google-only account sets its first password by a mailed code, and sees no such button where the server cannot send mail. Password and Google each get a Remove button only while both exist; Google is linked with Google's own button (only where NEXT_PUBLIC_GOOGLE_CLIENT_ID is set). Each device says whether it signed in with a password or Google. [Profile.tsx:Password] [Profile.tsx:GoogleLink] [Profile.tsx:Devices]
- Only an owner who is alone may join another kitchen, and joining, leaving, removing a member and a new code each ask first. [KitchenSheet.tsx:canJoin] [KitchenSheet.tsx:Kitchen]
- The privacy text states what the code does: change it together with anything stored, sent to a third party or deletable. [Privacy.tsx:Privacy]

Layout, motion and accessibility:
- Sheets are native dialogs opened with `showModal()`, which gives the focus trap, Escape and the inert page; a click on the backdrop closes them. The chat is modal only on small screens. [SettingsSheet.tsx:SettingsSheet] [KitchenSheet.tsx:KitchenSheet] [KitchenAssistant.tsx:KitchenAssistant]
- React passes the `close` event of a dialog on to the dialog around it, so Settings closes only when the event is its own. [SettingsSheet.tsx:onClose]
- The phone and desktop branches of the shell keep separate keys, or React reuses an element that still has GSAP's transform. [AppShell.tsx:AppShell]
- `SNAP` and `snapPx` describe the same three sheet positions and must stay in step. [AppShell.tsx:SNAP] [AppShell.tsx:snapPx]
- Each step of the tour needs an element with its `data-tour` name, or nothing is drawn. [Tour.tsx:STEPS]
- `PillMark` comes first in a `relative` track, and the chosen segment carries `aria-pressed` or `aria-current`. [PillMark.tsx:PillMark]
- React must never render children inside `Count`: that text belongs to GSAP. [Count.tsx:Count]
- `ScanParticles` must call `onDone` on every path, or the result never appears; `boxes` must be a stable array, or the animation restarts. [ScanParticles.tsx:ScanParticles] [AIScanner.tsx:NO_BOXES]
- Calendar click handlers only record state; every tween runs inside `useGSAP`. [ExpiryCalendar.tsx:select]
- Endless motion is switched off when `motionDuration(1)` is 0. [AIScanner.tsx:motionDuration] [MealLog.tsx:motionDuration]

## Side Effects

API calls, through the generated client (the file shows the function name, not the path):
- Scans: create, poll every second, confirm, list. [AIScanner.tsx:visionCreateScanMutation] [AIScanner.tsx:visionGetScanOptions] [AIScanner.tsx:visionConfirmScanMutation] [ScanHistory.tsx:visionListScansOptions]
- Freshness: the foods with a classifier, and one check. [FreshnessCheck.tsx:visionListFreshnessFoodsOptions] [FreshnessCheck.tsx:visionCheckFreshnessMutation] [EntryCheck.tsx:visionCheckFreshnessMutation]
- Food: entry history, consume, discard, waste report and its CSV. [EntryCheck.tsx:inventoryEntryHistoryOptions] [CookIdeas.tsx:inventoryConsumeEntry] [HomePanel.tsx:inventoryDiscardEntry] [WasteReport.tsx:inventoryWasteReportCsv]
- Cooking and week menu: ask for dishes, save a dish, put, move, remove, arrange and cook meals. [CookIdeas.tsx:cookAskCookIdeasMutation] [WeekPanes.tsx:cookPutMealMutation] [WeekPanes.tsx:cookArrangeMutation] [WeekPanes.tsx:cookMealCookedMutation] [WeekMenu.tsx:cookMoveMealMutation] [HomePanel.tsx:cookRemoveMealMutation]
- Meal log: analyse a photo, create, upload the photo, delete. [MealLog.tsx:mealsAnalyzeMealMutation] [MealLog.tsx:mealsCreateMealMutation] [MealLog.tsx:mealsUploadMealPhotoMutation] [MealLog.tsx:mealsDeleteMealMutation]
- Shopping: list, add, update, delete, and the AI ideas. [ShoppingList.tsx:shoppingAddItemMutation] [ShoppingList.tsx:shoppingAskIdeasMutation] [WeekMenu.tsx:shoppingAddItem]
- Reminders: list every 5 minutes, mark read, push subscription. [NotificationsSheet.tsx:advisoryListNotificationsOptions] [PushToggle.tsx:notificationsSubscribeMutation] [PushToggle.tsx:notificationsUnsubscribeMutation]
- Account, profile, sign-in and sign-out. [SignIn.tsx:authLoginMutation] [SettingsSheet.tsx:usersUpdateMeMutation] [SettingsSheet.tsx:usersUpdateKitchenProfileMutation] [DeleteAccount.tsx:usersDeleteMeMutation]
- The assistant streams its answer over server-sent events. [KitchenAssistant.tsx:assistantSendMessage]
- `KitchenSync` listens to GET /api/v1/households/me/events and reloads every query on each message. [KitchenSync.tsx:EventSource]
- Most writes invalidate every query when they succeed. [AIScanner.tsx:invalidateQueries]

Browser:
- localStorage: `sfg.installHidden`, `sfg.tourDone`, `sfg.chat` (the open conversation). [InstallApp.tsx:HIDDEN] [Tour.tsx:DONE_KEY] [KitchenAssistant.tsx:ACTIVE_KEY]
- Writes the scene store to move between tabs, dishes and panes; a cooked dish is handed to the Meals tab as `mealDraft`, which that tab reads once and clears. [AppShell.tsx:openedAt] [CookIdeas.tsx:setMealDraft] [MealLog.tsx:arrived]
- Uses the camera through file inputs, the clipboard, the share sheet, the notification permission and push subscription. [AIScanner.tsx:takeOrUpload] [KitchenSheet.tsx:copy] [ShoppingReceipt.tsx:download] [PushToggle.tsx:pushSubscribe]
- Loads Google's sign-in script from accounts.google.com. [SignIn.tsx:GoogleButton]

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
