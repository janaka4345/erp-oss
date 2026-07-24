# Odoo CRM v1 concept inventory

**Ticket:** [01-odoo-crm-v1-concept-inventory](../issues/01-odoo-crm-v1-concept-inventory.md)  
**Scope:** Concepts that touch standalone CRM v1 — Contact, Opportunity (pipeline record), Stage, Activity, Assignment/User — from Odoo CRM (+ mail.activity).  
**Lens:** Inform a standalone Opportunity-only v1 (no Lead entity), separate Contacts module, basic activities. Odoo is reference only.  
**Primary sources:** `addons/crm/`, `addons/mail/models/mail_activity*.py`, `odoo/addons/base/models/res_partner.py`.  
**Date:** 2026-07-24

---

## 1. Canonical concepts (Odoo → standalone glossary)

| Standalone glossary (`CONTEXT.md`) | Odoo model / field | Evidence |
| --- | --- | --- |
| **Contact** | `res.partner` | CRM depends on `contacts`; pipeline links via `crm.lead.partner_id` (`addons/crm/__manifest__.py`, `CrmLead.partner_id`) |
| **Opportunity** | `crm.lead` with `type='opportunity'` | Same model for Lead and Opportunity; discriminated by `type` Selection (`CrmLead.type`) |
| **Stage** | `crm.stage` via `crm.lead.stage_id` | Stages replaced historic `state` (`addons/crm/doc/stage_status.rst`; `CrmStage`) |
| **Activity** | `mail.activity` (+ `mail.activity.mixin` on `crm.lead`) | CRM inherits mixin; CRM only lightly extends `mail.activity` for calendar (`addons/crm/models/mail_activity.py`) |
| **Assignment** | `crm.lead.user_id` → `res.users` | Labeled “Salesperson”; default `env.user` (`CrmLead.user_id`) |
| **User** | `res.users` | Kernel identity; CRM only patches display name for team leader UX (`addons/crm/models/res_users.py`) |

**Important Odoo coupling not adopted in v1:** Lead vs Opportunity is one table (`crm.lead`) with `type ∈ {lead, opportunity}` and optional conversion (`convert_opportunity`). Standalone v1 maps only the opportunity half to **Opportunity**.

---

## 2. Relationship map (as implemented in Odoo)

```text
res.users  <—— user_id (assignment) ——  crm.lead  —— stage_id ——>  crm.stage
                                              |
                                              +—— partner_id ——>  res.partner
                                              |                      |
                                              |                      +—— parent_id / commercial_partner_id (company hierarchy)
                                              |
                                              +—— mail.activity.mixin.activity_ids ——>  mail.activity
                                                      (polymorphic: res_model + res_id)
                                                      activity.user_id ——> res.users
                                                      activity.activity_type_id ——> mail.activity.type
```

Also present in Odoo but **out of v1 charting scope** (optional / later): `crm.team` (`team_id`), `crm.tag`, `crm.lost.reason`, UTM mixin, calendar.event, probability / PLS scoring, recurring revenue, multi-company.

### Contact ↔ Opportunity

- `CrmLead.partner_id` is **optional** Many2one to `res.partner`, help text: “Linked partner (optional)” (`CrmLead.partner_id`).
- CRM extends partner with `opportunity_ids` / `opportunity_count` One2many filtered `type='opportunity'`, including child partners in hierarchy (`ResPartner` in `addons/crm/models/res_partner.py`).
- Lead/opportunity also **denormalizes** contact fields (`contact_name`, `partner_name`, `email_from`, `phone`, address, …) and syncs subsets from partner (`PARTNER_FIELDS_TO_SYNC`, `PARTNER_ADDRESS_FIELDS_TO_SYNC`, `_compute_*` on partner change). That denormalization exists largely because leads often exist *before* a partner is created — less necessary if Contacts is a first-class separate module and Opportunity always references Contact by id.

### Opportunity ↔ Stage

- `stage_id` Many2one `crm.stage`, `ondelete='restrict'`, stored, tracked; default via `_compute_stage_id` → `_stage_find` (first non-folded stage matching team domain) (`CrmLead.stage_id`, `_compute_stage_id`, `_stage_find`).
- Stages are ordered by `sequence`; seeded: New, Qualified, Proposition, Won (`addons/crm/data/crm_stage_data.xml`).
- Won is a **stage flag** `crm.stage.is_won`, not a separate status enum on the lead for pipeline columns.
- Lost is **not** a seeded stage: lost = archive (`active=False`) + `probability=0` (`CrmLead.action_set_lost`). Computed `won_status ∈ {won, lost, pending}` blends stage/probability/active (`_compute_won_status`).

### Opportunity ↔ User (Assignment)

- `user_id` Many2one `res.users`, default current user, domain internal users (`share=False`), tracked (`CrmLead.user_id`).
- Setting `user_id` sets `date_open` (“Assignment Date”) (`_compute_date_open`, `write` when user changes). Clearing user clears `date_open`.
- Batch round-robin assignment exists (`_handle_salesmen_assignment`) but is convert/merge tooling, not required for single-assignee v1.
- Record rule “Personal Leads”: salesman sees own + unassigned (`crm_rule_personal_lead` in `addons/crm/security/crm_security.xml`) — RBAC hint only; v1 charting deferred RBAC.

### Opportunity ↔ Activity

- `crm.lead` inherits `mail.activity.mixin` → `activity_ids` One2many to `mail.activity` via polymorphic `res_model`/`res_id` (`MailActivityMixin`).
- Activities are **document-linked**, not a CRM-specific table. Completing an activity archives/unlinks and posts a chatter message (`MailActivity._action_done` docstring/behavior).
- `res.partner` also inherits `mail.activity.mixin` (`addons/mail/models/res_partner.py`) — Odoo allows activities on contacts *and* opportunities. Charting says basic activities on the pipeline; hanging off Opportunity only is a v1 design choice (grilling ticket 04).

---

## 3. Field / behavior inventory for v1 sizing

Legend: **Must-have** = needed for pipeline-first Opportunity-only MVP informed by Odoo semantics. **Optional** = present in Odoo CRM but deferrable for standalone v1 given charting constraints.

### 3.1 Contact (`res.partner`) — owned by Contacts module

| Concept | Odoo evidence | v1 recommendation |
| --- | --- | --- |
| Display name | `ResPartner.name` (Char; partner name indexed) | **Must-have** |
| Person vs company | `is_company` (bool); UI `company_type` is interface-only (`_compute_company_type` / `_write_company_type`) | **Must-have** distinction (store as bool or equivalent) |
| Company hierarchy | `parent_id` → related company; `commercial_partner_id` rolls up to commercial entity (`_compute_commercial_partner`) | **Must-have** if person-under-company is in scope; else at least allow Contact without parent |
| Email / phone | `email`, `phone` | **Must-have** for sales follow-up (not required=True in Odoo) |
| Address | `street`, `street2`, `city`, `zip`, `state_id`, `country_id` | **Optional** for CRM v1 attach; useful for later POS |
| Job title / website / lang / VAT / tags | `function`, `website`, `lang`, `vat`, `category_id` | **Optional** |
| Soft delete | `active` | **Optional** (nice; Odoo uses it) |
| Partner as salesperson | `user_id` on partner (“The internal user in charge of this contact”) | **Optional** — distinct from Opportunity Assignment |

CRM-specific partner fields (`opportunity_ids`, counts) are CRM reverse relations — Contacts module should **not** own CRM tables; CRM queries Contacts by id (public service API).

### 3.2 Opportunity (`crm.lead` as opportunity)

| Concept | Odoo evidence | v1 recommendation |
| --- | --- | --- |
| Title | `name` Char **required=True**, label “Opportunity” | **Must-have** |
| Pipeline stage | `stage_id` → `crm.stage` | **Must-have** |
| Assigned user | `user_id` → `res.users` | **Must-have** (Assignment) |
| Linked contact | `partner_id` optional | **Must-have** FK to Contact id (Odoo allows null for lead capture; standalone may still allow null or require Contact — product choice) |
| Notes | `description` Html | **Optional** (useful MVP) |
| Expected close | `date_deadline` Date | **Optional** |
| Priority | `priority` Selection Low→Very High (`AVAILABLE_PRIORITIES`) | **Optional** |
| Active / archive | `active` | **Must-have** if adopting Odoo lost=archive; else need explicit Lost stage/status |
| Won/lost outcome | `won_status` computed; won via `is_won` stage + prob 100; lost via archive + prob 0 (`action_set_won` / `action_set_lost`) | **Must-have** outcome semantics (exact encoding is design choice) |
| Closed timestamp | `date_closed` | **Optional** |
| Assignment timestamp | `date_open` | **Optional** |
| Last stage change | `date_last_stage_update` | **Optional** |
| Type lead/opportunity | `type` Selection | **Omit** — Opportunity-only |
| Lead→opp conversion | `convert_opportunity`, wizards | **Omit** |
| Denormalized contact fields | `contact_name`, `partner_name`, `email_from`, `phone`, address sync | **Omit / optional** if Contact is source of truth |
| Expected revenue / MRR | `expected_revenue`, recurring_* | **Optional** (map fog already lists these) |
| Probability / PLS | `probability`, `automated_probability` | **Optional** (won can be stage-driven without % ) |
| Lost reason | `lost_reason_id` → `crm.lost.reason` | **Optional** |
| Tags / color / properties | `tag_ids`, `color`, `lead_properties` | **Optional** |
| Sales team | `team_id` → `crm.team` | **Omit** in v1 (charting) |
| Company / multi-company | `company_id` | **Omit** (single-tenant) |
| UTM / referred | utm mixin, `referred` | **Omit** |
| Calendar meetings | `calendar_event_ids` | **Omit** for basic activities |

### 3.3 Stage (`crm.stage`)

| Concept | Odoo evidence | v1 recommendation |
| --- | --- | --- |
| Name | `name` required, translated | **Must-have** |
| Order | `sequence` | **Must-have** |
| Won marker | `is_won` | **Must-have** (or equivalent terminal Won stage) |
| Fold empty columns | `fold` | **Optional** (kanban UX) |
| Rotting threshold | `rotting_threshold_days` | **Optional** |
| Requirements tooltip | `requirements` | **Optional** |
| Per-team stages | `team_ids` Many2many | **Omit** without sales teams |
| Color | `color` | **Optional** |
| Seeded pipeline | New → Qualified → Proposition → Won (`crm_stage_data.xml`) | **Reference set** — whether fixed seed vs admin-editable is map fog |

**Behaviors:**

- Default stage: first matching stage with `fold=False` (`_compute_stage_id` / `_stage_find`).
- Moving into won stage forces `active=True`, `probability=100` (`CrmLead.write`).
- Marking stage `is_won` recomputes lead probabilities (`CrmStage.write`).
- There is **no** default Lost stage in data XML; lost is archival.

### 3.4 Activity (`mail.activity` + types)

| Concept | Odoo evidence | v1 recommendation |
| --- | --- | --- |
| Link to record | `res_model` + `res_id` (polymorphic) | **Must-have** as FK to Opportunity in v1 (narrower than Odoo) |
| Type | `activity_type_id` → `mail.activity.type` | **Must-have** (even if small enum: todo/call/meeting) |
| Summary | `summary` Char | **Must-have** (or derive from type) |
| Due date | `date_deadline` Date **required** | **Must-have** |
| Assignee | `user_id` → `res.users` | **Must-have** for “basic follow-ups” |
| Note / feedback | `note` Html, `feedback` Text | **Optional** |
| Done semantics | `_action_done`: archive activity + post message; optional chain next type | **Must-have** complete/cancel; **omit** chatter post & chaining |
| State | computed overdue/today/planned/done from deadline | **Optional** (derivable) |
| Attachments / mail templates / plans | attachment_ids, mail.activity.plan | **Omit** |
| Seeded types | Email, Call, Meeting, To-Do, Document, Exception (`mail_activity_type_data.xml`) | **Reference**; v1 can seed Call / Meeting / To-Do |

CRM override of `MailActivity.action_create_calendar_event` only bridges to opportunity meeting defaults — **omit** with calendar.

### 3.5 Assignment / User

| Concept | Odoo evidence | v1 recommendation |
| --- | --- | --- |
| Opportunity.assignee | `crm.lead.user_id` | **Must-have** |
| Default assignee | `default=lambda self: self.env.user` | **Must-have** behavior candidate |
| Unassigned allowed | yes (False); personal rule includes unassigned | Product choice |
| Activity assignee | `mail.activity.user_id` | **Must-have** (may default to Opportunity assignee) |
| Sales teams / round-robin / leader badge | `crm.team`, `_handle_salesmen_assignment`, `ResUsers` display patch | **Omit** |

---

## 4. Must-have vs optional summary (standalone v1)

### Must-have concepts & behaviors

1. **Contact** as separate module entity (person/company, name, email/phone; optional parent company).
2. **Opportunity** as sole pipeline record: title, stage, assigned User, optional/required Contact id, notes optional.
3. **Stage** ordered list with at least one **Won** terminal; default stage on create; stage changes drive pipeline UI.
4. **Won / Lost outcomes** with clear semantics (Odoo: Won = won-stage; Lost = inactive + zero probability — standalone may use Lost stage instead of archive, but must not invent Lead conversion).
5. **Activity** on Opportunity: type, summary, due date, assignee, mark done.
6. **Assignment** = Opportunity → User (kernel User), defaulting to current user.

### Optional / defer

- Lead type, conversion, merge, duplicate engines, PLS probability.
- Sales teams / multi-pipeline / team-scoped stages.
- Tags, lost reasons, expected revenue, recurring plans, priority, UTM.
- Denormalized partner fields on Opportunity; partner↔opportunity bidirectional sync.
- Chatter, mail templates, activity plans/chaining, calendar meetings, rotting, fold colors.
- Multi-company, IAP enrich, digest, website CRM.

---

## 5. Implications for blocked grilling tickets (not resolved here)

- **02 Contact v1 shape:** Prefer Contacts owning identity fields; CRM holds Contact id only. Person/company + `parent`/`commercial` pattern is the Odoo precedent.
- **03 Opportunity & Stage:** Prefer Opportunity-only fields from §3.2 must-haves; decide Lost = archive vs Lost stage; decide seeded vs configurable stages (map fog).
- **04 Activity v1:** Prefer Opportunity-scoped activities with types ≈ To-Do/Call/Meeting; drop polymorphic mail.activity and chatter completion side effects unless needed later.

---

## 6. Source index

| Path | Symbols / records |
| --- | --- |
| `addons/crm/__manifest__.py` | depends: `mail`, `contacts`, `sales_team`, … |
| `addons/crm/models/crm_lead.py` | `CrmLead`, `PARTNER_FIELDS_TO_SYNC`, `type`, `user_id`, `stage_id`, `partner_id`, `_compute_stage_id`, `_compute_won_status`, `action_set_won`/`lost`, `convert_opportunity`, `_handle_salesmen_assignment` |
| `addons/crm/models/crm_stage.py` | `CrmStage`, `AVAILABLE_PRIORITIES`, `is_won`, `sequence` |
| `addons/crm/data/crm_stage_data.xml` | `stage_lead1`…`4` (New…Won) |
| `addons/crm/models/res_partner.py` | `opportunity_ids`, `opportunity_count` |
| `addons/crm/models/mail_activity.py` | calendar bridge override |
| `addons/crm/models/crm_lost_reason.py` | `CrmLostReason` |
| `addons/crm/security/crm_security.xml` | `group_use_lead`, `crm_rule_personal_lead` |
| `addons/crm/doc/stage_status.rst` | stage replaces state; `date_open` = assignment |
| `addons/mail/models/mail_activity.py` | `MailActivity` fields, `_action_done` |
| `addons/mail/models/mail_activity_mixin.py` | `MailActivityMixin.activity_ids` |
| `addons/mail/models/mail_activity_type.py` | `MailActivityType` |
| `addons/mail/data/mail_activity_type_data.xml` | Call, Meeting, To-Do, … |
| `addons/mail/models/res_partner.py` | partner + `mail.activity.mixin` |
| `odoo/addons/base/models/res_partner.py` | `name`, `is_company`, `parent_id`, `commercial_partner_id`, address, email, phone |

---

## 7. Fog graduation

No new sharp tickets created. Existing issues **02–04** already ask the product decisions this inventory informs; map “Not yet specified” still covers stages configurability, tags/lost reasons/revenue, and RBAC.
