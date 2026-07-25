# Curated Theme Settings field inventory

Type: grilling
Status: resolved
Blocked by: 03, 12

## Question

What exact fields appear in Theme Settings for v1 (light/dark Brand Tokens, logo, favicon, Home background image, font picker, radius, density, resets) — including labels, company-vs-system ownership, and what stays fixed outside settings?

## Answer

**Ownership:** all fields are **Company Theme** on the Settings company. No User Shell Prefs. Labels never say database-global / system.

**Sections (top → bottom)**

1. **Identity** — **Logo** (core `res.company` logo; no parallel Tweak field), **Favicon** (Tweak company Binary → `web.layout` `x_icon`), **Home background** (optional company Binary) · footer: **Reset images** (Favicon + Home background only; Logo untouched)
2. **Colors** — one row per Brand Token with paired **Light** | **Dark** hex pickers:
   - Primary · Navbar *(token Brand)* · Destructive · Page background *(Background)* · Surface · Text *(Foreground)* · Apps Sidebar *(Sidebar)*
   - Footer: **Reset colors** (all Brand Tokens light+dark → Corporate Modern defaults)
3. **Typography** — **Sans**, **Serif**, **Mono** (Font allowlist only; defaults Inter / Merriweather / JetBrains Mono)
4. **Layout** — **Density** (Compact / Comfortable / Spacious), **Corner radius** (0–24 + snaps) · footer: **Reset layout** (fonts + Density + Corner radius)

**Not in Theme Settings:** Apps Sidebar mode; light/dark scheme switch; remaining theme-guide tokens (muted/secondary/accent, borders/input/ring, charts, shadows, sidebar-accent/ring, tracking/base spacing beyond Density); login markup; deep calendar/graph/pivot/gantt.

## Comments

- 2026-07-25: claimed; grilling field inventory (labels, ownership, fixed-outside, resets). Human confirmed package; resolved.
- From [Login branding hooks](11-login-branding-hooks.md): include a **company favicon Binary** (core has no field); wire via `web.layout` `x_icon`. Logo can be the normal company logo (no parallel field required for light-touch login).
- Login primary/background must be represented in Brand Tokens such that a **login-scoped CSS** path can consume them — backend `_assets_primary_variables` alone does not paint the login page.
- From [theme-guide tokens to Odoo SCSS mapping](03-theme-guide-odoo-token-map.md): editable Brand Tokens = Primary, Brand, Destructive, Background, Surface, Foreground, Sidebar (each light+dark, hex). Start inventory from that list + binaries/fonts/density/radius.
- Ownership from [Company-scoped colors vs global SCSS assets](12-company-scoped-vs-global-scss.md): Brand Tokens are **company** fields (edit = Settings company); labels should not say database-global / system colors. Binaries already company-scoped.
- From [User Shell Pref exact set](09-user-shell-pref-set.md): **drop sidebar defaults** from Theme Settings — Apps Sidebar mode is a User Shell Pref only (Preferences + chrome sync); no company default field.
- From [Font allowlist](10-font-allowlist.md): font pickers are allowlist-only — Sans (Inter default + 6), Serif (3), Mono (JetBrains Mono default + 3); files under `static/fonts/<family>/`.
