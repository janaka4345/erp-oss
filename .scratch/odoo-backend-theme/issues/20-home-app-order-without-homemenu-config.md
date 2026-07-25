# Home app order without homemenu_config

Type: grilling
Status: resolved
Blocked by:

## Question

Community lacks MuK’s `homemenu_config` on `res.users.settings` ([Home and shell extension seams](02-home-shell-extension-seams.md) / research §2.3). Does Tweak v1 ship **user-reorderable Home app order** (Tweak-owned persistence + `reorderApps`), or **menu-service order only** (installed apps as core returns them)?

## Answer

**Menu-service order only** for v1.

- Home lists installed apps in the order core `menu` / `getApps()` returns them.
- No Tweak-owned `homemenu_config` polyfill, no drag-reorder, no `reorderApps` persistence.
- Operator console `>` filter remains the findability affordance.
- User-reorderable Home deferred past v1 (not a Community API; optional later prefs slice).

## Comments

- Graduated from map fog after visual/Theme Settings tickets closed.
- Fact already known: field absent on Community; MuK soft-fails. This ticket is the **product stance**, not more API research.
- 2026-07-25: claimed; grilling Home app order stance.
- 2026-07-25: human accepted recommendation package for gap tickets; resolved.
