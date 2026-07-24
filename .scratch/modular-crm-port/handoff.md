# Standalone POS — Modular CRM v1 Handoff Spec

**Map:** [modular-crm-port](./map.md)  
**Status:** Ready for implementation (architecture + CRM v1 slice locked)  
**Stack:** FastAPI + SQLAlchemy + Alembic + Postgres · TanStack Start/Router + React · `standalone-pos/{backend,frontend,database}`

---

## 1. Goal & non-goals

### Goal

Ship a **modular application shell** in `standalone-pos` where **Contacts** and **CRM** are the first Modules, behind a thin shared kernel, such that later Modules (e.g. POS) integrate with little shared-core churn. CRM v1 is a **pipeline-first** Opportunity board with Stages, Assignment, and basic Activities — standalone reimplementation informed by Odoo CRM, not coupled to Odoo.

### Non-goals (v1)

- Full Odoo CRM parity (IAP, livechat, mass mailing, website CRM, scoring, sale_crm)
- Live sync / shared DB with Odoo
- Multi-company / multi-tenant row scoping
- Separate Lead entity / lead→opportunity conversion
- Tags, lost-reason catalog, revenue/probability/PLS, chatter/calendar
- Runtime plugin discovery or per-module microservices
- SSO/OAuth, JWT, RBAC beyond authenticated User

---

## 2. Architecture seams

### Principles

- **Module** = vertical slice on backend + frontend (see ADRs 0001–0004).
- **Shared kernel** = config, DB, User/auth, app composition, design system, nav registry, API client base — **no** business domain tables.
- **Cross-module:** in-process **public service API** only (`public.py` / `index.ts`). No shared table access, no deep private imports.
- **Registration cost:** one `include_router` + one nav registry import per Module.

### Backend layout

```
backend/src/
  features/<module>/{api,service,models,schemas,deps,public}.py
  shared/{config,db,auth,app}.py
  alembic/versions/          # single linear history
```

Prefixes: `/api/auth`, `/api/contacts`, `/api/crm`.

### Frontend layout

```
frontend/src/
  features/<module>/{components,hooks,api,routes,nav.ts,index.ts}
  shared/                    # design system, auth client, nav registry, fetch base
  routes/                    # thin TanStack shells → feature routes
    _app.tsx                 # authenticated chrome + nav
```

### Auth

- Email/password; **HTTP-only secure session cookies**; `credentials: 'include'`.
- Endpoints: login / logout / me under `/api/auth`.
- Same-site or reverse-proxy assumed.

### Migrations

- One Alembic chain; Module-authored revisions (e.g. `contacts_initial`, `crm_initial`); kernel owns `users` (+ session store if DB-backed).

---

## 3. Domain model

Glossary: [standalone-pos/CONTEXT.md](../../standalone-pos/CONTEXT.md). Single-tenant.

### User (kernel)

- Email + password hash; used for Assignment and Activity assignee.

### Contact (Contacts module)

| Field | Rule |
| --- | --- |
| `name` | required |
| `is_company` | bool, default false |
| `email`, `phone` | optional |
| `active` | soft-archive, default true; no hard-delete in public API |

Flat — no parent hierarchy. No address/VAT/extras in v1. Stable id is the reuse contract for future POS.

### Stage (CRM)

- Admin-editable: `name`, `sequence`, `is_won`.
- Seed: New → Qualified → Proposition → Won (`is_won` on Won).
- Single pipeline; no sales teams.

### Opportunity (CRM)

| Field | Rule |
| --- | --- |
| `title` | required |
| `stage_id` | required; default first non-won by sequence |
| `assignee_id` | required User; default current User |
| `contact_id` | optional FK → Contact |
| `notes` | optional text |
| `active` | default true |

- **Won:** stage with `is_won=true`.
- **Lost:** `active=false` (no Lost stage).
- Open pipeline = active + not won stage.

### Activity (CRM)

| Field | Rule |
| --- | --- |
| `opportunity_id` | required |
| `type` | `todo` \| `call` \| `meeting` |
| `summary` | required |
| `due_on` | required date |
| `assignee_id` | required; default Opportunity assignee |
| `done` | bool; mark done retains row |

Opportunity-only; no Contact activities; no chatter.

---

## 4. API sketch

All Module routes require authenticated User unless noted. Cookie session.

### Auth — `/api/auth`

- `POST /login` `{ email, password }` → Set-Cookie
- `POST /logout`
- `GET /me` → current User

### Contacts — `/api/contacts`

- `GET /` list (default `active=true`; `?q=` name/email/phone)
- `POST /` create
- `GET /{id}`
- `PATCH /{id}`
- `POST /{id}/archive` (set `active=false`)

**Public service (in-process):** `get_contact(id)`, `ensure_contact_exists(id)` for CRM.

### CRM — `/api/crm`

**Stages**

- `GET /stages`, `POST /stages`, `PATCH /stages/{id}` (reorder via sequence)

**Opportunities**

- `GET /opportunities` (filters: stage, assignee, active, contact)
- `POST /opportunities`
- `GET /opportunities/{id}`
- `PATCH /opportunities/{id}` (incl. stage move, assignee, contact)
- `POST /opportunities/{id}/mark-won` (move to won stage)
- `POST /opportunities/{id}/mark-lost` (archive)
- `POST /opportunities/{id}/restore` (optional: unarchive)

**Activities**

- `GET /opportunities/{id}/activities`
- `POST /opportunities/{id}/activities`
- `PATCH /activities/{id}`
- `POST /activities/{id}/complete`

### Conventions (v1 baseline)

- JSON request/response; Pydantic schemas per feature.
- Errors: `{ "detail": string | object }` (FastAPI default acceptable); 401 unauthenticated, 404 missing, 422 validation.
- List responses: `{ "items": [...], "total": number }` (simple offset/limit query params `limit`, `offset`).
- Refine pagination/error codes during implementation without changing Module seams.

---

## 5. UI surfaces

Authenticated `_app` shell with nav: **Contacts**, **Pipeline** (CRM).

| Surface | Module | Behavior |
| --- | --- | --- |
| Login | shared | email/password |
| Contact list / create / edit | contacts | archive action; search |
| Pipeline kanban (by Stage) | crm | drag or actions to change stage; hide archived by default |
| Opportunity detail | crm | fields, Contact link/picker, Activities list, mark won/lost |
| Stage settings | crm | simple admin list for name/sequence/`is_won` |
| Activity create / complete | crm | on Opportunity detail |

Use shadcn via CLI for UI primitives. No marketing chrome required for v1.

---

## 6. Implementation order

1. **Kernel** — config, DB, User, cookie auth, app factory, frontend auth + `_app` shell + API client base.
2. **Contacts module** — models/migration, API, public.py, list/create/edit UI, nav registration.
3. **CRM Stages + Opportunities** — migration, APIs, kanban + detail, Contact picker via public API / routes.
4. **Activities** — on Opportunity detail.
5. **Stage admin** — minimal settings UI.
6. **Smoke** — login → create Contact → Opportunity → move stage → Activity → won/lost.

---

## 7. Decision index & references

| Decision | Link |
| --- | --- |
| Odoo CRM v1 concept inventory | [issues/01](./issues/01-odoo-crm-v1-concept-inventory.md) · [research](./research/odoo-crm-v1-concept-inventory.md) |
| Contact v1 record shape | [issues/02](./issues/02-contact-v1-shape.md) |
| Opportunity and Stage v1 model | [issues/03](./issues/03-opportunity-stage-v1.md) |
| Activity v1 model | [issues/04](./issues/04-activity-v1.md) |
| Shared kernel and auth | [issues/05](./issues/05-shared-kernel-and-auth.md) |
| Frontend module shell | [issues/06](./issues/06-frontend-module-shell.md) |
| Backend feature package | [issues/07](./issues/07-backend-feature-package.md) |
| Handoff spec done criteria | [issues/08](./issues/08-handoff-spec-done-criteria.md) |

**ADRs:** [0001](../../standalone-pos/docs/adr/0001-vertical-slice-modules.md) · [0002](../../standalone-pos/docs/adr/0002-standalone-crm-not-odoo-coupled.md) · [0003](../../standalone-pos/docs/adr/0003-contacts-owning-module.md) · [0004](../../standalone-pos/docs/adr/0004-cross-module-public-service-api.md)

**Context:** [CONTEXT-MAP](../../CONTEXT-MAP.md) · [standalone-pos CONTEXT](../../standalone-pos/CONTEXT.md)
