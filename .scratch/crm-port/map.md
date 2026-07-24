# Wayfinder map: CRM port build-ready spec

Labels: `wayfinder:map`

## Destination

A **build-ready specification** for `standalone-pos` that freezes (1) a **day-one module list** for the Platform Kernel and sibling Modules CRM needs, and (2) a **CRM feature/behavior parity inventory** against Odoo’s `crm` app — enough that implementers can build without further major product or architecture decisions. React UX may diverge; Odoo is reference-only at runtime.

## Notes

- **Domain**: Standalone POS (`standalone-pos/CONTEXT.md`); Odoo CRM under `addons/crm` is behavioral reference only (`odoo/CONTEXT.md`, CONTEXT-MAP).
- **Skills**: `/grilling`, `/domain-modeling`, `/research`; vertical-slice layout for app code (`.cursor/rules/vertical-slice-architecture.mdc`).
- **Already oriented (charting)**: Feature/behavior parity (not UI clone); Platform Kernel = auth/users/ACL + module seams + Contacts + Activities + Chatter + Company (multi-company); day-one Modules also include **Sales Team**, **Calendar**, **CRM**; cross-module integration = public services + domain events + kernel registry hooks; parity surface = `addons/crm` (not `crm_*` satellites).
- **In progress**: charting deferred full email transport; that deferral is being revisited in [Day-one mail, aliases, and document mixins](issues/09-day-one-mail-aliases-mixins.md) — mail-centric CRM (aliases, gateway, compose, document mixins) required from day one unless that ticket scopes otherwise.
- **From dependency research**: phone format/normalize folds into Kernel/Contacts (no separate phone Module); Odoo `resource` omitted from day-one contracts; Sales privilege ladder owned by Sales Team Module (CRM consumes + adds CRM-only feature groups); CRM team assignment/flags via Sales Team **extension point** / CRM team profile — not writing team internals; UTM **catalog surface** required even if ownership undecided; digest not required for core pipeline if deferred.
- **From parity inventory**: CRM-owned checklist skeleton is in research 01 §4 (Lead/Opportunity pipeline, Stages, assignment, convert/merge, win/lose, revenue/MRR, PLS, forecast/reports, settings, **spreadsheet import template**); Lead+Opportunity may be one entity with type discriminant; team alias / mass-mail / compose ownership of day-one mail is under [Day-one mail, aliases, and document mixins](issues/09-day-one-mail-aliases-mixins.md).
- **Spec lives** under `.scratch/crm-port/` once assembled (exact shape is a ticket).
- **Research write-ups**: [01 parity inventory](research/01-crm-parity-inventory.md), [02 dependency contracts](research/02-crm-dependency-contracts.md).

## Decisions so far

- [Odoo CRM behavioral parity inventory](issues/01-crm-parity-inventory.md) — Lead/Opportunity pipeline behaviors owned by CRM; Contacts/Chatter/Activities/Calendar/Sales Team/UTM/Company-ACL as external contracts (`crm_*` excluded)
- [CRM dependency contracts from kernel and siblings](issues/02-crm-dependency-contracts.md) — Day-one CRM needs public Contacts, Chatter+Activities, Company/ACL/registry, Sales Team, Calendar, and UTM surfaces; CRM must not reach sibling internals.

## Not yet specified

- Exact **Company ↔ user** membership and ACL rule shapes (ticket [Auth, ACL, and Company model for the kernel](issues/04-auth-acl-company-model.md) owns the decision; research lists minimum: current company, user company set, record company, multi-company domain helper).
- How far **Calendar** parity goes past “meetings on lead/opportunity” (recurrence, attendees UX, reminders) — day-one contract floor is already documented in research 02 §5.2.
- **UTM / campaign** and **digest** placement and fidelity (ticket [UTM, digest, and in-CRM analytics ownership](issues/05-utm-digest-analytics-ownership.md) — now unblocked).
- Fidelity bar for **PLS / lead scoring**, **recurring revenue**, and forecasting reports inside `crm` (same ticket 05).
- Concrete **auth** mechanism (local passwords, OIDC, session vs JWT).
- Persistence choice and migration story (empty `standalone-pos/database/` today).
- Frontend Module discovery (route registration, nav contribution via registry) — partially owned by [Cross-module integration contract for the spec](issues/03-cross-module-integration-contract.md) / [Backend and frontend Module packaging conventions](issues/07-module-packaging-conventions.md).
- Whether the assembled spec is one `spec.md` or a small set of linked docs ([Spec artifact shape and exit checklist format](issues/06-spec-artifact-shape.md)).

## Out of scope

- Runtime coupling to Odoo (shared DB, RPC, live sync).
- Pixel / OWL UI clone of Odoo CRM.
- Odoo `crm_*` satellite apps (SMS, IAP enrich, livechat, event bridges, etc.) as day-one parity.
- Import/migration bridge from an existing Odoo database (separate effort unless destination is redrawn). Spreadsheet import of Leads/Opportunities is **in** the CRM parity inventory, not this exclusion.
- ~~Full email transport stack deferred~~ — superseded; see [Day-one mail, aliases, and document mixins](issues/09-day-one-mail-aliases-mixins.md) (pending).
