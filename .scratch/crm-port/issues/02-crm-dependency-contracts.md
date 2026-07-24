# CRM dependency contracts from kernel and siblings

Type: research  
Status: resolved  
Blocked by:

Parent: [CRM port build-ready spec](../map.md)

## Question

For behavioral parity with Odoo `crm`, what **contracts** must each day-one non-CRM piece expose — Platform Kernel (**Contacts**, **Activities**, **Chatter**, **Company**, auth/ACL, module registry), **Sales Team** Module, and **Calendar** Module — such that CRM can implement its workflows without reaching into another Module’s internals?

## Answer

Day-one parity needs public contracts from: **Contacts** (party CRUD/hierarchy/sync fields + stats hook), **Chatter+Activities** (history, subtypes, followers, attachments, schedule/complete, stage tracking), **Company+ACL+registry** (multi-company scope, Sales groups, document registration), **Sales Team** (team/member/tag + default team + CRM assignment extension point), **Calendar** (opportunity-linked meetings + attendees + activity link), plus a **UTM** campaign/source/medium surface (ownership still open). CRM must call only those services/hooks — not sibling internals.

Full write-up: [research/02-crm-dependency-contracts.md](../research/02-crm-dependency-contracts.md)
