# CRM dependency contracts from kernel and siblings

**Ticket:** [02-crm-dependency-contracts](../issues/02-crm-dependency-contracts.md)  
**Question:** For behavioral parity with Odoo `crm`, what **contracts** must each day-one non-CRM piece expose so CRM can implement its workflows without reaching into another Module’s internals?  
**Primary sources:** `addons/crm` and its declared/used dependencies (`sales_team`, `mail`, `calendar`, `contacts`/`res.partner`, `utm`, `digest`, `phone_validation`, …).  
**Vocabulary:** `standalone-pos/CONTEXT.md` (Platform Kernel, Module, Contact, Lead, Opportunity, Stage, Sales Team, Activity, Chatter, Company).  
**Out of scope here:** integration-style mechanics (events vs hooks — separate ticket); concrete auth mechanism; digest/UTM ownership placement; Calendar fidelity beyond lead/opportunity meetings; Odoo `crm_*` satellites.

---

## Method

Contracts are inferred from what `crm.lead` and CRM extensions **call or require** on sibling models (fields, services, ACL groups, link semantics), not from Odoo’s inheritance graph as a runtime design. Odoo uses `_inherit`; the port target is **public services + domain events + kernel registry hooks**.

Odoo `crm` depends on (`addons/crm/__manifest__.py`): `base_setup`, `sales_team`, `mail`, `calendar`, `resource`, `utm`, `web_tour`, `contacts`, `digest`, `phone_validation`. Direct Python usage of `resource` was not found under `addons/crm` (likely historical / transitive); it is **not** treated as a day-one CRM contract surface below.

---

## 1. Kernel / Contacts

CRM treats Contacts (`res.partner`) as the party master for leads/opportunities. Contracts CRM needs:

### 1.1 Contact identity & hierarchy

| Capability | Why CRM needs it | Source |
|---|---|---|
| Create / read / update Contact | Convert lead → customer; sync email/phone | `addons/crm/models/crm_lead.py` (`_create_customer`, `_prepare_customer_values`, `_handle_partner_assignment`) |
| `is_company` + `parent_id` / commercial hierarchy | Company vs person; commercial partner UX; duplicate domain `child_of` commercial partner | `crm_lead.py` (`commercial_partner_id`, `_prepare_contact_name_from_partner`, `_prepare_partner_name_from_partner`, duplicate search); `odoo/addons/base/models/res_partner.py` (`is_company`, `parent_id`, `commercial_partner_id`, `company_name`) |
| `child_of` hierarchy search | Opportunity count / open opportunities for partner tree | `addons/crm/models/res_partner.py` (`_fetch_children_partners_for_hierarchy`, `_get_contact_opportunities_domain`) |
| Company scoping on Contact (`company_id`) | Lead `check_company` on `partner_id`; company resolution from partner | `crm_lead.py` (`partner_id` `check_company=True`, `_compute_company_id`) |

### 1.2 Contact profile fields CRM syncs

CRM copies or round-trips these between Lead and Contact (`PARTNER_FIELDS_TO_SYNC`, `PARTNER_ADDRESS_FIELDS_TO_SYNC`, `_prepare_customer_values`):

- Identity / channel: `name`, `email`, `phone`, `function`, `website`, `lang`, `comment`/`description`
- Address: `street`, `street2`, `city`, `zip`, `state_id`, `country_id`
- Hierarchy: `parent_id`, `is_company`, `company_name`, `type` (`contact`)
- Salesperson on partner: `user_id` (set from lead salesperson on create)
- Website normalize helper: `res.partner._clean_website` (used on lead write)

Sources: `addons/crm/models/crm_lead.py` (constants ~L60–76, `_prepare_customer_values` ~L2035–2068, sync computes ~L440–524); `odoo/addons/base/models/res_partner.py` (address + company fields).

### 1.3 Contact ↔ CRM inverse surface

Contacts Module (or Kernel Contacts) must accept CRM contributing **without CRM owning Contact**:

- Opportunity list / count on Contact for salesman-group users (`opportunity_ids`, `opportunity_count`, `action_view_opportunity`) — today via inherit on `res.partner` (`addons/crm/models/res_partner.py`). Port equivalent: Contacts exposes a **statistics / related-records hook** (Odoo: `_compute_application_statistics_hook`) that CRM registers into.
- Salesman ACL gate on those stats: `sales_team.group_sale_salesman` (`res_partner.py`).

### 1.4 Phone / email quality (supporting)

- Email normalize + blacklist-aware display on Contact (`is_blacklisted` related on lead) — via mail blacklist mixin on partner (`addons/mail/models/res_partner.py`; lead related field in `crm_lead.py`).
- Phone format/validation used by CRM (`phone_validation` tools; lead `_onchange_phone_validation`, `_phone_format`). Day-one: Kernel (or Contacts) should expose **normalize/format phone** and optionally quality flags; full `phone_validation` Module need not be a separate product Module if Kernel owns it.

### 1.5 Address formatting

Lead inherits `format.address.mixin` (`crm_lead.py` `_inherit`). Contract: address structure + format helpers available from Kernel/Contacts (country/state masters), not CRM-owned.

---

## 2. Kernel / Activities + Chatter

`crm.lead` inherits mail mixins (`addons/crm/models/crm_lead.py` ~L88–95):

- `mail.thread.cc`, `mail.thread.blacklist`, `mail.thread.phone`
- `mail.activity.mixin`
- `mail.tracking.duration.mixin` (`_track_duration_field = 'stage_id'`)

### 2.1 Chatter (threaded history)

| Capability | Why CRM needs it | Source |
|---|---|---|
| Post notes/messages on Lead (`message_post`, `message_post_with_source`, `_message_log_batch`) | Meeting log, merge summary, assignment notes | `crm_lead.py` (`log_meeting`, `_merge_log_summary`, `_assign_userless_lead_in_team`); `addons/mail/models/mail_thread.py` |
| Message subtypes (create / stage / won / lost / restored) | Tracking & follower notifications | `addons/crm/data/mail_message_subtype_data.xml`; `_creation_subtype`, `_track_subtype` in `crm_lead.py` |
| Parent subtypes on Sales Team (`relation_field=team_id`) | Team followers get lead events | same XML (`mt_salesteam_*`) |
| Followers subscribe / merge followers | Merge keeps recent active followers | `crm_lead.py` `_merge_followers`; `mail.followers` |
| Re-parent messages on merge (`mail.message.res_id`) | History consolidation | `_merge_dependences_history` |
| Attachments linked by `(res_model, res_id)` | Merge moves attachments | `_merge_dependences_attachments`; `ir.attachment` |
| Gateway create (`message_new`) | Inbound email → lead (transport deferred day-one; **API seam** still needed if/when enabled) | `crm_lead.py` `message_new` |
| Suggested-recipient → partner link | Chatter recipient creates/links Contact | `_message_post_after_hook` |
| CC / primary email / bounce / blacklist fields | Lead email quality & opt-out | mixins; `_primary_email = 'email_from'` |
| Reply-to from team alias | Notification routing | `_notify_get_reply_to` → team |

**Contract shape:** Kernel exposes a **document Chatter service** keyed by `(model, record_id)`: post message, list history, manage followers, subtypes registry, attachment attach/move. CRM registers lead-specific subtypes and tracking fields; it must not write mail tables directly.

**Deferred (map):** full inbound/outbound email transport. Still expose the Chatter **note** path and subtype tracking for parity of in-app history.

### 2.2 Activities

| Capability | Why CRM needs it | Source |
|---|---|---|
| Schedule activity on Lead (`activity_schedule`, `activity_ids`) | Next actions on pipeline records | `mail.activity.mixin` (`addons/mail/models/mail_activity_mixin.py`); CRM tests/demo |
| Activity types (call/email/…; model-scoped) | Typing & reporting | `mail.activity.type`; CRM ACL on types for sale manager (`ir.model.access.csv`); sales_team activity config action |
| Activity plans for `crm.lead` | Multi-step playbooks | `addons/crm/views/mail_activity_plan_views.xml`; security rules on `mail.activity.plan` for sale manager (`crm_security.xml`) |
| Activity state / next deadline on record | Kanban / list UX | mixin computed fields (`activity_state`, `activity_date_deadline`, …) |
| Done activity → Chatter message with `mail_activity_type_id` | Activity analysis report | `addons/crm/report/crm_activity_report.py` (SQL over `mail_message` where `mail_activity_type_id IS NOT NULL`) |
| Re-parent activities on lead merge | Merge parity | `_merge_dependences_history` |
| Link Activity ↔ Calendar Event | Meeting activities | `addons/calendar/models/mail_activity.py` (`calendar_event_id`); CRM override `addons/crm/models/mail_activity.py` |

**Contract shape:** Kernel Activities service: create/update/complete/cancel activities on any registered document type; activity-type and activity-plan registries; completion posts to Chatter. Calendar Module consumes the activity↔event link (below).

### 2.3 Stage duration / rotting

`mail.tracking.duration.mixin` needs field-change tracking history to compute time-in-stage and rotting (`crm_lead.py` `_track_duration_field = 'stage_id'`; stage rotting config in `crm_stage.py`).  

**Contract:** Chatter/tracking must record changes to tracked fields (at least Stage) in a queryable form CRM (or Kernel analytics) can read — without CRM owning the tracking store.

---

## 3. Kernel / Company + ACL (+ auth / module registry)

### 3.1 Company

| Capability | Why CRM needs it | Source |
|---|---|---|
| Lead `company_id` (nullable) + multi-company record rule | Scope pipeline | `crm_lead.py`; `crm_security.xml` `crm_lead_company_rule`: `company_id in company_ids + [False]` |
| Company currency | Monetary fields (`expected_revenue`, …) | `company_currency` related to company |
| Resolve company from salesperson / team / partner | `_compute_company_id` | `crm_lead.py` |
| User’s allowed companies | `user.company_ids`, UX `user_company_ids` on lead | `crm_lead.py`; sales_team membership company checks |
| Team company alignment | Members must belong to team’s company | `addons/sales_team/models/crm_team.py`, `crm_team_member.py` constraints |

Exact Company↔user membership rule shapes remain map fog; CRM needs at least: **current company**, **user’s company set**, **record company field**, **multi-company domain helper**.

### 3.2 Auth / users / ACL

| Capability | Why CRM needs it | Source |
|---|---|---|
| Internal vs portal/share users | Salesperson domain `share = False` | `crm_lead.py` `user_id` domain; sales_team member domains |
| Privilege groups (Sales ladder) | Access + record rules | `addons/sales_team/security/sales_team_security.xml`: `group_sale_salesman` → `group_sale_salesman_all_leads` → `group_sale_manager` |
| Personal vs all leads rules | Own docs vs all docs | `crm_security.xml` (`crm_rule_personal_lead`, `crm_rule_all_lead`) |
| CRM feature flags as groups | Leads menu; recurring revenues | `group_use_lead`, `group_use_recurring_revenues` in `crm_security.xml` |
| Model ACL on Contact / Calendar for sales roles | Salesman R/W Contact & events | `addons/crm/security/ir.model.access.csv` |
| Manager-only assignment | Lead auto-assign | `crm_team.py` `_action_assign_leads` checks `group_sale_manager` |

**Contract:** Kernel auth exposes users, groups/privileges, and record-rule evaluation. Sales Team Module **owns** the Sales privilege ladder definitions; CRM **consumes** those group ids and adds CRM-only feature groups + lead rules.

### 3.3 Module registry / seams

From charting + CRM’s registration patterns, Kernel module registry must allow CRM (and siblings) to:

- Register document types that support Chatter + Activities (`crm.lead`).
- Register message subtypes and activity plans scoped to a model.
- Contribute Contact “application statistics” / related actions.
- Contribute nav / settings (frontend discovery still fog).
- Optionally register gateway handlers (`message_new`) when email transport exists.

CRM must not import sibling Module internals; it registers through Kernel hooks and calls public services.

---

## 4. Sales Team Module

Sales Team is a day-one Module (`addons/sales_team`). CRM **extends** it heavily (`addons/crm/models/crm_team.py`, `crm_team_member.py`) for lead assignment — those CRM-specific behaviors belong in CRM, but they imply a stable Sales Team **public surface**.

### 4.1 Core team entity (owned by Sales Team)

| Capability | Contract for CRM | Source |
|---|---|---|
| Team: `name`, `sequence`, `active`, `company_id`, `user_id` (leader), `color` | Reference, display, defaulting | `addons/sales_team/models/crm_team.py` |
| Membership: `crm.team.member` (user ↔ team), `member_ids`, mono vs multi membership (`sales_team.membership_multi`) | Assignment targets; default team heuristic | `crm_team.py`, `crm_team_member.py`, `res_users.py` |
| `_get_default_team_id(user_id, domain)` | Default team on lead | `sales_team/.../crm_team.py` L17–79; used from `crm_lead.py` |
| User’s teams / main `sale_team_id` | Pipeline filters, defaults | `addons/sales_team/models/res_users.py` |
| Tags (`crm.tag`) | Lead categorization M2M | `addons/sales_team/models/crm_tag.py`; lead `tag_ids` |
| Team Chatter | Assignment logs, subtype parents | team `_inherit` `mail.thread`; CRM subtypes |
| Multi-company rule on team | Same pattern as leads | `sales_team_security.xml` `sale_team_comp_rule` |
| Sales ACL groups | Shared with CRM | `sales_team_security.xml` |

### 4.2 CRM-owned extensions that require team extension points

These live in CRM today but need **extension hooks** on the Sales Team public API (events or registry), not CRM writing private team tables ad hoc:

| Capability | Source |
|---|---|
| `use_leads` / `use_opportunities` flags | `addons/crm/models/crm_team.py` |
| Assignment: `assignment_domain`, `assignment_optout`, capacity (`assignment_max`), member domains/quotas | `crm_team.py`, `crm_team_member.py` |
| `lead_properties_definition` (Properties schema per team) | `crm_team.py`; lead `lead_properties` |
| Stage ↔ team M2M (`crm.stage.team_ids`) | `addons/crm/models/crm_stage.py` |
| Alias / inbound address on team (`mail.alias.mixin`) — **transport deferred**; alias metadata may still be modeled later | `crm_team.py` `_alias_get_creation_values` |

**Contract principle:** Sales Team Module exposes Team + Member + Tag CRUD/query + default-team resolution + membership rules. CRM stores CRM-only team settings via a **CRM team profile** linked 1:1 to Team (or documented extension fields on the public team DTO), and runs assignment using member lists from the Team service.

---

## 5. Calendar Module

### 5.1 Meeting on opportunity

| Capability | Why CRM needs it | Source |
|---|---|---|
| Create/list events; open calendar action | Schedule meeting from opportunity | `crm_lead.py` `action_schedule_meeting` → `calendar.action_calendar_event` |
| Event fields: `name`, `start`, `stop`, `allday`, `duration`, `user_id` (organizer), `partner_ids` / attendees | Meeting content + smart calendar mode | `addons/calendar/models/calendar_event.py`; `_get_opportunity_meeting_view_parameters` |
| Generic document link `res_model` / `res_id` | Meeting tied to lead document | `calendar_event.py`; CRM `default_get` sync (`addons/crm/models/calendar.py`) |
| **CRM-facing** `opportunity_id` (lead of type opportunity) | Explicit reverse One2many `calendar_event_ids`; merge; highlight | `addons/crm/models/calendar.py`; `crm_lead.py` |
| On create: if opportunity set and no activities, CRM `log_meeting` → Chatter | Meeting appears in lead history | `calendar.py` `create` → `opportunity_id.log_meeting` |
| Attendees include Contact + current user partner | Defaults from lead | `action_schedule_meeting` context |
| Activity ↔ event (`calendar_event_id`); CRM enriches create-meeting context from opportunity | Meeting activities | `addons/calendar/models/mail_activity.py`; `addons/crm/models/mail_activity.py` |
| Re-parent events on lead merge | `opportunity_id` + `res_id` update | `_merge_dependences_calendar_events` |
| Sales roles ACL on `calendar.event` | Salesman can CRUD meetings | `crm` `ir.model.access.csv` |

### 5.2 Day-one fidelity boundary

Map fog: recurrence, attendees UX, reminders. For CRM parity of **“meetings on lead/opportunity”**, Calendar must expose at least: create/read/update/delete event linked to a CRM opportunity + attendees as Contacts/users + start/stop/allday + optional activity link + notify Chatter via CRM callback/event. Recurrence/alarms can be later if not required by the parity inventory ticket.

**Contract principle:** Calendar owns events; CRM registers an opportunity link (FK or association) and listens for `meeting_created` (or Calendar calls a Kernel “document meeting logged” hook). CRM must not mutate Calendar internals beyond the public link API.

---

## 6. UTM-like surface (ownership undecided)

Odoo: `utm` addon + `utm.mixin` on `crm.lead` (`campaign_id`, `source_id`, `medium_id`) — `addons/utm/models/utm_mixin.py`; merge list in `CRM_LEAD_FIELDS_TO_MERGE`; campaign lead count UI `addons/crm/models/utm.py`.

| Capability | CRM need |
|---|---|
| Named Campaign / Source / Medium entities (CRUD + unique names) | Attribution fields on Lead/Opportunity |
| Mixin defaults from tracking params (cookies/URL) | Optional for day-one web capture; fields themselves are required for parity of stored attribution |
| Find-or-create by name | `utm.mixin._find_or_create_record` |
| Reverse: campaign → lead count / open leads | `addons/crm/models/utm.py` |
| Merge preserves UTM fields | `CRM_LEAD_FIELDS_TO_MERGE` |

**Placement:** map still open (kernel vs Module vs CRM-owned fields only). Contract for CRM is the **field trio + lookup service**, regardless of owner. If ownership is deferred, CRM may hold nullable FK ids to a minimal UTM catalog Module.

---

## 7. Adjacent dependencies (not day-one Modules in charting)

| Piece | CRM usage | Day-one stance |
|---|---|---|
| `digest` | KPI flags for new leads / won opps (`addons/crm/models/digest.py`) | Ownership fog; not required for core pipeline if digests deferred |
| `phone_validation` | Format/parse phone | Fold into Kernel/Contacts contract (§1.4) |
| `resource` | Declared depend; no CRM Python API use found | Omit from day-one CRM contracts |
| `web_tour` | OWL tours | Frontend only; not a backend Module contract |
| `base_setup` / settings | CRM settings page | Kernel settings seam |

---

## 8. Cross-cutting contract summary (what CRM may call)

```text
Kernel Contacts     → Contact CRUD, hierarchy, address, phone/email normalize,
                      statistics registration hook
Kernel Chatter      → message_post, subtypes, followers, attachments, tracking values
Kernel Activities   → schedule/complete on (model,id); types; plans; done→message
Kernel Company/ACL  → company scope, users, groups, record rules
Kernel Registry     → document type + subtype + activity-plan + contact-stat hooks
Sales Team Module   → Team/Member/Tag query+CRUD, default team, membership rules,
                      Sales privilege groups; CRM team-profile extension point
Calendar Module     → Event CRUD, attendees, document+opportunity link, activity link
UTM surface         → campaign/source/medium catalog + assign to lead (owner TBD)
```

CRM **owns**: Lead/Opportunity, Stage, lost reason, recurring plan, PLS/scoring tables, conversion/merge/won-lost workflows, CRM security rules/feature groups, CRM-specific team assignment settings (via extension point).

CRM **must not**: reach into Sales Team or Calendar persistence internals, or mail storage tables — only public services / registered hooks / domain events.

---

## 9. Answer gist

Day-one parity needs: **Contacts** (party CRUD + hierarchy + sync fields + stats hook), **Chatter+Activities** (threaded history, subtypes, followers, attachments, schedule/complete, stage tracking), **Company+ACL+registry** (multi-company scope, Sales groups, document registration), **Sales Team** (team/member/tag + default team + extension for CRM assignment flags), **Calendar** (opportunity-linked meetings + attendees + activity link), and a **UTM catalog** (campaign/source/medium) even if ownership is still open.
