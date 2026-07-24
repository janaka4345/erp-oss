# Backend feature package and migration ownership

Type: grilling
Status: resolved
Blocked by:

## Question

How is a backend Module packaged and mounted (router prefix, `api`/`service`/`models` layout, dependency injection), and who owns Alembic migrations when Contacts and CRM each introduce tables?

## Answer

### Package layout

```
backend/src/
  features/
    contacts/
      api.py           # APIRouter — HTTP only
      service.py       # business logic
      models.py        # SQLAlchemy tables for this module
      schemas.py       # request/response DTOs
      deps.py          # feature-local FastAPI deps
      public.py        # public service API for other modules
    crm/
      ...
  shared/
    config.py
    db.py              # engine, Session, Base
    auth/              # User model + auth deps (kernel)
    app.py             # FastAPI app; include_router per module
  alembic/
    versions/          # single linear migration history
```

### Mounting

- Each Module exposes an `APIRouter`; `shared/app.py` (or `main`) `include_router`s with prefixes `/api/contacts`, `/api/crm`, `/api/auth`.
- **One import line per Module** in app composition (same cost as frontend nav registry). No runtime discovery in v1.

### Dependencies

- Shared: DB session, current User via FastAPI `Depends`.
- Cross-module: CRM calls `features.contacts.public` only — never `contacts.models` / private service helpers.
- Feature `deps.py` may wrap shared deps + feature services for routes.

### Migrations

- **Single Alembic env** under `backend`; one ordered revision chain in `alembic/versions/`.
- **Ownership by revision authoring:** a Module’s first tables land in a migration named/owned conceptually by that Module (e.g. `…_contacts_initial.py`, `…_crm_initial.py`), but they share one history — no per-feature Alembic roots.
- All feature models register on the shared `Base` metadata so autogenerate sees them; migrations stay reviewed/hand-edited as needed.
- Do **not** put business migrations in `shared/` unless altering kernel tables (e.g. `users`).

### Out of v1

Per-module databases, separate Alembic trees, plugin entry-point router loading.
