# Chatter and dialog polish depth

Type: grilling
Status: resolved
Blocked by: 03, 06, 08

## Question

What is the v1 polish depth for **chatter** and **dialogs** — Brand Token + density/radius only (“forms don’t look stock”), Soft SaaS chrome continuity with the in-app shell, or deeper component restyle (MuK chatter/dialog class of work) — so implementers know where to stop before calendar/graph out-of-scope?

## Answer

**Brand Tokens + Density + Corner radius only** — “forms don’t look stock,” no deeper MuK-style chatter/dialog redesign.

- Chatter and dialogs inherit company Brand Tokens, Density, and Corner radius so they match the Soft SaaS shell’s material (Surface / ink / Signal / radius / spacing).
- No dedicated chatter layout redesign, no dialog motion/system rewrite, no MuK `muk_web_chatter` / `muk_web_dialog` feature parity.
- Stop before per-widget chrome invention; calendar/graph/pivot/gantt stay shared-token only per map Out of scope.

## Comments

- Graduated from map fog. Destination asks cohesive list/form/kanban/search polish; chatter/dialog sit beside forms and were never scoped.
- Out of scope already: deep calendar/graph/pivot/gantt beyond shared tokens.
- 2026-07-25: human accepted recommendation package for gap tickets; resolved.
