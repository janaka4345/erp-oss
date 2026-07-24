# Opportunity and Stage v1 model

Type: grilling
Status: resolved
Blocked by: 01

## Question

What are the v1 Opportunity fields, Stage set/lifecycle (including won/lost), and assignment rules — informed by the Odoo inventory but sized to pipeline-first MVP without sales teams or lead conversion?

## Answer

### Stage

- DB rows, **seeded + admin-editable** (name, sequence, `is_won`); single pipeline (no teams).
- Default seed: New → Qualified → Proposition → Won (last has `is_won=true`).
- CRM logic keys off sequence / `is_won`, not hard-coded names.

### Won / Lost

- **Won:** move Opportunity to a Stage with `is_won=true` (keep `active=true`).
- **Lost:** soft-archive (`active=false`); **no Lost Stage**.
- Open pipeline = active Opportunities whose Stage is not won.

### Opportunity fields

| Field | Rule |
| --- | --- |
| `title` (`name`) | required |
| `stage_id` | required; default = first non-won Stage by sequence |
| `assignee_id` (User) | required; default = current User |
| `contact_id` | optional nullable FK to Contact; no denormalized contact fields |
| `notes` | optional plain text |
| `active` | soft-archive; default true (lost uses this) |

**Out of v1 Opportunity:** expected close, priority, revenue/probability, lost reasons, tags, sales team, lead type/conversion.

### Assignment

Assignee always required; defaults to current User; no unassigned pool in v1.
