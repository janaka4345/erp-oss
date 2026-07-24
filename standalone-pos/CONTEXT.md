# Standalone POS

Modular FastAPI + React application shell. Business capabilities land as vertical-slice modules; CRM is the first.

## Language

### Platform

**Module**:
A vertical-slice feature package on backend and frontend (API, service, models, UI, routes) that registers into the app without editing other modules' internals.
_Avoid_: plugin (unless runtime discovery is meant), addon, app

**Shared kernel**:
Cross-cutting platform code every module may use: config, DB session, auth/User, HTTP app composition, design system.
_Avoid_: core domain, platform domain, shared business models

**Public service API**:
The functions/types a Module exposes for other Modules to call in-process. Callers must not touch another Module's private models, tables, or components.
_Avoid_: internal HTTP, shared table access

### People & access

**User**:
An authenticated person who can sign in and be assigned work. Owned by the shared kernel; v1 uses cookie sessions (email/password).
_Avoid_: partner, contact, salesperson (as the identity record)

**Contact**:
A person or company the business sells to or tracks. Owned by the Contacts module; referenced by id from other modules. v1 is flat (no parent hierarchy); distinguished by `is_company`.
_Avoid_: partner, customer, account, res.partner

### CRM

**Opportunity**:
The single pipeline record for a potential sale, moving through Stages. There is no separate Lead entity in v1. Assignee is required; Contact is optional; Lost is soft-archive, not a Stage.
_Avoid_: lead, deal (as the canonical type name)

**Stage**:
A named, ordered, admin-editable step in the Opportunity pipeline. Won is a Stage with `is_won`; Lost is not a Stage.
_Avoid_: state, status (when meaning pipeline column)

**Activity**:
A lightweight follow-up on an Opportunity only (todo, call, or meeting): summary, due date, assignee; completion is `done=true` without chatter.
_Avoid_: chatter message, mail.activity (unless referring to Odoo)

**Assignment**:
Linking an Opportunity to a User responsible for it. Required; defaults to the current User.
_Avoid_: salesman, salesperson_id (prefer assigned User)
