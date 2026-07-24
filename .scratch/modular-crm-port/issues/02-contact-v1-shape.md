# Contact v1 record shape

Type: grilling
Status: resolved
Blocked by: 01

## Question

What fields and distinctions define a Contact in v1 (person vs company, required identifiers, address/phone/email minimum) such that CRM can attach Opportunities and a later POS module can reuse Contacts without a model rewrite?

## Answer

v1 Contact is a **flat** record (no `parent` hierarchy) with:

| Field | Rule |
| --- | --- |
| `name` | required |
| `is_company` | bool, default `false` (person) |
| `email` | optional, on the model |
| `phone` | optional, on the model |
| `active` | soft-archive, default `true`; public API does not hard-delete; list/search defaults to active |

**Out of v1 Contact model:** parent/company hierarchy, address, VAT, job title, website, lang, tags. Additive migrations later are fine for POS (stable Contact id is the reuse contract).

CRM attaches Opportunities by Contact id via Contacts’ public service API; Contacts does not own CRM reverse tables.
