# Activity v1 model

Type: grilling
Status: resolved
Blocked by: 01

## Question

What is an Activity in v1 (types, fields, completion, where it hangs off Opportunity vs Contact), keeping it lighter than Odoo chatter/mail.activity while still supporting basic follow-ups?

## Answer

### Attachment

- **Opportunity only** — required `opportunity_id` FK. No Contact activities; no polymorphic `res_model`/`res_id`.

### Types

- Fixed enum (not admin CRUD): **`todo` | `call` | `meeting`**. No Email/Document/Exception types; no activity-type table.

### Fields

| Field | Rule |
| --- | --- |
| `opportunity_id` | required |
| `type` | required enum above |
| `summary` | required short text |
| `due_on` | required date |
| `assignee_id` | required User; default = Opportunity’s assignee (else current User) |
| `done` | bool, default false |

Optional **omitted in v1:** long note/feedback, attachments, calendar link, activity chaining, chatter post on complete.

### Completion

- **Mark done** sets `done=true` (retain row for history). No delete-on-complete; cancel = delete or leave undone (no separate cancel state). List defaults can hide done or show them on the Opportunity detail.

### Out of v1

Polymorphic activities, Contact activities, mail templates, activity plans, overdue computed status as stored field (derivable from `due_on` + `done` if UI wants it).
