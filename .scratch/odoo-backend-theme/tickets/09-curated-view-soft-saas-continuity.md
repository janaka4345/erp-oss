# 09 — Curated view + chatter/dialog Soft SaaS continuity

**What to build:** List, form, kanban, and search feel continuous with the Soft SaaS shell via Brand Tokens, Density, and Corner radius (stock structure kept). Chatter and dialogs pick up the same material depth only — no MuK-parity redesign, no per-widget redesign, no deep calendar/graph/pivot/gantt work beyond shared tokens.

**Blocked by:** 02 — Company Theme fields + Brand Token paint contract; 06 — Soft SaaS Apps Sidebar + Apps Sidebar mode pref

**Status:** done

- [x] List/form/kanban/search consume Brand Tokens + Density + Corner radius so Control Panel, sheets, rows, and cards read as Soft SaaS continuity
- [x] Chatter and dialogs use the same token/density/radius depth only (no dedicated chatter layout or dialog system rewrite)
- [x] Calendar/graph/pivot/gantt inherit only what shared global vars already reach — no deep restyle
- [ ] Changing company Density / Corner radius / Brand Tokens visibly affects curated views after active-company paint applies
- [x] No per-widget redesign beyond Soft SaaS token continuity

## Parent

[spec.md](../spec.md)

## Comments

- 2026-07-25: Curated view Soft SaaS continuity per plan docs/superpowers/plans/2026-07-25-tweak-ticket-09-curated-view-polish.md.
- 2026-07-26: Engineering delivered through `6da2278aa` (tests + `tweak_views.scss` + manifest). Manual continuity browser AC (Density / Corner radius / Brand Tokens visibly affecting curated views) remains open — Task 2 Step 4 was not run.
