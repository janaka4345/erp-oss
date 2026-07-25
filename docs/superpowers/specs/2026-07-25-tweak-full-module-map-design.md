# Tweak full-module map (technical design)

Date: 2026-07-25  
Status: approved for planning  
Product spec: [.scratch/odoo-backend-theme/spec.md](../../../.scratch/odoo-backend-theme/spec.md)  
Build tickets: [.scratch/odoo-backend-theme/tickets/](../../../.scratch/odoo-backend-theme/tickets/)  
ADRs: [0001](../../adr/0001-backend-theme-clean-room-monolith.md), [0002](../../adr/0002-company-brand-tokens-css-vars.md)

## Purpose

Architecture map for the installable Odoo 19 Community monolith **Tweak** (`extra-addons/tweak/`). This does not re-decide product shape; it parks code so tickets 01–09 land without colliding.

## Decisions locked in this design

- **Approach:** Capability-owned leaves under normal Odoo package seams (not MuK folder names, not app-style `features/`).
- **Scaffold policy (hybrid):** Ticket 01 creates top-level seams + layer-1 light SCSS only; feature leaves appear when their tickets run.
- **Naming:** Domain glossary leaves (`home`, `apps_sidebar`, `theme_settings`, …).
- **CSS:** Three layers — baked `$o-*` → shared runtime `--tweak-*` → feature consumers.

## Package tree

```text
extra-addons/tweak/
  __init__.py
  __manifest__.py
  models/
    __init__.py
    res_company.py              # 02 Company Theme fields
    res_users.py                # 03, 06 User Shell Prefs
    res_config_settings.py      # 04 Theme Settings bridge
    ir_http.py                  # 02/03 paint + color_scheme()
  views/
    res_config_settings_views.xml
    res_users_views.xml
  templates/
    webclient_bootstrap.xml     # 02 Brand Token <style> inject
    login_layout.xml            # 05 login-scoped vars / favicon
  static/
    description/
    fonts/                      # 04 Font allowlist (when fonts land)
    src/
      scss/
        primary_variables.scss      # 01 layer-1 light
        primary_variables.dark.scss # 03 layer-1 dark
        tokens.scss                 # 02 layer-2 helpers
      webclient/
        home/                   # 07
        apps_sidebar/           # 06
        color_scheme/           # 03
        theme_settings/         # 04 link + 08 Preview
      views/                    # 09 curated Soft SaaS continuity
      login/                    # 05
  tests/
```

### Ticket 01 creates

Manifest, package inits, Apps `static/description/`, layer-1 light `primary_variables.scss` registered on `web._assets_primary_variables`, and empty top-level `models/`, `views/`, `templates/`, `tests/`, `static/src/webclient/` (no feature leaves yet).

### Ticket 01 does not create

`home/`, `apps_sidebar/`, `fonts/`, dark SCSS, model modules, Theme Settings, Preview.

## SCSS / CSS layers

### Layer 1 — Bake (compile-time `$o-*`)

- Light → `web._assets_primary_variables` (ticket 01).
- Dark → `web.assets_web_dark` (ticket 03, with Community dark enablement).
- Corporate Modern hex defaults for stock widgets Tweak does not restyle.
- Not Brand Token source of truth; no MuK `ir.attachment` + `ir.asset` SCSS replace.

### Layer 2 — Shared runtime tokens

- Early QWeb `<style>` on `web.webclient_bootstrap`: company light+dark pairs + live `--tweak-*` aliases from `color_scheme()` (02; scheme bind in 03).
- Paint company from `cids` ∩ allowed companies (fallback user default).
- `session_info.user_companies.allowed_companies` carries light+dark hexes.
- Optional `tokens.scss` in `web.assets_backend` reads `--tweak-*` only.

### Layer 3 — Feature consumers

- Home, Apps Sidebar, curated views, login, Preview consume `--tweak-*` (+ Density / radius vars).
- Preview uses an **isolated** `--tweak-*` root so drafts never paint the live session.

### Bundle map

| Bundle | Content | Tickets |
|--------|---------|---------|
| `web._assets_primary_variables` | Layer-1 light | 01 |
| `web.assets_web_dark` | Layer-1 dark | 03 |
| `web.assets_backend` | Layer-2 helpers + layer-3 shell/views | 02, 06–09 |
| Frontend / login layout assets | Login-scoped vars | 05 |

**Hard rule:** feature SCSS never writes Brand Token hex into `$o-*`; company paint enters only via layer 2.

## Ticket → leaf ownership

| Ticket | Owns | Must not touch |
|--------|------|----------------|
| 01 | Manifest, top-level packages, description, layer-1 light | Company fields, dark, shell JS, Theme Settings |
| 02 | `res_company`, bootstrap inject, `session_info` hexes, layer-2 helpers | Theme Settings UI, User Shell Prefs, Home/Apps Sidebar visuals |
| 03 | Color scheme pref, `color_scheme()`, dark layer-1, cookie + user-menu, Preferences scheme, live alias bind | Apps Sidebar mode, Theme Settings |
| 04 | Theme Settings views/bridge, resets, save/apply rule, Font allowlist, user-menu → settings | Preview widget, User Shell Prefs on the form |
| 05 | Login template + login-scoped vars / favicon | Backend shell, Preview scenes |
| 06 | `apps_sidebar/`, sidebar mode pref + chrome sync, mobile `< md` hide | Home AppsMenu, Preview |
| 07 | `home/` Operator console, Home bg consumption | Apps Sidebar, homemenu_config |
| 08 | Preview widget + sticky rail + isolated draft vars | Live bootstrap paint, User Shell Prefs writers |
| 09 | `static/src/views/` continuity (+ light chatter/dialog) | Per-widget redesign, deep graph/pivot/gantt |

**Frontier:** 01 → 02 → 03 ∥ 04 ∥ 05 → 06 ∥ 07 → 08; 09 after 02+06.

**Growth rule:** new code lands in the owning leaf; shared paint stays in layer 2 / `ir_http` + bootstrap template.

## Data flow

1. Admin edits Company Theme for Settings company (04) → `res.company` fields.
2. Paint path reads active company (`cids`) → bootstrap `<style>` + `session_info` (02).
3. User Color scheme (03) selects light/dark pair aliases and which CSS bundle loads.
4. Layer-3 features only read those vars.
5. Preview (08) maps draft form values into an isolated var root — never writes company/user prefs or bootstrap.

### Apply rules

- Save/Reset Theme Settings: full reload iff Settings company = active; else persist-only.
- Login branding: next full login load.
- Color scheme change: always full reload.

## Testing

Assert external behavior only (HTML / session / cookie / ORM). Module under test: `tweak` (+ core `web`/`base`). No `web_enterprise`, no MuK test deps.

| Seam | Style | Ticket |
|------|--------|--------|
| Install / uninstall clean | smoke `TransactionCase` | 01 |
| Brand Token paint | `HttpCase` | 02 (+ 04 apply rule) |
| User Shell Prefs (scheme; later sidebar) | `TransactionCase` / `HttpCase` | 03, 06 |
| Resets / Logo untouched | `TransactionCase` | 04 |
| Preview isolation | OWL/QUnit or tour | 08 |

## Error / edge posture

- Missing/invalid Brand Token → Corporate Modern defaults; bootstrap must not crash.
- `cids` outside allowed companies → user default company.
- Uninstall removes Tweak hooks; no leftover color `ir.asset` replaces.

## Out of scope for this design doc

Product UX, field inventory, and visual acceptance remain in the product spec and prototypes. This doc only maps technical parking spots and ticket ownership.

## Next

`writing-plans` for ticket **01** (frontier), using this map + [tickets/01-tweak-scaffold-corporate-modern.md](../../../.scratch/odoo-backend-theme/tickets/01-tweak-scaffold-corporate-modern.md).
