# Advisory

## Overview
The advice context, and the largest one. It covers shelf-life dates from USDA FoodKeeper, the food calendar, reminders, the kitchen assistant chat, AI dish ideas and the shared week menu, the meal log with USDA FoodData Central figures, recipe suggestions and AI shopping ideas. Routers call the application and domain layers and, for the cook, plan and meal features, the repositories directly. Advice on food state is always fixed text; models only propose dishes, names, grams and cited answers, which domain code then filters.

## Subdirectories & Boundaries
- application: [./application/EGM.md](./application/EGM.md) - shelf life, calendar, reminders, recipe suggestions, the assistant loop and shopping ideas, behind ports
- domain: [./domain/EGM.md](./domain/EGM.md) - pure rules: citation guard, dish and menu rules, FoodKeeper lookup, reminder texts, nutrient sums
- infrastructure: [./infrastructure/EGM.md](./infrastructure/EGM.md) - tables, repositories, Gemini / LangChain adapters, USDA readers and the reminder scheduler
- interfaces: [./interfaces/EGM.md](./interfaces/EGM.md) - the /advisory, /recipes, /assistant, /cook, /meals and /shopping/ideas routes
