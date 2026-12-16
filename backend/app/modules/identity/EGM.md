# Identity

## Overview
Accounts with their profile, sign-in (password or Google) and shared households. Every user belongs to exactly one household, and the household id decides which stock, shopping list and menu a request may touch. Joining, leaving and deleting an account also move or hand over data owned by the inventory, recognition and advisory contexts.

## Subdirectories & Boundaries
- application: [./application/EGM.md](./application/EGM.md) - sign-up, sign-in, profile, household membership and account deletion use cases
- domain: [./domain/EGM.md](./domain/EGM.md) - account and household entities, invite codes and the repository ports
- infrastructure: [./infrastructure/EGM.md](./infrastructure/EGM.md) - users, sign-in identities and households tables, their repositories, mail, account-data handover and Google token check
- interfaces: [./interfaces/EGM.md](./interfaces/EGM.md) - the /auth, /users and /households routes, the session cookie and the live-event stream
