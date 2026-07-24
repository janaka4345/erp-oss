# Modular CRM v1 for Standalone POS

Status: ready-for-agent

Architecture handoff (wayfinder): [handoff.md](./handoff.md) · [map.md](./map.md)

## Problem Statement

We need a standalone CRM in `standalone-pos` (FastAPI + React) that sales users can run without Odoo, while the product stays modular so Contacts, CRM, and later Modules (e.g. POS) can be added without rewriting a shared core. Today the stack is a greenfield shell with no auth, no Contacts, and no pipeline.

## Solution

Build a thin shared kernel (config, DB, cookie-session User auth, app composition, design system, nav registry) and two Modules—Contacts and CRM—as vertical slices. Users sign in, manage flat Contacts, run a single Opportunity pipeline with editable Stages, assign deals to themselves or others, and track todo/call/meeting Activities on Opportunities. Won is a Stage flag; Lost soft-archives the Opportunity. Odoo is reference only; no sync.

## User Stories

1. As a sales User, I want to sign in with email and password, so that only authenticated people use the CRM.
2. As a sales User, I want to stay signed in via a secure session cookie, so that I do not paste tokens into the browser.
3. As a sales User, I want to sign out, so that others cannot use my session on a shared machine.
4. As a sales User, I want to see who I am signed in as, so that I know which assignee defaults apply.
5. As a sales User, I want unauthenticated API calls to fail clearly, so that I know when my session expired.
6. As a sales User, I want a Contacts area in the nav, so that I can manage people and companies I sell to.
7. As a sales User, I want to create a Contact with only a name, so that I can capture someone quickly.
8. As a sales User, I want to mark a Contact as a person or company, so that I can tell individuals from organizations.
9. As a sales User, I want to optionally store email and phone on a Contact, so that I can reach them later.
10. As a sales User, I want to edit a Contact’s name, type, email, and phone, so that records stay accurate.
11. As a sales User, I want to list active Contacts, so that I can find who we already know.
12. As a sales User, I want to search Contacts by name, email, or phone, so that I can find a record without scrolling.
13. As a sales User, I want to archive a Contact instead of hard-deleting it, so that past Opportunities keep a valid reference.
14. As a sales User, I want archived Contacts hidden from the default list, so that the list stays usable.
15. As a sales User, I want a Pipeline area in the nav, so that I can work Opportunities.
16. As a sales User, I want to see Opportunities as columns by Stage (kanban), so that I understand pipeline health at a glance.
17. As a sales User, I want seeded Stages (New, Qualified, Proposition, Won), so that I can start selling without configuring first.
18. As a sales User, I want to rename and reorder Stages, so that the pipeline matches our process.
19. As a sales User, I want to mark which Stage means Won (`is_won`), so that winning a deal is unambiguous.
20. As a sales User, I want only one pipeline (no sales teams), so that v1 stays simple.
21. As a sales User, I want to create an Opportunity with a title, so that every deal has a clear name.
22. As a sales User, I want a new Opportunity to land in the first non-won Stage, so that I do not pick a Stage every time.
23. As a sales User, I want to be assigned to Opportunities I create by default, so that ownership is never empty.
24. As a sales User, I want to reassign an Opportunity to another User, so that handoffs are explicit.
25. As a sales User, I want assignee to always be required, so that every open deal has an owner.
26. As a sales User, I want to optionally link an Opportunity to a Contact, so that I can create a deal before the Contact exists.
27. As a sales User, I want to attach or change the Contact on an Opportunity later, so that Contact stays the source of truth (no denormalized contact fields on the deal).
28. As a sales User, I want optional notes on an Opportunity, so that I can capture context without another system.
29. As a sales User, I want to move an Opportunity between Stages, so that progress is visible on the board.
30. As a sales User, I want to mark an Opportunity Won by moving it to a Won Stage, so that closed-won is a pipeline outcome.
31. As a sales User, I want to mark an Opportunity Lost by archiving it (no Lost Stage), so that Lost deals leave the open board.
32. As a sales User, I want open pipeline views to hide archived Opportunities by default, so that Lost deals do not clutter the board.
33. As a sales User, I want to open an Opportunity detail page, so that I can edit fields and work Activities.
34. As a sales User, I want to pick a Contact from Contacts when linking, so that I do not invent a parallel customer record.
35. As a sales User, I want to add an Activity (todo, call, or meeting) on an Opportunity, so that I remember follow-ups.
36. As a sales User, I want each Activity to have a summary and due date, so that I know what to do and when.
37. As a sales User, I want Activity assignee to default to the Opportunity assignee, so that follow-ups land with the deal owner.
38. As a sales User, I want to reassign an Activity to another User, so that someone else can take the follow-up.
39. As a sales User, I want to mark an Activity done without deleting it, so that history remains on the Opportunity.
40. As a sales User, I want Activities only on Opportunities (not Contacts), so that CRM follow-ups stay pipeline-centered.
41. As a sales User, I want Stage settings UI, so that I can administer Stages without a developer.
42. As a sales User, I want login and app chrome outside Module internals, so that Contacts and CRM share one shell.
43. As a future Module author, I want Contacts exposed only via a public service API / public frontend exports, so that I can reuse Contacts without reaching into private tables or components.
44. As a future Module author, I want to register with one backend router include and one nav registry import, so that adding a Module does not rewrite the kernel.
45. As a developer, I want a single Alembic history with Module-authored revisions, so that Contacts and CRM tables migrate in order without separate databases.
46. As a developer, I want the shared kernel free of Contact/Opportunity tables, so that business domain stays in Modules.
47. As a developer, I want cookie auth assumed same-site or reverse-proxied, so that the SPA and API share a session without JWT.
48. As an implementer, I want list APIs to return `{ items, total }` with limit/offset, so that UIs can paginate simply.
49. As an implementer, I want unauthenticated requests to get 401 and validation failures 422, so that clients handle errors consistently.
50. As a product owner, I want no Lead entity in v1, so that we avoid Odoo’s dual lead/opportunity complexity.
51. As a product owner, I want no Odoo sync in v1, so that we own our data model and APIs.
52. As a product owner, I want single-tenant v1, so that we do not scope every row by company yet.

## Implementation Decisions

- Deliver inside `standalone-pos` as vertical-slice Modules (`contacts`, `crm`) plus a thin shared kernel; respect ADRs 0001–0004 (vertical slices, standalone not Odoo-coupled, Contacts owns Contact, cross-module public service API only).
- Backend: each Module has HTTP API, service, models, schemas, deps, and a public service surface for other Modules; shared app mounts routers under `/api/auth`, `/api/contacts`, `/api/crm`.
- Frontend: feature folders own real UI/routes/nav; thin TanStack file-route shells under app routes; nav assembled from each Module’s nav export via one shared registry; cross-feature imports only through each Module’s public index.
- Auth: first-party email/password; HTTP-only secure session cookies; login/logout/me; no JWT/SSO/RBAC beyond authenticated User in v1.
- Persistence: Postgres via SQLAlchemy; one Alembic chain; kernel migrations for User (and session store if DB-backed); Module-authored migrations for Contacts and CRM tables.
- Contact: flat; required name; `is_company` default false; optional email/phone; soft-archive via `active`; no parent hierarchy or address/VAT extras in v1.
- Stage: DB rows; seeded New → Qualified → Proposition → Won; admin-editable name/sequence/`is_won`; single pipeline.
- Opportunity: required title, stage, assignee (default current User); optional Contact FK and notes; Won = `is_won` Stage; Lost = `active=false`; no denormalized contact fields.
- Activity: FK to Opportunity only; type enum todo|call|meeting; summary, due date, assignee (default Opportunity assignee); complete sets `done=true` and retains row.
- API list envelope `{ items, total }` with `limit`/`offset`; FastAPI-style `detail` errors.
- UI: login; Contacts list/create/edit/archive; Pipeline kanban; Opportunity detail with Contact picker and Activities; Stage settings; shadcn via CLI.
- Implementation order: kernel → Contacts → CRM Stages/Opportunities → Activities → Stage admin → end-to-end smoke.
- Domain vocabulary from Standalone POS CONTEXT (Module, Contact, Opportunity, Stage, Activity, Assignment, User, public service API).

## Testing Decisions

- Good tests assert external behavior only (HTTP status, response bodies, cookies, observable state via API)—not private helpers, ORM internals, or UI component trees.
- **Primary seam:** mounted FastAPI app (HTTP TestClient or equivalent) covering auth cookie flow, Contacts CRUD/archive/search, Stages, Opportunities (create, assign, stage move, mark won/lost), and Activities (create, complete).
- **Secondary seam (when useful):** Contacts public service API as called by CRM (resolve/ensure Contact by id) so the cross-Module contract is fixed without going through HTTP.
- No requirement for separate low-level unit suites or frontend E2E for v1 acceptance; optional UI smoke may be added later against the same user journeys.
- Prior art: none in `standalone-pos` yet—greenfield; establish API integration tests next to the backend as the template for later Modules.

## Out of Scope

- Odoo live sync, shared Odoo DB, or faithful Odoo schema port
- Lead entity and lead→opportunity conversion
- Multi-company / multi-tenant row scoping
- Sales teams / multiple pipelines
- Tags, lost-reason catalog, revenue, probability/PLS, chatter, calendar, mail templates
- Contact hierarchy, address book extras, Activities on Contacts
- SSO/OAuth, JWT, roles/record rules beyond authenticated User
- Runtime plugin discovery, per-Module deployables, separate Alembic trees
- POS Module implementation (reuse of Contacts is future work)
- Data migration from an existing Odoo database

## Further Notes

- Wayfinder planning map and decision tickets live under `.scratch/modular-crm-port/`; detailed field/API sketches are in [handoff.md](./handoff.md).
- Odoo CRM concept inventory (reference): [research/odoo-crm-v1-concept-inventory.md](./research/odoo-crm-v1-concept-inventory.md).
- Glossary: `standalone-pos/CONTEXT.md`. System ADRs under `standalone-pos/docs/adr/`.
