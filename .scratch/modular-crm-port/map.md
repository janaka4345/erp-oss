## Destination

A handoffable architecture + CRM v1 slice spec for `standalone-pos`: Module seams (vertical slices + thin shared kernel) locked so Contacts and CRM (and later Modules) plug in with little shared-core change; CRM v1 capabilities and domain/API/UI shape specified enough that an implementation agent can build without re-deciding architecture.

**Destination reached:** [spec.md](./spec.md) (PRD, `ready-for-agent`) · architecture handoff [handoff.md](./handoff.md)

## Notes

- Domain: `standalone-pos` ([CONTEXT.md](../../standalone-pos/CONTEXT.md)); repo map [CONTEXT-MAP.md](../../CONTEXT-MAP.md).
- Skills: `/grilling`, `/domain-modeling`, `/research`, `/codebase-design`; vertical-slice workspace rule; shadcn CLI for UI components.
- Standing decisions from charting: standalone reimplementation (Odoo reference only); vertical-slice Modules + thin kernel; Contacts as its own Module; Opportunity-only (no Lead); pipeline-first v1 (Opportunity, Stage, Activity, Assignment); first-party auth in kernel; single-tenant; cross-module via public service API.
- ADRs: [0001](../../standalone-pos/docs/adr/0001-vertical-slice-modules.md), [0002](../../standalone-pos/docs/adr/0002-standalone-crm-not-odoo-coupled.md), [0003](../../standalone-pos/docs/adr/0003-contacts-owning-module.md), [0004](../../standalone-pos/docs/adr/0004-cross-module-public-service-api.md).
- Stack anchors: FastAPI + SQLAlchemy + Alembic + Postgres (`standalone-pos/backend`); TanStack Start/Router + React (`standalone-pos/frontend`); pgvector compose under `standalone-pos/database`.
- This map was planning-only; execution starts from the handoff spec (not inside this map).

## Decisions so far

- [Odoo CRM v1 concept inventory](issues/01-odoo-crm-v1-concept-inventory.md) — Must-have: Contact + Opportunity (title/stage/assignee/contact) + ordered Stages w/ Won + won/lost + basic Activities; defer Lead, teams, revenue/PLS, chatter.
- [Contact v1 record shape](issues/02-contact-v1-shape.md) — Flat Contact: name required, is_company, optional email/phone, soft-archive `active`; no parent/address/extras in v1.
- [Opportunity and Stage v1 model](issues/03-opportunity-stage-v1.md) — Seeded editable Stages; Won=`is_won` stage, Lost=archive; Opportunity: title/stage/required assignee (default current User)/optional Contact/notes.
- [Activity v1 model](issues/04-activity-v1.md) — Opportunity-only; types todo/call/meeting; summary+due+assignee (default opp assignee); mark done retained; no chatter/calendar.
- [Shared kernel inventory and auth token style](issues/05-shared-kernel-and-auth.md) — Cookie sessions; kernel = config/DB/User-auth/app composition + frontend design system/nav/api base; no JWT/RBAC/SSO in v1.
- [Frontend module registration shell](issues/06-frontend-module-shell.md) — Thin `routes/` shells + `features/<module>/`; nav via per-module `nav.ts` + one shared registry import; public `index.ts` only.
- [Backend feature package and migration ownership](issues/07-backend-feature-package.md) — `features/<module>/` + `public.py`; routers mounted in shared app; single Alembic chain, module-authored revisions.
- [Handoff spec structure and done criteria](issues/08-handoff-spec-done-criteria.md) — Spec at `spec.md` with full sections; writing it completes the map destination.

## Not yet specified

- RBAC beyond “authenticated User” (roles, record rules) — post-v1.
- Sales teams / multi-pipeline — post-v1.
- How POS (namesake) eventually shares Contacts without reshaping CRM — future Module map.
- Data migration from an existing Odoo DB — separate effort if needed.

## Out of scope

- Full Odoo CRM parity (IAP enrich, livechat, mass mailing, website CRM, scoring engines, deep sale_crm).
- Live sync or shared DB with Odoo.
- Multi-company / multi-tenant row scoping in v1.
- Separate Lead entity and lead→opportunity conversion in v1.
- Tags, lost-reason catalog, expected revenue / probability / PLS, denormalized partner fields on Opportunity, chatter/calendar activity chaining (research: optional vs v1 must-haves).
- Runtime plugin discovery or per-module microservices.
- Implementing the running CRM inside this map (execution starts from [spec.md](./spec.md)).
