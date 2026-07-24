# Odoo CRM behavioral parity inventory

Type: research  
Status: resolved  
Blocked by:

Parent: [CRM port build-ready spec](../map.md)

## Question

What is the complete **feature/behavior** inventory of Odoo’s `addons/crm` application that the standalone CRM parity checklist must cover — user-visible capabilities and workflows, not UI widgets — including what CRM *requires* from dependencies (contacts, mail activities/chatter, calendar, sales teams, UTM, company/ACL) called out as external contracts rather than CRM-owned features?

## Answer

`addons/crm` parity is a Lead/Opportunity pipeline Module (Stages, assignment, convert/merge, win/lose, revenue/MRR, PLS, forecast/reports, team aliases) that consumes Contacts, Chatter, Activities, Calendar, Sales Team, UTM, and Company/ACL as **external contracts** — not CRM-owned features; `crm_*` satellites excluded.

Full inventory: [research/01-crm-parity-inventory.md](../research/01-crm-parity-inventory.md)
