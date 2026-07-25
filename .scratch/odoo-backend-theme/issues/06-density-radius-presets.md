# Density and radius presets

Type: grilling
Status: resolved
Blocked by: 03

## Question

What do the Theme Settings density and radius presets mean in concrete values (e.g. comfortable vs compact spacing; radius steps), and how do they affect shell vs list/form/kanban/search?

## Answer

Two independent **Company Theme** controls (not User Shell Prefs; not login).

**Corner radius** — stored as integer px. Slider **0–24**, step **1**; default **8**. Presets only snap the slider: **None** 0 · **Sharp** 4 · **Soft** 8 · **Rounded** 12. Derive `$o-border-radius-sm` / `-lg` from that base.

**Density** — presets only (no free-form spacer slider; keeps Theme Settings from becoming a token editor): **Compact** 12px · **Comfortable** 16px (default) · **Spacious** 20px spacer. Related paddings scale from that spacer.

**Scope** — company-wide across shell (navbar, Apps Sidebar, menus, shared dialogs) and curated views (list / form / kanban / search), plus Home tile radius/padding. Not per-surface. Calendar/graph/pivot/gantt inherit whatever global vars already reach; no deliberate extra restyle.

## Comments

- Token/spacing context: [theme-guide tokens to Odoo SCSS mapping](03-theme-guide-odoo-token-map.md) and `theme-guide/DESIGN.md` rounded/spacing keys. Radius/density are settings presets, not full token editors.
- Density started as “presets + px slider,” then revised: density presets-only so the only free-form control is corner radius (`/frontend-design` — one bold customization axis).
