# Standalone POS

Modular FastAPI + React product shell. Business capabilities ship as modules; CRM is the first. Odoo is a behavioral reference only — not part of the runtime.

## Language

**Platform Kernel**:
The shared foundation other modules depend on (seams, auth/users, and cross-cutting capabilities the product treats as infrastructure rather than a single business app).
_Avoid_: Core, base, framework (when meaning this product layer)

**Module**:
A vertical business capability with its own backend and frontend feature surface that plugs into the Platform Kernel.
_Avoid_: App, addon, plugin (unless referring to Odoo)

**CRM**:
The sales-pipeline Module that tracks leads and opportunities through stages to a win or loss — the first business Module in this product.
_Avoid_: Pipeline app, sales CRM (as a product name)

**Contact**:
A person or organization the business deals with (customer, prospect, vendor, or other party).
_Avoid_: Partner, res.partner, account (when meaning this party)

**Lead**:
An unqualified sales inquiry before it is confirmed as an opportunity.
_Avoid_: Prospect (when meaning the CRM record type)

**Opportunity**:
A qualified deal being worked through the pipeline toward a win or loss.
_Avoid_: Deal (as the record type name), ticket

**Stage**:
A named step in the opportunity pipeline.
_Avoid_: Status (when meaning pipeline position), column

**Sales Team**:
A group of users that share a commercial pipeline and assignment target — owned by its own Module, not by CRM.
_Avoid_: CRM team (as the owning concept), squad

**Activity**:
A scheduled next action on a business record (call, meeting follow-up, todo) with a due date and assignee.
_Avoid_: Task (when meaning this CRM/mail concept), todo (as the type name)

**Chatter**:
The per-record history of notes and messages attached to a business record.
_Avoid_: Thread, mail.thread, audit log (when meaning this feed)

**Company**:
A legal or operating entity within a deployment that scopes records, teams, and access — a Platform Kernel concept.
_Avoid_: Tenant (when meaning this Odoo-like company), organization (as the record type)
