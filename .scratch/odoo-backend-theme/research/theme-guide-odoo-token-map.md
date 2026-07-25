# theme-guide → Odoo 19 token map

Research for [issues/03-theme-guide-odoo-token-map.md](../issues/03-theme-guide-odoo-token-map.md).

## Question

How should `theme-guide` design tokens map onto Odoo 19 backend styling seams, which tokens are Brand Tokens vs fixed defaults, and what format should stored colors use?

## Sources

| Source | Role |
|--------|------|
| `theme-guide/styles-prferencec.md` | Authoritative light/dark OKLCH CSS variables (`:root` / `.dark`) |
| `theme-guide/DESIGN.md` | Same OKLCH CSS block + MD3 hex frontmatter + visual direction |
| `addons/web/static/src/scss/primary_variables.scss` | Odoo primary SCSS color/layout seams |
| `addons/web/static/src/scss/secondary_variables.scss` | Webclient background and view-adjacent vars |
| `addons/web/static/src/scss/bootstrap_overridden.scss` | Maps `$o-*` → Bootstrap `$primary`, body, borders |
| `addons/web/__manifest__.py` | `web._assets_primary_variables`, `web.assets_web_dark` |
| `addons/web/views/webclient_templates.xml` | When dark CSS bundle loads |
| `addons/web/models/ir_http.py` | Community `color_scheme()` |
| `odoo/addons/base/models/assetsbundle.py` | libsass compiles SCSS |
| `reference-only/muk_web_colors/` | Injection + light/dark editable color pattern (reference only) |
| `reference-only/muk_web_theme/`, `muk_web_appsbar/` | Extra primary-variable / dark overrides (reference only) |
| `CONTEXT.md` | Brand Tokens vs fine tokens vocabulary |

## Findings

### 1. Two theme-guide color vocabularies

`styles-prferencec.md` and the “Theme Tokens (Tailwind CSS)” section of `DESIGN.md` define **shadcn-style OKLCH CSS variables** for light (`:root`) and dark (`.dark`).

`DESIGN.md` frontmatter additionally lists a **Material Design 3 hex palette** (`primary: '#4648d4'`, surface scale, etc.) plus a few hex aliases (`chart-1: '#6366F1'`, `destructive: '#EF4444'`).

**Canonical runtime defaults for this product:** the OKLCH CSS blocks. Hex values below are conversions of those OKLCH tokens (bake-time). Prefer them over the MD3 YAML `primary: '#4648d4'`, which does not match OKLCH `--primary` (≈ `#6366F1`, same as YAML `chart-1`).

### 2. Odoo styling seams (Community 19)

**Compile-time SCSS variables** (not runtime `:root` OKLCH) drive the backend:

- Bundle `web._assets_primary_variables` loads `primary_variables.scss` then `**/*.variables.scss` ([`web/__manifest__.py`](../../../addons/web/__manifest__.py)).
- Helpers include primary + secondary variables before Bootstrap; `bootstrap_overridden.scss` sets `$primary: $o-brand-primary`, `$body-bg: $o-webclient-background-color`, `$border-color: $o-gray-300`, etc.
- Brand chrome: `$o-brand-odoo` → `$o-navbar-background` ([`navbar.variables.scss`](../../../addons/web/static/src/webclient/navbar/navbar.variables.scss)).
- Actions / buttons / links: `$o-brand-primary`, `$o-action`, with `darken()` / `mix()` in `primary_variables.scss`.
- Surfaces: `$o-webclient-background-color` (secondary), `$o-view-background-color`, gray scale `$o-gray-100`…`$o-gray-900`.
- Semantics: `$o-success`, `$o-info`, `$o-warning`, `$o-danger`.

**Dark bundle:** `web.assets_web_dark` = include `web.assets_web` + `**/*.dark.scss`. Template loads it when `color_scheme == 'dark'` ([`webclient_templates.xml`](../../../addons/web/views/webclient_templates.xml)). Community `IrHttp.color_scheme()` always returns `"light"` ([`ir_http.py`](../../../addons/web/models/ir_http.py)) — enabling dark is a product concern outside this map, but the dark asset seam is real and is what MuK targets.

**BS dark mode flag:** `$enable-dark-mode: false` in `bootstrap_overridden.scss` — Odoo does **not** use Bootstrap’s `[data-bs-theme=dark]` path for the web client; dark is a **second compiled CSS bundle** with SCSS variable overrides.

### 3. MuK injection pattern (reference only — do not fork)

`muk_web_colors` ([`__manifest__.py`](../../../reference-only/muk_web_colors/__manifest__.py)):

1. Light SCSS (`colors_light.scss`) prepended into `web._assets_primary_variables` **before** a thin `colors.scss` bridge that assigns `$o-community-color`, `$o-brand-odoo`, `$o-brand-primary`, `$o-success`…`$o-danger`.
2. Dark SCSS (`colors_dark.scss`) attached **after** that bridge inside `web.assets_web_dark`.
3. Settings expose Char fields + `widget="color"`; values are written into customized SCSS attachments via `ir.asset` replace ([`color_assets_editor.py`](../../../reference-only/muk_web_colors/models/color_assets_editor.py)).
4. Stored values are **hex** (e.g. `$mk_color_primary: #5D8DA8;`).

`muk_web_appsbar` adds shell vars on the same primary-variables / dark seams (`$mk-appbar-background`, etc.).

Clean-room product should **mirror the seam choice** (override `$o-*` early in `_assets_primary_variables` + dark bundle), not MuK module structure or attachment editor code.

### 4. Stored color format

**Use `#RRGGBB` hex** for Brand Token persistence and for SCSS defaults written into assets.

Reasons:

1. Odoo SCSS is compiled with **libsass** ([`assetsbundle.py`](../../../odoo/addons/base/models/assetsbundle.py)); `primary_variables.scss` applies `darken()`, `mix()`, `lighten()` to brand colors — those need Sass Color values (hex/rgb/hsl), not `oklch(...)`.
2. Stock `widget="color"` uses `<input type="color">`, which round-trips hex ([`color_field.xml`](../../../addons/web/static/src/views/fields/color/color_field.xml)).
3. MuK’s working pattern stores hex in SCSS Char-backed settings.

Keep OKLCH in `theme-guide/` as the **design source**; convert to hex when baking SCSS defaults / settings defaults. Do not store OKLCH strings in Theme Settings or in compilable `$o-*` overrides.

### 5. Brand Tokens vs fixed defaults

Per [`CONTEXT.md`](../../../CONTEXT.md): Brand Tokens are the curated set admins can change; finer surfaces stay fixed from the design guide. Map / product locks: light + dark curated color sets; no full design-token editor.

#### Brand Tokens (settings-editable; light + dark pairs)

Lean curated set aligned to theme-guide **and** Odoo seams that actually re-tint the client:

| Brand Token | theme-guide source | Light default (hex) | Dark default (hex) | Odoo / product seam |
|-------------|-------------------|---------------------|--------------------|---------------------|
| **Primary** | `--primary` (also drives `--ring`, `--sidebar-primary`, `--chart-1`) | `#6366F1` | `#818CF8` | `$o-brand-primary`, `$o-action`; Bootstrap `$primary` |
| **Brand** (navbar / chrome) | same as `--primary` by default (theme-guide has no separate brand) | `#6366F1` | `#818CF8` | `$o-brand-odoo`, `$o-community-color` → `$o-navbar-background` |
| **Destructive** | `--destructive` | `#EF4444` | `#EF4444` | `$o-danger` |
| **Background** | `--background` | `#F8FAFC` | `#0F172A` | `$o-webclient-background-color`; body via `$body-bg` |
| **Surface** | `--card` | `#FFFFFF` | `#1E293B` | `$o-view-background-color` |
| **Foreground** | `--foreground` | `#1E293B` | `#E2E8F0` | `$o-main-text-color` (and light-mode `$o-gray-900` if remapped for contrast) |
| **Sidebar** | `--sidebar` | `#F3F4F6` | `#1E293B` | Product Apps Sidebar SCSS var (no stock Odoo equivalent); optional tie to `--sidebar-foreground` as fixed companion |

**Brand vs Primary:** theme-guide uses one accent. Recommend **both fields in settings**, defaulting equal to `--primary`, so admins can split navbar chrome from action color (MuK-compatible) without inventing a second theme-guide token. Grilling ticket `05` may collapse to a single Primary that writes both `$o-brand-odoo` and `$o-brand-primary`.

**Not Brand Tokens (despite MuK exposing them):** `$o-success`, `$o-info`, `$o-warning` — theme-guide has no OKLCH for these; keep **fixed** (Odoo stock or a one-time bake from DESIGN.md error/semantic hex). Expanding them into Theme Settings would grow past “curated.”

Non-color Brand Token buckets (fonts, radius presets, density, logo, favicon, Home background) are owned by other tickets (`05`, `06`, `10`); color map only notes `--radius: 0.5rem` and Inter / JetBrains Mono / Merriweather as theme-guide defaults for those seams.

#### Fixed defaults (bake into light/dark SCSS; not settings)

| theme-guide token | Light ≈hex | Dark ≈hex | Suggested Odoo / product use |
|-------------------|------------|-----------|------------------------------|
| `--secondary` | `#E5E7EB` | `#2D3748` | `$o-brand-lightsecondary` / secondary button surfaces; gray remap |
| `--secondary-foreground` | `#374151` | (dark pair in CSS) | Text on secondary surfaces |
| `--muted` | `#F3F4F6` | `#152032` | Muted fills; align `$o-gray-100` / dark grays |
| `--muted-foreground` | `#6B7280` | (CSS) | `$o-main-color-muted` basis |
| `--accent` | `#E0E7FF` | `#374151` | Component active / hover washes (`$o-component-active-bg` family) |
| `--accent-foreground` | `#374151` | (CSS) | Text on accent |
| `--border` / `--input` | `#D1D5DB` | `#4B5563` | `$o-gray-300` / `$border-color` / input borders |
| `--ring` | = primary | = primary dark | Focus rings via primary / product CSS vars |
| `--card-foreground` / `--popover*` | follow fg / card | follow | Sheet / dropdown surfaces |
| `--sidebar-foreground`, `--sidebar-accent*`, `--sidebar-border`, `--sidebar-ring` | see CSS | see CSS | Fixed companions to Sidebar Brand Token |
| `--chart-2`…`--chart-5` | `#4F46E5`… darker indigo | dark CSS set | Optional graph tint helpers; out of deep restyle scope |
| `--destructive-foreground` | white / dark bg | CSS | Button text on danger |
| Shadows, `--spacing`, tracking | CSS | CSS | Fixed elevation / rhythm |
| `--font-sans/serif/mono` | Inter / Merriweather / JetBrains Mono | same | Font allowlist defaults (`10`) |
| `--radius` | `0.5rem` | same | Radius preset baseline (`06`) |
| Gray ladder `$o-gray-*` | derive from muted/border/fg | invert for dark bundle | Fixed remap so lists/forms match Corporate Modern without per-gray settings |

MD3 frontmatter surface steps (`surface-container-*`, `primary-container`, etc.) are **documentation / visual direction**, not v1 Brand Tokens and not required 1:1 Odoo variables unless a later polish pass needs them as fixed CSS custom properties on product widgets only.

### 6. Proposed mapping table (summary)

| theme-guide | Kind | Light | Dark | Target seam |
|-------------|------|-------|------|-------------|
| `--primary` (+ ring, sidebar-primary, chart-1) | Brand Token | `#6366F1` | `#818CF8` | `$o-brand-primary`, `$o-action` |
| `--primary` (default for Brand field) | Brand Token | `#6366F1` | `#818CF8` | `$o-brand-odoo`, `$o-community-color` |
| `--destructive` | Brand Token | `#EF4444` | `#EF4444` | `$o-danger` |
| `--background` | Brand Token | `#F8FAFC` | `#0F172A` | `$o-webclient-background-color` |
| `--card` | Brand Token | `#FFFFFF` | `#1E293B` | `$o-view-background-color` |
| `--foreground` | Brand Token | `#1E293B` | `#E2E8F0` | `$o-main-text-color` |
| `--sidebar` | Brand Token | `#F3F4F6` | `#1E293B` | Product sidebar background variable |
| `--secondary`, `--muted`, `--accent`, `--border`, `--input`, sidebar companions, charts 2–5, shadows, fonts, radius | Fixed | from `:root` | from `.dark` | Baked SCSS / product CSS; not Theme Settings |
| (none) success / info / warning | Fixed | Odoo stock (or static bake) | slightly brighter dark bake optional | `$o-success`, `$o-info`, `$o-warning` |

### 7. Recommended asset layout (clean-room, conceptual)

Not implementation — seam contract only:

```
web._assets_primary_variables
  └─ (before primary_variables.scss)  product colors_light.scss
        sets $o-brand-*, $o-danger, backgrounds, fixed gray/secondary/muted…

web.assets_web_dark
  └─ (after light bridge)  product colors_dark.scss
        same $o-* names, dark hex values

web.assets_backend
  └─ product shell/view SCSS consuming $o-* + fixed product vars
        (Home glass, Apps Sidebar, list/form polish)
```

Editable Brand Tokens update only the curated `$mk`-style (product-named) variables that feed those `$o-*` assignments — same *idea* as MuK, new code.

### 8. Dependencies / fog for later tickets

- **Dark mode activation** in Community (override `color_scheme`, cookie, user/company preference) so `web.assets_web_dark` actually loads.
- Ticket **05** finalizes which Brand Token rows appear in Theme Settings UI (may merge Brand+Primary).
- Ticket **06** maps `--radius` / spacing to density & radius presets.
- Multi-company Brand Token switching remains in map fog.

## Answer (short)

Map OKLCH theme-guide tokens to Odoo by **baking hex into SCSS** that overrides `$o-*` on `web._assets_primary_variables` (light) and `web.assets_web_dark` (dark). **Brand Tokens** (settings, light+dark hex): Primary, Brand (navbar), Destructive, Background, Surface, Foreground, Sidebar. Everything else from `styles-prferencec.md` / DESIGN.md CSS is **fixed**. Store colors as **`#RRGGBB`**, not OKLCH.
