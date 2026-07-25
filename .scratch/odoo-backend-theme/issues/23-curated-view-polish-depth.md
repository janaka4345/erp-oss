# Curated view polish depth

Type: grilling
Status: resolved
Blocked by: 03, 06, 08

## Question

What is the v1 polish depth for **list / form / kanban / search** — Brand Tokens + Density + Corner radius only, Soft SaaS control-panel / Surface continuity with the locked in-app shell, or deeper per-widget restyle — enough that an implementation agent can build curated views without re-deciding “how stock is too stock”?

## Answer

**Soft SaaS continuity via tokens + Density + Corner radius** — not deeper per-widget restyle.

- List / form / kanban / search paint with Brand Tokens and company Density / Corner radius so Control Panel, sheets, rows, and cards feel continuous with the locked Soft SaaS dock ([In-app shell visual acceptance](08-in-app-shell-visual-acceptance.md)).
- Shared SCSS / CSS-var hooks on curated views; no bespoke redesign of each OWL view widget, no new interaction models.
- “Done” = stock Odoo structure + Tweak material (colors, type from Font allowlist, spacing, radius) — not a third visual language.
- Deeper per-widget work and non-curated views (calendar/graph/pivot/gantt) stay out of scope beyond shared tokens.

## Comments

- Graduated as destination gap: map Destination requires cohesive list/form/kanban/search polish, but [In-app shell visual acceptance](08-in-app-shell-visual-acceptance.md) left view polish out of scope (stub list only).
- Neighbor: [Chatter and dialog polish depth](22-chatter-dialog-polish-depth.md) — same depth class (tokens/density/radius; no deep restyle).
- 2026-07-25: human accepted recommendation package for gap tickets; resolved.
