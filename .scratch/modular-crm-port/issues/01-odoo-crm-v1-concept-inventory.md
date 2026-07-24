# Odoo CRM v1 concept inventory

Type: research
Status: resolved
Blocked by:

## Question

From Odoo’s CRM addon (and only the pieces that touch our v1: Contact/partner, Opportunity-equivalent pipeline record, Stage, Activity, Assignment/user), what are the canonical concepts, relationships, and must-have vs optional fields/behaviors to inform a standalone v1 that uses a single Opportunity type (no separate Lead), a separate Contacts module, and basic activities — citing Odoo source as primary evidence?

## Answer

Canonical Odoo mapping: Contact=`res.partner`; Opportunity=`crm.lead` with `type='opportunity'` (same table as Lead — omit Lead half); Stage=`crm.stage` via `stage_id` (Won=`is_won`; Lost=archive+prob 0, no Lost stage); Activity=`mail.activity` via mixin (polymorphic); Assignment=`crm.lead.user_id`→`res.users`.

**Must-have for standalone v1:** Contact (name, person/company, email/phone; optional parent); Opportunity (title, stage, assigned User, Contact ref); ordered Stages with Won; won/lost outcomes; Activities on Opportunity (type, summary, due date, assignee, done); default assignee=current user.

**Optional/defer:** lead conversion, teams, tags, lost reasons, revenue/probability/PLS, denormalized partner fields on opp, chatter/calendar/activity chaining, multi-company.

Full citations: [research/odoo-crm-v1-concept-inventory.md](../research/odoo-crm-v1-concept-inventory.md). No new fog tickets; feeds grilling 02–04.
