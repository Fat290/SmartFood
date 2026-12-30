# Advisory / Application

## Overview
Application layer of the Advisory context. use_cases.py holds shelf-life predictions, the calendar, reminders, recipe suggestions and the AdvisoryRepository port. assistant.py holds the kitchen chat: tool declarations, the per-reply Toolbox, the streaming answer loop and the conversation summary. shopping_ideas.py holds the once-a-day AI shopping ideas per user.

Depends on: app.core.gemini (is_rate_limited, is_overloaded); app.core.exceptions (NotFound, TooManyRequests, Unavailable); app.modules.advisory.domain (assistant, rag, shelf_life, recipes, notifications, plan, shopping_ideas); app.modules.advisory.infrastructure.ideas_repository (SqlIdeaRepository, a concrete class, not a port); app.modules.inventory.domain (rules, entities, repositories); app.modules.inventory.application.shopping (add_item); app.modules.notification.infrastructure.models (Notification ORM model, used as a type); External AI chat and embedding services, reached only through ports.

## Interface
- AdvisoryRepository is the storage port. Methods: save_prediction, latest_use_by, members, notified_since, add_notification, notifications, mark_read, mark_all_read, recipes, search, commit. [use_cases.py:AdvisoryRepository]
- find_record returns the FoodKeeper record of a food: name tables first, then the closest chunk by embedding, or None. [use_cases.py:find_record]
- calculate_predictions saves one prediction per chosen active entry and returns (Entry, Prediction) pairs. It can also set the entry's best-before date. [use_cases.py:calculate_predictions]
- storage_advice returns one entry, its FoodKeeper record or None, and the advice per zone. It raises NotFound for an unknown entry. [use_cases.py:storage_advice]
- calendar returns the active entries of one month grouped by the day they reach their date, days in ascending order. [use_cases.py:calendar]
- generate_notifications creates the reminders of one user and returns the ones created. Options: push, remind_days, only, reached_today, planned. [use_cases.py:generate_notifications]
- Push is the port for delivering one message (language to text) to a user's devices. [use_cases.py:Push]
- list_notifications, mark_read and mark_all_read serve the notification list. list_notifications defaults to limit 20, offset 0. mark_read raises NotFound when the repository finds nothing. [use_cases.py:list_notifications] [use_cases.py:mark_read] [use_cases.py:mark_all_read]
- suggest_recipes ranks the recipe book against the household's active stock (recipes half at home or more); browse_recipes is the library ranking for the assistant. plan_meals returns one dinner suggestion or None per day from today, plus the leftover stock. [use_cases.py:suggest_recipes] [use_cases.py:plan_meals]
- answer streams one assistant reply: ("delta", text), ("tool", name) or ("error", message) events, then a Done on success. [assistant.py:answer] [assistant.py:Done]
- Toolbox holds the state of one reply (numbered sources, proposed actions, spoiled foods, cached stock). Its call method runs a tool by name and cite numbers a source. [assistant.py:Toolbox] [assistant.py:Toolbox.call] [assistant.py:Toolbox.cite]
- TOOLS declares seven tools as JSON schema: get_kitchen, lookup_storage, lookup_nutrition, suggest_recipes, get_shopping_list, propose_shopping_items, propose_profile_update. [assistant.py:TOOLS]
- Assistant ports: AssistantModel (run, summarize), Retriever (search), ChatStore (messages, summary, save_summary, commit), NutritionSearch (nutrition), ShoppingList (`__call__`). [assistant.py:AssistantModel] [assistant.py:Retriever] [assistant.py:ChatStore] [assistant.py:NutritionSearch] [assistant.py:ShoppingList]
- Prompt helpers: profile_text renders the profile, with_context adds the kitchen and summary to the system prompt, history_of prepares earlier turns, title_of makes a conversation title. [assistant.py:profile_text] [assistant.py:with_context] [assistant.py:history_of] [assistant.py:title_of]
- refresh_summary folds the turns older than the recent window into the stored conversation summary. [assistant.py:refresh_summary]
- Constants: BUSY, OVERLOADED and FAILED are the user-facing error texts. KITCHEN_MAX is 40 and RECENT is 10. NUTRIENT_LABELS names the 16 nutrients shown. [assistant.py:BUSY] [assistant.py:OVERLOADED] [assistant.py:FAILED] [assistant.py:KITCHEN_MAX] [assistant.py:RECENT] [assistant.py:NUTRIENT_LABELS]
- IdeaWriter is the port of the model that writes shopping ideas. Method: ideas(context, people, language). [shopping_ideas.py:IdeaWriter]
- list_ideas returns the user's open ideas and whether they may still ask today. ask_ideas creates today's batch and returns all open ideas. [shopping_ideas.py:list_ideas] [shopping_ideas.py:ask_ideas]
- add_idea moves an open idea to the shared shopping list and returns the ShoppingItem. dismiss_idea marks it dismissed. Both raise NotFound if the idea is not an open one of this user. [shopping_ideas.py:add_idea] [shopping_ideas.py:dismiss_idea]

## Invariants
- Assistant tools write no data. Shopping and profile changes are only appended to Toolbox.actions as proposals for the user to confirm. [assistant.py:Toolbox._propose_shopping_items] [assistant.py:Toolbox._propose_profile_update]
- Raw model text is never streamed. Deltas come from guard.visible_so_far, and are sent only when they extend what was already shown. The final text passes guard.check_reply. [assistant.py:answer]
- Every source gets a number starting at 1. A source with the same ref keeps its first number, so citations stay stable within a reply. [assistant.py:Toolbox.cite]
- The kitchen tool runs before the model starts, so its sources are already numbered in the prompt. [assistant.py:answer] [assistant.py:with_context]
- Semi-Fresh or Rotten food gets no storage time. get_kitchen skips its FoodKeeper record, and lookup_storage returns only the fixed advice when the name matches the user's own flagged food. [assistant.py:Toolbox._get_kitchen] [assistant.py:Toolbox._lookup_storage]
- lookup_storage tries the name match first, then the retriever. The embedder search (2 hits, similarity at least MIN_SIMILARITY) runs only when no retriever is set. With no hit it tells the model to give no time. [assistant.py:Toolbox._lookup_storage]
- Only Rotten foods are collected in Toolbox.spoiled, which becomes the notices of the reply. [assistant.py:Toolbox._line] [assistant.py:answer]
- The kitchen source lists at most 40 foods, most urgent first. The stock is loaded once per Toolbox. [assistant.py:KITCHEN_MAX] [assistant.py:Toolbox.stock]
- Only names declared in TOOLS can be called. Any other name returns a text message, not an exception. [assistant.py:Toolbox.call]
- Tool argument limits: food name 80 characters; at most 10 shopping items of 80 characters; profile entries of 60 characters, at most 20 allergies, 20 diet rules and 10 goals. [assistant.py:Toolbox._lookup_storage] [assistant.py:Toolbox._lookup_nutrition] [assistant.py:Toolbox._propose_shopping_items] [assistant.py:Toolbox._propose_profile_update]
- Proposed lists are trimmed and de-duplicated ignoring case. Profile facts the user already has are dropped, and no action is made if nothing is new. [assistant.py:_clean] [assistant.py:Toolbox._propose_profile_update]
- A reply that names a dish with food still to buy, or names that food itself (from the recipe tool or the week menu's "to buy"), gets the shopping button when the model proposed none; a question about the shopping list with no button under it is dropped. [assistant.py:Toolbox.offer_missing] [assistant.py:answer] [domain/assistant.py:without_shopping_question]
- Nothing is streamed until the reply's first 8 words or first line can be judged; a reply that starts with the model's reasoning is closed, its proposals dropped, and asked again once; a second such reply ends in the FAILED error. [assistant.py:answer] [domain/assistant.py:is_thinking]
- The recipe tool reads the whole library through browse_recipes (the Cook tab's ranking: the user's allergens left out, kitchen food first, dishes not at home too) and gives the model at most 3 recipes, with at most 6 steps each, or all steps when the model passed a dish name as `query`. [assistant.py:Toolbox._suggest_recipes] [use_cases.py:browse_recipes]
- answer turns any exception into one error event and stops without a Done: BUSY for a rate limit, OVERLOADED for overload, FAILED otherwise. [assistant.py:answer]
- The summary covers everything except the last 10 messages, and is refreshed only when there are new turns to fold. A model failure keeps the old summary. Stored text is capped at 4000 characters. [assistant.py:refresh_summary] [assistant.py:RECENT]
- Conversation titles are at most 60 characters. Longer questions are cut at 57 and get an ellipsis. [assistant.py:title_of]
- A match by meaning needs similarity of at least 0.65 and a chunk id starting with foodkeeper:. Otherwise there is no record, so no guessed date. [use_cases.py:SEMANTIC_MIN] [use_cases.py:find_record]
- Search results by meaning, including no match, are cached per normalised name. A failed embedding or search call is not cached, so it is tried again. [use_cases.py:_semantic_cache] [use_cases.py:find_record]
- A predicted use-by date overwrites an entry's expiry_date only for ids in set_expiry_for, and only when a use-by exists. [use_cases.py:calculate_predictions]
- The calendar puts Semi-Fresh and Rotten food on today. Other food uses its best-before date, else the latest predicted use-by. Food with neither is left out. [use_cases.py:calendar]
- At most one reminder per user, entry and type per day, counted from local midnight of today. [use_cases.py:generate_notifications]
- Reminders are committed before the push is sent. Everything created in one call goes out as a single digest push, and no push is sent when nothing was created. [use_cases.py:generate_notifications]
- A Push implementation must never raise; generate_notifications does not catch its errors. [use_cases.py:Push] [use_cases.py:generate_notifications]
- Entries are always read by household_id. Notifications and ideas are always read by user_id. [use_cases.py:storage_advice] [use_cases.py:mark_read] [shopping_ideas.py:add_idea] [shopping_ideas.py:dismiss_idea]
- Shopping ideas can be asked once a day per user; a second ask raises TooManyRequests. A stored batch marks the day as used; the model is also called at most 3 times a day per user (ASKS), so a batch filtered down to nothing, or several asks at once, cannot call it again and again. [shopping_ideas.py:ask_ideas] [shopping_ideas.py:ASKS]
- ask_ideas raises Unavailable when no writer is set up or the model is overloaded, and TooManyRequests when it is rate limited. Other errors pass through. [shopping_ideas.py:ask_ideas]
- Raw model ideas are always passed through the domain clean function, with the user's allergies and the foods already on the list, before they are stored. [shopping_ideas.py:ask_ideas]
- add_idea sets the idea to added without committing. It relies on the inventory add_item call to commit both changes together. [shopping_ideas.py:add_idea]

## Side Effects
- Saves predictions, may update the expiry_date of inventory entries, and commits once at the end. [use_cases.py:calculate_predictions]
- Adds notifications through the repository and commits (also when none were created), then calls the push port. [use_cases.py:generate_notifications]
- Marks one or all notifications of a user as read and commits. [use_cases.py:mark_read] [use_cases.py:mark_all_read]
- Keeps a process-wide, unbounded cache of food names to FoodKeeper record ids. [use_cases.py:_semantic_cache]
- Calls the embedding service through the Embedder port for foods the name tables miss. [use_cases.py:find_record] [assistant.py:Toolbox._lookup_storage]
- Calls the chat model through AssistantModel for replies and for summaries. [assistant.py:answer] [assistant.py:refresh_summary]
- Saves the conversation summary through ChatStore and commits. [assistant.py:refresh_summary]
- Calls the AI idea writer, stores the cleaned ideas and commits. [shopping_ideas.py:ask_ideas]
- Sets an idea to added and adds a shopping list item, or sets it to dismissed and commits. [shopping_ideas.py:add_idea] [shopping_ideas.py:dismiss_idea]
- Logs failed replies as exceptions, and failed summaries or searches by meaning as warnings. The search warning includes the food name. [assistant.py:answer] [assistant.py:refresh_summary] [use_cases.py:find_record]

## Verification
- Run: `cd backend && uv run pytest tests/test_advisory_api.py tests/test_assistant_agent.py tests/test_push.py tests/test_shopping.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
