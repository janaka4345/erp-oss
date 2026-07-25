# Home launcher visual acceptance

Type: prototype
Status: resolved
Blocked by: 02

## Question

What does “done” look like for Home — glass app tiles, installed-apps-only grid, themed default background + optional company image, top chrome — such that it matches `theme-guide/odoo-home-screen.png` with Corporate Modern tokens? Capture a cheap prototype or annotated acceptance notes as the asset.

## Answer

**Done = v2 variant A — Operator console** (not App ledger B, not Icon field C). Prior pass’s “CM light wrap” structure kept; visual language refined under `/frontend-design`.

Acceptance locked:

- **Tokens / stage:** Corporate Modern Brand Tokens — paper `Background` (`#F8FAFC`), `Surface` panels, `Foreground` ink, Brand/`Signal` (`#6366F1`) navbar and accents. Follows light/dark with `color_scheme`. Not the dark rayed stage from `odoo-home-screen.png` (reference only).
- **Layout:** Full-viewport Home; wrapping multi-column **instrument plaques** (≈6 cols desktop); installed apps only.
- **Tiles:** Frosted glass plaques with a **Signal live rail** (2px primary hairline on the plaque); colored glyph; **JetBrains Mono** app name tags (theme-guide label face) — not opaque MuK chips, not Inter-only SaaS labels.
- **Search:** **Command strip** above the grid (`>` + “Filter installed apps”), not a centered pill. Filters by name; empty state tells the user to clear the filter.
- **Background:** Default paper Brand Token; optional company image under a light veil.
- **Top chrome:** Persistent Brand-colored bar — `Tweak / Home`, systray, user.
- **Motion:** Short staggered plaque rise on open; respect `prefers-reduced-motion`.

Asset: [prototypes/home-launcher/index.html](../prototypes/home-launcher/index.html) (`?variant=A`).

## Comments

- Seams: restyle `web.NavBar.AppsMenu` into full-viewport Home ([Home and shell extension seams](02-home-shell-extension-seams.md)). Watch MuK `homemenu_config` gap on Community and dual mobile sidebar risk.
- 2026-07-25: first pass picked CM light wrap (B); reopened for `/frontend-design`; human picked **A Operator console**.
- Prototype v2: [prototypes/home-launcher/index.html](../prototypes/home-launcher/index.html) — `?variant=A|B|C`.
