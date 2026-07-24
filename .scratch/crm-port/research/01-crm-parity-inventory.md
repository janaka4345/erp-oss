# Odoo CRM behavioral parity inventory (`addons/crm`)

**Question:** What user-visible capabilities and workflows must a standalone CRM parity checklist cover for Odoo’s `addons/crm` application, with dependency behaviors called out as external contracts?

**Scope:** Product surface = `addons/crm` only. Satellite `crm_*` addons are out of scope. Vocabulary follows `standalone-pos/CONTEXT.md` (Lead, Opportunity, Stage, Contact, Activity, Chatter, Company, Sales Team).

**Primary sources:** this repo’s `addons/crm` (manifest, models, wizards, security, menus, reports, data) and declared dependency modules as contracts.

---

## 1. Product surface and owned models

`addons/crm` is an installable application (`application: True`) that tracks Leads/Opportunities through Stages toward win or loss.

**Declared depends** (`addons/crm/__manifest__.py`):

| Dependency | Role for CRM |
|---|---|
| `sales_team` | Sales Team, membership, ACL groups, tags (`crm.tag`) |
| `mail` | Chatter, Activities, activity plans/types, aliases, subtypes |
| `calendar` | Meetings linked to Opportunities |
| `contacts` | Contact (`res.partner`) UX / menus |
| `utm` | Campaign / medium / source attribution |
| `digest` | KPI digest emails |
| `phone_validation` | Phone sanitization / quality |
| `resource` | Scheduling primitives used via calendar stack |
| `base_setup` | Settings shell |
| `web_tour` | Cloud UI helpers (not a CRM domain feature) |

**CRM-owned models** (parity checklist items under CRM Module ownership):

| Model | Source | Purpose |
|---|---|---|
| `crm.lead` | `models/crm_lead.py` | Unified Lead **and** Opportunity record (`type` discriminant) |
| `crm.stage` | `models/crm_stage.py` | Pipeline Stages |
| `crm.lost.reason` | `models/crm_lost_reason.py` | Lost-reason catalog |
| `crm.recurring.plan` | `models/crm_recurring_plan.py` | Recurring-revenue plan (months) |
| `crm.lead.scoring.frequency` | `models/crm_lead_scoring_frequency.py` | PLS frequency table |
| `crm.lead.scoring.frequency.field` | same | Configurable PLS field set |
| `crm.activity.report` | `report/crm_activity_report.py` | Activity analysis SQL view |

**CRM extends (not owns):** `crm.team`, `crm.team.member`, `res.partner`, `res.users`, `res.config.settings`, `calendar.event`, `mail.activity`, `utm.campaign`, `digest.digest`, `ir.config_parameter`.

**Default Stage seed** (`data/crm_stage_data.xml`): New → Qualified → Proposition → Won (`is_won`).

---

## 2. EXTERNAL CONTRACTS (not CRM-owned features)

These behaviors are required by CRM but belong to other Modules / Platform Kernel. Parity checklist must assume they exist as contracts; do not re-implement them inside CRM.

### 2.1 Contacts

**Sources:** depends `contacts`; `models/res_partner.py`; menu `res_partner_menu_customer` → `base.action_partner_form`; ACL rows on `res.partner` in `security/ir.model.access.csv`.

CRM requires:

- CRUD / search of Contact persons and companies (`res.partner`).
- Commercial entity / parent hierarchy (`commercial_partner_id`, `parent_id`, `is_company`).
- Contact address, email, phone, website, language fields used when linking or creating from a Lead/Opportunity.
- Contact form affordance: opportunity count + “view Opportunities” for that Contact and children (`opportunity_count`, `action_view_opportunity`).

CRM-owned glue (still checklist under CRM): link `partner_id` on Lead/Opportunity; create Contact from Lead conversion (`_create_customer`, `_prepare_customer_values`); sync email/phone updates when Contact is linked.

### 2.2 Chatter / messaging / followers

**Sources:** `crm.lead` inherits `mail.thread.cc`, `mail.thread.blacklist`, `mail.thread.phone`, `mail.tracking.duration.mixin`; subtypes in `data/mail_message_subtype_data.xml`.

CRM requires (mail Module / Kernel):

- Per-record Chatter: notes, messages, followers, attachments.
- Tracking subtypes for create / Stage change / won / lost / restored (and Sales Team parent subtypes via `team_id`).
- Blacklist / bounce handling on email fields.
- Email compose / mass mail actions on leads (`action_lead_mail_compose`, `action_lead_mass_mail` in `views/crm_lead_views.xml`).
- **Inbound alias → record creation** is a mail/alias contract; CRM wires Sales Team aliases to create `crm.lead` (`crm.team` + `mail.alias.mixin`, `message_new`).

**Deferred by map (not day-one parity as full product):** full outbound/inbound mail transport stack beyond Chatter/notes. Alias-to-Lead creation and reply-to via team alias remain behavioral contracts to decide later.

### 2.3 Activities

**Sources:** `mail.activity.mixin` on `crm.lead`; menus under Configuration → Activities; `views/mail_activity_plan_views.xml`; `models/mail_activity.py`.

CRM requires:

- Schedule / complete / reschedule Activities on Lead/Opportunity with type, due date, assignee.
- Activity types configurable for sales (`sales_team.mail_activity_type_action_config_sales`).
- Activity Plans for model `crm.lead` (manager-managed; record rules in `security/crm_security.xml`).
- “My Activities” worklist (`crm_lead_action_my_activities`).
- Creating a calendar meeting from an Activity carries Opportunity context (`mail.activity.action_create_calendar_event` override).

### 2.4 Calendar (meetings)

**Sources:** depends `calendar`; `models/calendar.py`; `action_schedule_meeting` / `log_meeting` on `crm.lead`; merge reassigns `calendar.event`.

CRM requires:

- Create/view meetings linked to an Opportunity (`calendar.event.opportunity_id`).
- Schedule meeting from Opportunity (attendees default to user + Contact).
- Meeting creation logs onto Opportunity Chatter when no Activity already linked.
- On merge, calendar events move to surviving record.

**Out of CRM ownership:** recurrence, attendees UX, reminders — calendar Module concerns (map still lists Calendar fidelity as unspecified).

### 2.5 Sales Team

**Sources:** depends `sales_team`; CRM extends `models/crm_team.py`, `models/crm_team_member.py`; menus for Teams / Sales Teams / Team Members.

CRM requires from Sales Team Module:

- Sales Team entity, membership, team leader, multi-team membership setting (`sales_team.membership_multi`).
- ACL groups: `group_sale_salesman`, `group_sale_salesman_all_leads`, `group_sale_manager` (`addons/sales_team/security/sales_team_security.xml`).
- Tags catalog `crm.tag` (CRM uses M2M `tag_ids`; config menu points at `sales_team.sales_team_crm_tag_action`).
- Default team resolution for a salesperson (`_get_default_team_id` used in convert/merge wizards).

CRM-owned extensions on Sales Team (checklist under CRM integration with that Module):

- `use_leads` / `use_opportunities` toggles.
- Team email alias → Lead/Opportunity creation defaults.
- Rule-based assignment: team/member domains, capacity, opt-out, allocate + assign (`_allocate_leads`, `_assign_and_convert_leads`, cron `ir_cron_crm_lead_assign`).
- Team-scoped Stage domain; team-defined Lead properties (`lead_properties_definition`).
- Unassigned / monthly assignment counters on team and member.

### 2.6 UTM / campaigns

**Sources:** `utm.mixin` on `crm.lead`; `models/utm.py`; `views/utm_campaign_views.xml`.

CRM requires:

- Campaign, medium, source fields on Lead/Opportunity.
- Campaign smart button / count → list of related Leads/Opportunities.

CRM does not own UTM master data CRUD beyond linking and counting.

### 2.7 Company / multi-company + ACL

**Sources:** `company_id` on `crm.lead`; rules in `security/crm_security.xml`; `check_company` on user/team/partner.

CRM requires:

- Company scoping of records (`crm_lead_company_rule`: `company_id in company_ids + [False]`).
- User Company membership and active Companies (Kernel).
- Sales ACL groups (from Sales Team) plus CRM personal-vs-all Lead rules:
  - Salesperson: personal Leads (`user_id = me or False`).
  - All Leads group: unrestricted domain.
  - Same pattern on `crm.activity.report`.
- Model ACL matrix in `security/ir.model.access.csv` (salesman vs manager create/write/unlink on Lead, Stage, lost reasons, recurring plans, calendar events, etc.).
- Feature groups: `crm.group_use_lead`, `crm.group_use_recurring_revenues`.

### 2.8 Digest

**Sources:** depends `digest`; `models/digest.py`; `data/digest_data.xml`.

CRM requires digest Module to render KPIs: new Leads created; Opportunities won. Tips referencing team aliases / IAP are marketing; IAP tips are not parity for day-one CRM.

### 2.9 Phone validation

CRM relies on sanitized phone / quality state (`phone_sanitized`, `phone_state`) from `phone_validation` / `mail.thread.phone` for duplicate detection and PLS fields.

---

## 3. CRM-owned feature / behavior inventory

User-visible capabilities and workflows. UI widgets (kanban chrome, rainbow man animation details, OWL components) are out of scope unless they encode a workflow.

### 3.1 Lead vs Opportunity lifecycle

**Sources:** `crm.lead.type`; settings `group_use_lead`; menus `crm_menu_leads`, pipeline actions in `views/crm_lead_views.xml` / `views/crm_menu_views.xml`.

| Behavior | Notes |
|---|---|
| Dual record type | Single model; `type ∈ {lead, opportunity}`. Default type depends on “use Leads” group. |
| Lead list (optional) | Top-level **Leads** menu when `group_use_lead`. |
| My Pipeline | Opportunities for current user / team context (`action_your_pipeline`). |
| Team pipelines | Sales → Teams → team-scoped pipeline. |
| Customers menu | Opens Contacts (external). |
| Convert Lead → Opportunity | Wizard `crm.lead2opportunity.partner`: convert or merge duplicates; create or link Contact; assign salesperson + Sales Team (`wizard/crm_lead_to_opportunity.py`). |
| Mass convert | `crm.lead2opportunity.partner.mass`: multi-Lead convert, optional dedupe merge, round-robin salespersons (`wizard/crm_lead_to_opportunity_mass.py`). |
| Conversion stamps | `date_conversion`; Stage assigned if missing (`convert_opportunity`). |
| Email gateway create | `message_new` creates Lead/Opportunity without forcing salesperson; may auto-assign within team (`_assign_userless_lead_in_team`). |

### 3.2 Pipeline Stages

**Sources:** `models/crm_stage.py`; config menu Stages; `_stage_find`, `_read_group_stage_ids`.

| Behavior | Notes |
|---|---|
| Ordered Stages | `sequence`, name, color, fold-in-pipeline. |
| Team-scoped Stages | `team_ids` empty = global; else limited to those Sales Teams. |
| Won Stage | `is_won`; Opportunities in won Stage forced to probability 100. |
| Stage requirements text | Internal requirements tooltip. |
| Rotting | Per-Stage `rotting_threshold_days` highlights stale Opportunities (mixin fields `is_rotting` / `rotting_days`). |
| Duration in Stage | `mail.tracking.duration.mixin` on `stage_id`. |
| Move through Stages | Write `stage_id`; Chatter subtype Stage Changed. |

### 3.3 Assignment and ownership

| Behavior | Notes |
|---|---|
| Salesperson + Sales Team | `user_id`, `team_id` with company checks; team computed from user when appropriate. |
| Manual reassignment | Form/list edits; merge/convert wizards. |
| Round-robin assign | `_handle_salesmen_assignment`. |
| Rule-based assignment (optional) | Setting `crm.lead.auto.assignment`; team/member domains + monthly capacity; allocate unassigned Leads to teams then assign members; cron or manual (`crm.team._cron_assign_leads`, `action_assign_leads`). |
| Assignment delay / batch params | `crm.assignment.delay`, `crm.assignment.commit.bundle` (config parameters). |

### 3.4 Contact linkage and customer data on the record

| Behavior | Notes |
|---|---|
| Link Contact | `partner_id`; optional company Contact UX field. |
| Inline contact fields | Contact name, company name, job, email, phone, website, language, address — computed from Contact when set, editable/stored. |
| Quality flags | `email_state`, `phone_state`. |
| Create Contact on convert | From Lead fields; optional parent company. |
| Update Contact from Lead | Partner email/phone update flags when values diverge. |

### 3.5 Revenue, priority, tags, properties, UTM fields

| Behavior | Notes |
|---|---|
| Expected revenue | Monetary; prorated by probability. |
| Recurring revenue (optional) | `group_use_recurring_revenues`; plan + amount → MRR / prorated MRR (`crm.recurring.plan`). |
| Priority | Low → Very High. |
| Tags | Classify Lead/Opportunity (`crm.tag`). |
| Team Lead properties | Dynamic properties definition on Sales Team. |
| Expected closing | `date_deadline`. |
| Referred by / notes | `referred`, HTML `description`. |
| UTM fields | Campaign / medium / source (external master data). |
| Company | `company_id` (external Company contract). |

### 3.6 Win / lose / restore / archive

**Sources:** `action_set_won`, `action_set_lost`, `action_restore`, wizard `crm.lead.lost`; `won_status` compute.

| Behavior | Notes |
|---|---|
| Won | Move to appropriate won Stage; probability 100; `won_status=won`. |
| Lost | Archive + probability 0; optional lost reason + closing note to Chatter; `won_status=lost`. |
| Lost reasons | Configurable catalog; default seeds (Too expensive, skills, stock). |
| Restore | Unarchive lost record and realign probability to automated. |
| Unarchive (non-lost) | Clears lost reason; recomputes probabilities. |
| Won/lost email actions | HTTP routes `/lead/case_mark_won`, `/lead/case_mark_lost`, `/lead/convert` (`controllers/main.py`) — tokenized mail actions. |

### 3.7 Merge and duplicate management

**Sources:** `merge_opportunity`, wizard `crm.merge.opportunity`; `_get_lead_duplicates`; `_compute_potential_lead_duplicates`.

| Behavior | Notes |
|---|---|
| Merge Leads/Opportunities | Survivorship merge (max batch); transfers Chatter history, attachments, meetings, followers; assigns user/team. |
| Duplicate detection (convert) | By Contact and/or normalized email. |
| Potential duplicates UX | Domain email / sanitized phone / commercial entity matches; open list action. |
| Dedup during auto-assignment | Allocate path merges duplicates before assigning. |

### 3.8 Predictive Lead Scoring (PLS)

**Sources:** `crm_lead.py` PLS section; `crm.lead.scoring.frequency*`; wizard `crm.lead.pls.update`; cron `website_crm_score_cron` in `data/crm_lead_prediction_data.xml`; settings fields.

| Behavior | Notes |
|---|---|
| Automated probability | Naive Bayes over Stage + configured fields, frequencies per Sales Team. |
| Manual vs automated probability | User can override; can reset to automated. |
| Live frequency update | On win/lose transitions. |
| Rebuild / recompute | Admin wizard or cron rebuilds table and recomputes active probabilities. |
| Configurable fields & start date | Defaults: phone/email quality, state, country, source, language, tags. |

Fidelity bar for PLS remains open in the map; inventory still lists it as in-app CRM behavior.

### 3.9 Meetings (CRM side of calendar contract)

Schedule / reschedule meetings from Opportunity; display next/last meeting label; log meeting to Chatter.

### 3.10 Activities (CRM side)

My Activities menu; Activity Plans for Leads; Activity analysis report (see reporting).

### 3.11 Reporting and forecast

**Sources:** menus under Reporting; `report/crm_opportunity_report_views.xml`; `report/crm_activity_report*`; forecast actions in `crm_lead_views.xml`.

| Behavior | Notes |
|---|---|
| Forecast | Opportunities by expected closing / revenue (forecast kanban/graph/pivot/list). |
| Pipeline analysis | Pivot/graph on Opportunities (stage, prorated revenue, dates, team, user, UTM, company, lost reason, …). |
| Leads analysis | Same when Leads enabled. |
| Activities analysis | SQL view joining Chatter activity messages to Leads (`crm.activity.report`). |

### 3.12 Configuration surface

**Sources:** `models/res_config_settings.py`; `views/res_config_settings_views.xml`; config menus.

| Setting / config | Behavior |
|---|---|
| Enable Leads | Implies `group_use_lead`; syncs team `use_leads`. |
| Enable recurring revenues | Implies recurring group + plans menu. |
| Multi Teams | Proxies `sales_team.membership_multi`. |
| Rule-based assignment | Enable + manual vs cron interval; “Assign Leads” action. |
| PLS fields / start date | Predictive scoring configuration. |
| Stages / Tags / Lost Reasons / Recurring Plans | Catalog management. |
| Sales Teams / Members | Via Sales Team actions. |
| Activity Types / Plans | Via mail + sales_team actions. |

**Settings toggles for satellite modules** (`module_crm_iap_mine`, `module_crm_iap_enrich`, `module_website_crm_iap_reveal`, `module_partnership`) are **not** parity items for `addons/crm` (excluded satellites).

### 3.13 Import

`get_import_templates` exposes an XLS template for Leads & Opportunities; empty **Import & Synchronize** menu parent exists (`menu_import_crm`). Treat as “import Leads/Opportunities from spreadsheet template” capability, not a full Odoo DB migration bridge.

### 3.14 Digest KPIs (CRM contribution)

New Leads and Opportunities Won KPIs on digest (external digest delivery).

---

## 4. Parity checklist outline (CRM Module vs contracts)

Use this as the checklist skeleton for the build-ready spec.

### A. CRM Module must implement

1. Lead + Opportunity as one pipeline entity with type discriminant (or equivalent dual types with conversion).
2. Stage catalog (ordered, team-scoped, won flag, fold, rotting threshold, requirements).
3. Pipeline workflows: create, stage move, assign salesperson/team, priority, tags, properties, revenue/MRR, deadline, company scope.
4. Optional Lead qualification gate (Leads menu + convert / mass convert).
5. Win / lose / restore / archive with lost reasons and closing notes into Chatter.
6. Merge + duplicate detection (email/phone/commercial entity).
7. Contact link/create/update during convert and form edit.
8. Sales Team integration hooks: use_leads/use_opportunities, aliases→create, assignment domains/capacity/cron.
9. PLS automated probability (or explicitly defer with map decision).
10. Recurring revenue plans (optional feature flag).
11. Reporting: forecast, pipeline, leads, activities analysis.
12. CRM settings corresponding to groups and assignment/PLS toggles (excluding IAP satellites).
13. Import template for Leads/Opportunities.

### B. External contracts CRM consumes

1. **Contacts** — person/company Contact master + hierarchy.
2. **Chatter** — notes/messages/followers/attachments/tracking subtypes (email transport deferred per map).
3. **Activities** — types, scheduling, plans on CRM records.
4. **Calendar** — meetings on Opportunities.
5. **Sales Team** — teams, members, tags, salesman ACL groups.
6. **UTM** — campaign/medium/source masters + link fields.
7. **Company + ACL** — multi-company record rules; user↔company; personal vs all-leads visibility.
8. **Digest** — KPI delivery channel (optional for day-one).
9. **Phone validation** — sanitized phone / quality for matching & scoring.

---

## 5. Explicit non-goals for this inventory

- Any `crm_*` satellite (IAP enrich/mine, SMS, livechat, website form bridges beyond alias, etc.).
- Pixel/OWL UI parity (kanban widgets, rainbow-man presentation, forecast graph JS).
- Runtime coupling to Odoo.
- Full mail server product (inbound/outbound) beyond Chatter + team alias contract noted above.
- Odoo DB migration bridge.

---

## 6. Key source index

| Area | Paths |
|---|---|
| Manifest / depends | `addons/crm/__manifest__.py` |
| Core Lead/Opportunity | `addons/crm/models/crm_lead.py` |
| Stages | `addons/crm/models/crm_stage.py`, `data/crm_stage_data.xml` |
| Sales Team extensions | `addons/crm/models/crm_team.py`, `crm_team_member.py` |
| Wizards | `addons/crm/wizard/crm_lead_*.py`, `crm_merge_opportunities.py` |
| Security | `addons/crm/security/crm_security.xml`, `ir.model.access.csv` |
| Menus | `addons/crm/views/crm_menu_views.xml` |
| Lead actions/views | `addons/crm/views/crm_lead_views.xml` |
| Reports | `addons/crm/report/crm_activity_report.py`, `crm_*_report_views.xml` |
| Settings | `addons/crm/models/res_config_settings.py` |
| Controllers | `addons/crm/controllers/main.py` |
| Subtypes / crons | `data/mail_message_subtype_data.xml`, `data/ir_cron_data.xml`, `data/crm_lead_prediction_data.xml` |
| Contact glue | `addons/crm/models/res_partner.py` |
| Calendar glue | `addons/crm/models/calendar.py` |
| UTM glue | `addons/crm/models/utm.py` |
| Digest glue | `addons/crm/models/digest.py` |
| Sales ACL groups | `addons/sales_team/security/sales_team_security.xml` |

---

## Answer gist

Odoo `addons/crm` parity is a Lead/Opportunity pipeline Module (stages, assignment, convert/merge, win/lose, revenue/MRR, PLS, forecast/reports, team aliases) that **consumes** Contacts, Chatter, Activities, Calendar, Sales Team, UTM, Company/ACL (and optionally Digest / phone validation) as external contracts — not as CRM-owned features; `crm_*` satellites are excluded.
