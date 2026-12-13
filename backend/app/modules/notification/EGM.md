# Notification

## Overview
Storage for in-app reminders and delivery of Web Push messages. This context has no application or domain layer: the advisory context decides what to remind about and serves the routes that list and read reminders. Here are only the two tables, the push sender and the routes to subscribe a browser.

## Subdirectories & Boundaries
- infrastructure: [./infrastructure/EGM.md](./infrastructure/EGM.md) - notifications and push_subscriptions tables, and the Web Push sender
- interfaces: [./interfaces/EGM.md](./interfaces/EGM.md) - the /notifications/push routes
