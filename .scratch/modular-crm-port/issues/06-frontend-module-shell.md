# Frontend module registration shell

Type: grilling
Status: resolved
Blocked by:

## Question

How does a Module register into the React/TanStack app in v1 — routes, nav items, and public feature exports — so CRM and Contacts appear in the shell without editing unrelated feature internals?

## Answer

### Layout

```
frontend/src/
  features/
    contacts/
      components/
      hooks/
      api/
      routes/          # real route components / loaders
      nav.ts           # nav contributions for this module
      index.ts         # public exports only
    crm/
      ...
  shared/              # design system wrappers, auth UI helpers, nav registry types
  routes/              # thin TanStack file-route shells only
    __root.tsx
    _app.tsx           # authenticated app shell (nav + outlet)
    contacts/...
    crm/...
```

### Routes

- **URL source of truth:** TanStack file routes under `src/routes/`.
- **Thin shells:** each file re-exports / mounts the feature’s route component from `features/<module>/routes/`.
- Adding a Module = new `features/<module>/` + thin `routes/<module>/` files. Do **not** edit another feature’s internals.

### Nav

- Each Module exports nav items from `features/<module>/nav.ts` (label, `to`, optional section/order).
- Shared kernel assembles them in one place: `shared/nav/registry.ts` imports each Module’s `nav` and builds the app shell menu.
- **One-line registration cost:** adding a Module means adding one import to that registry (acceptable v1; not runtime plugin discovery).

### Public exports

- Other features import only from `features/<module>/index.ts` (hooks, types, link helpers).
- No deep imports into another feature’s `components/` or private hooks.
- Cross-feature UI: navigate to the other Module’s routes or use its public API client/hooks — per ADR-0004.

### Auth shell

- Authenticated layout route (e.g. `_app`) owns chrome + nav; Module routes nest under it.
- Login/unauth routes stay outside that layout (owned by shared/auth, not CRM).

### Out of v1

Runtime plugin discovery, micro-frontend remotes, per-module Vite apps.
