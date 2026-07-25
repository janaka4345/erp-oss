# Odoo 19 Community: Home and shell extension seams

Research for ticket `02-home-shell-extension-seams`. Sources: `addons/web/`, `reference-only/muk_web_appsbar/`, `reference-only/muk_web_theme/`. No `web_enterprise` in this tree.

Product language: **Home** = full-screen app launcher; **Apps Sidebar** = persistent left apps nav.

---

## Verdict

Community 19 has **no** full-screen Home surface and **no** persistent Apps Sidebar. The stock “apps launcher” is the NavBar apps **dropdown** (desktop) plus a temporary mobile slide-out. A Backend Theme that matches product Home + Apps Sidebar must **compose** those surfaces on top of core seams — the same strategy MuK uses — without depending on Enterprise.

Least-fragile Community seams:

| Concern | Prefer | Avoid / fragile |
| --- | --- | --- |
| Shell chrome tokens | Override `$o-navbar-*` / Brand Tokens via `web._assets_primary_variables` | Deep DOM restyles that fight Bootstrap/navbar internals |
| Home UI | OWL XML `t-inherit` of `web.NavBar.AppsMenu` + thin `patch(NavBar)` for a custom Dropdown subclass | Forking `NavBar` wholesale; depending on Enterprise `HomeMenu` / `o_home_menu` |
| Apps Sidebar | New OWL component + `t-inherit` of `web.WebClient` + layout SCSS; data via core `menu` service | Patching ActionContainer internals; assuming Enterprise home-menu classes |
| User prefs / company images | QWeb inherit `web.webclient_bootstrap` + `ir.http` `session_info` flags | Undocumented Enterprise-only settings fields |

---

## 1. What core owns (Community)

### 1.1 WebClient shell

`WebClient` renders three top-level pieces when not fullscreen: `NavBar`, `ActionContainer`, `MainComponentsContainer`.

- JS: `addons/web/static/src/webclient/webclient.js`
- XML: `addons/web/static/src/webclient/webclient.xml`

Default layout is a **column flex** stack (navbar above content), not a sidebar grid:

- `addons/web/static/src/webclient/webclient_layout.scss` (`.o_web_client { display: flex; flex-flow: column nowrap; }`)

### 1.2 Top navbar

Owned entirely by Community `web`:

- JS: `addons/web/static/src/webclient/navbar/navbar.js` — class `NavBar`
- XML: `addons/web/static/src/webclient/navbar/navbar.xml` — templates `web.NavBar`, `web.NavBar.AppsMenu`, `web.NavBar.AppsMenu.Sidebar`, `web.NavBar.SectionsMenu`, …
- SCSS: `navbar.scss`, `navbar.variables.scss` (`$o-navbar-height`, `$o-navbar-background`, entry colors, CSS vars `--NavBar-entry-*`, `--o-navbar-height`)

Extension-friendly notes in core NavBar itself:

- Dummy setters on `currentAppSections` / `systrayItems` exist “to prevent conflicts between the Enterprise NavBar extension and the Website NavBar patch” (`navbar.js`) — evidence that **patching NavBar** is an expected addon pattern.
- Systray is a **registry**: `registry.category("systray")` (`navbar.js`, `user_menu.js`).

### 1.3 Community “Home” ≈ NavBar AppsMenu (not Enterprise HomeMenu)

Desktop (`!ui.isSmall`):

- `web.NavBar.AppsMenu` wraps a core `Dropdown` whose content is a list of `DropdownItem`s from `menuService.getApps()` — **text labels only**, no icon grid, not full-screen (`navbar.xml`).

Mobile (`ui.isSmall`):

- Toggle opens `web.NavBar.AppsMenu.Sidebar`: a portal + `Transition` slide-in panel for current-app sections or all apps (`navbar.xml` / `_openAppMenuSidebar` in `navbar.js`).

Core clickbot documents the split explicitly:

- Enterprise: ensure `div.o_home_menu`
- Community: ensure `.o_navbar_apps_menu .dropdown-toggle`

(`addons/web/static/src/webclient/clickbot/clickbot.js`)

There is **no** Community OWL `HomeMenu` component in `addons/web/`. Comments in `menu_helpers.js` still say “HomeMenu props” — leftover shared vocabulary with Enterprise helpers, not a Community UI.

### 1.4 Menu data plane (core)

- Service: `addons/web/static/src/webclient/menus/menu_service.js` — `getApps()`, `getCurrentApp()`, `selectMenu()`, bus `MENUS:APP-CHANGED`
- Helpers: `computeAppsAndMenuItems`, `reorderApps` in `menu_helpers.js` (used by command palette `menu_providers.js` and by MuK)
- Load endpoint / bootstrap: `web.webclient_bootstrap` in `addons/web/views/webclient_templates.xml` (`body_classname` defaults to `o_web_client`; menus fetched via `/web/webclient/load_menus`)

### 1.5 Official frontend extension primitives

1. **`patch()`** — `addons/web/static/src/core/utils/patch.js` (prototype or static class props such as `components`)
2. **OWL template inheritance** — `t-inherit` + `t-inherit-mode="extension"` registered as template extensions (`templates.js` → `registerTemplateExtension`)
3. **Asset bundles** — declared on the module; Community theme-relevant bundles include:
   - `web._assets_primary_variables` / `web._assets_backend_helpers`
   - `web.assets_backend` (included by `web.assets_web`)
   - `web.assets_web_dark` (dark overlay)
   - ordered inserts via `('after', <anchor>, <file>)` (see MuK manifests)
4. **Registries** — e.g. `services`, `systray`, `user_menuitems`, `command_provider`
5. **QWeb server templates** — inherit `web.webclient_bootstrap`, `web.layout`

---

## 2. What MuK hooks (reference only)

### 2.1 Home (full-screen launcher) — `muk_web_theme`

MuK does **not** add an Enterprise HomeMenu. It **restyles the Community AppsMenu dropdown into a full-viewport overlay**:

| Layer | What MuK does | Path |
| --- | --- | --- |
| OWL patch | Registers `AppsMenu` on `NavBar.components`; patches `NavBar.prototype.setup` to inject `app_menu` service | `muk_web_theme/static/src/webclient/navbar/navbar.js` |
| OWL XML | `t-inherit="web.NavBar.AppsMenu"` `extension`; **replaces** `<Dropdown>` with `<AppsMenu menuClass="'mk_app_menu'">` and icon+label `DropdownItem`s | `…/navbar/navbar.xml` |
| JS behavior | `AppsMenu extends Dropdown`; on open sets `backgroundImage` from company `background_image` or bundled default; typing opens command palette; closes on `ACTION_MANAGER:UI-UPDATED` | `…/appsmenu/appsmenu.js` |
| SCSS | `.mk_app_menu.dropdown-menu` → fixed full viewport, flex-wrap app grid, cover background | `…/appsmenu/appsmenu.scss` |
| Tokens | `$mk-appsmenu-color` etc. via `web._assets_primary_variables` after `primary_variables.scss` | `colors.scss`, `variables.scss`, `__manifest__.py` |
| Navbar polish | Minimal: remove navbar bottom border | `…/navbar/navbar.scss` |
| Session | `ir.http.session_info` adds `has_background_image` per company | `models/ir_http.py`, field on `res.company` (`background_image`) |
| Manifest | `depends`: muk stack; **`excludes: ['web_enterprise']`** | `__manifest__.py` |

**Takeaway for product Home:** the least-fragile Community path is the MuK pattern: inherit `web.NavBar.AppsMenu`, swap Dropdown for a themed subclass, style the open menu as a full-screen Home. Do not wait for a core Home client action.

### 2.2 Apps Sidebar — `muk_web_appsbar`

Persistent left apps nav is **100% addon-owned** (not in core):

| Layer | What MuK does | Path |
| --- | --- | --- |
| New component | `AppsBar` lists apps via `app_menu` service; listens `MENUS:APP-CHANGED`; optional company footer image | `…/appsbar/appsbar.js`, `.xml` |
| WebClient patch | `patch(WebClient, { components: { …, AppsBar } })` | `…/webclient/webclient.js` |
| OWL XML | Inherit `web.WebClient`; insert `<AppsBar/>` **after** `<NavBar/>` | `…/webclient/webclient.xml` |
| Layout SCSS | Overrides `.o_web_client` to **CSS grid** (`navbar` / `sidebar` / `content` areas) | `…/webclient/webclient.scss` |
| Sidebar SCSS | Width via `--mk-sidebar-width` + body classes `mk_sidebar_type_{large,small,invisible}`; collapsed under `md` and print | `…/appsbar/appsbar.scss` |
| Service | Thin `app_menu` wrapper over core `menu` + `computeAppsAndMenuItems` / `reorderApps` | `…/menus/app_menu_service.js` |
| Bootstrap body class | QWeb inherit `web.webclient_bootstrap` appends `mk_sidebar_type_<user.sidebar_type>` | `templates/webclient.xml` |
| Models | User `sidebar_type`; company `appbar_image`; session `has_appsbar_image` | `models/res_users.py`, `res_company.py`, `ir_http.py` |
| Assets | Variables on `web._assets_primary_variables`; dark vars on `web.assets_web_dark` with `after` ordering; JS/XML/SCSS on `web.assets_backend` with `after` anchors on `webclient.js` / `.xml` | `__manifest__.py` |

**Takeaway for product Apps Sidebar:** invent the component + WebClient insertion + layout override; drive apps from core `menu` (or a thin local service). Coordinate with breakpoints so it does not fight core’s mobile AppsMenu.Sidebar.

### 2.3 `homemenu_config` fog

MuK `app_menu` reads `user.settings?.homemenu_config` and passes it to core `reorderApps`. In this Community checkout, **`homemenu_config` is not defined** on `res.users.settings` (`odoo/addons/base/models/res_users_settings.py` and addon inherits). MuK soft-fails (`JSON.parse(… || 'null')`). Treat ordered Home tiles as optional / product-owned if needed — not a Community core guarantee.

---

## 3. Recommended seams for the Backend Theme (clean-room)

Map to product surfaces without copying MuK modules:

### Home

1. **XML inherit** `web.NavBar.AppsMenu` (desktop branch) — replace stock `Dropdown` with a themed component that still behaves as a dropdown/popover host.
2. **`patch(NavBar, { components })`** (and `setup` only if a local service is required).
3. **SCSS** on `web.assets_backend` for full-bleed open state + glass tiles (product visuals live in `theme-guide/`).
4. **Company Home background** via Binary + `session_info` flag (same *kind* of seam as MuK, clean-room fields).
5. Keep hotkey `h` / title “Home Menu” unless product UX says otherwise (core markup).

### Top navbar

1. Prefer **token overrides** in `web._assets_primary_variables` / `navbar.variables.scss` hooks (`$o-navbar-background`, entry colors, height).
2. Light SCSS on `.o_main_navbar` / `.o_navbar_apps_menu` for polish.
3. Systray / user-menu **additions** via `systray` / `user_menuitems` registries (e.g. Theme Settings link) — do not reimplement the navbar.
4. Avoid replacing entire `web.NavBar` template unless necessary.

### Apps Sidebar

1. New OWL component + register on `WebClient.components`.
2. **XML inherit** `web.WebClient` — insert after `NavBar` (stable xpath MuK already uses).
3. Layout: expect to **override** core flex layout (MuK uses grid + `!important`). Plan fullscreen / editor / print / mobile collapse (MuK zeroes `--mk-sidebar-width` for `.o_fullscreen`, `.o_home_menu_background`, website editor classes, `md` down).
4. **User Shell Pref** for width/visibility: field + body class via `web.webclient_bootstrap` inherit (or equivalent session/class injection).
5. App list: call core `menu` service (or thin wrapper); subscribe to `MENUS:APP-CHANGED`.

### Asset ordering (stable pattern)

Mirror MuK’s use of official bundle names and `after` anchors rather than inventing new top-level bundles:

- Tokens → `web._assets_primary_variables`
- Helpers/mixins → `web._assets_backend_helpers`
- Dark → `web.assets_web_dark` with `after` on the light variable file
- Behavior/templates/styles → `web.assets_backend` (feeds `web.assets_web`)

---

## 4. Core-owned vs addon-owned cheat sheet

| Piece | Owner |
| --- | --- |
| `WebClient`, `NavBar`, ActionContainer, MainComponentsContainer | Core `web` |
| Desktop apps dropdown + mobile apps slide-out | Core `web` |
| `menu` service, load_menus, `MENUS:APP-CHANGED` | Core `web` |
| `computeAppsAndMenuItems` / `reorderApps` | Core `web` (helpers) |
| `$o-navbar-*`, `.o_main_navbar` layout tokens | Core `web` |
| `patch`, OWL `t-inherit` extension, asset bundles, systray/user_menuitems registries | Core platform |
| Full-screen Home grid overlay | **Addon** (MuK theme pattern; product must own) |
| Persistent Apps Sidebar + shell grid | **Addon** (MuK appsbar pattern; product must own) |
| `sidebar_type`, `appbar_image`, `background_image`, `app_menu` service | **MuK** (reference only — reimplement clean-room) |
| Enterprise `HomeMenu` / `o_home_menu` / `web_enterprise` | **Out of scope** (excluded; not in this tree) |

---

## 5. Other `muk_web_*` shell touchpoints

For this ticket, only `muk_web_appsbar` and `muk_web_theme` materially touch Home/shell. Sibling packages (`muk_web_colors`, `muk_web_chatter`, `muk_web_dialog`, `muk_web_group`, `muk_web_refresh`) are view/token/UX adjacent, not NavBar/WebClient shell composers. Theme depends on appsbar (`muk_web_theme/__manifest__.py`).

---

## 6. Fog / open risks

1. **`homemenu_config`**: referenced by MuK, absent from Community `res.users.settings` here — do not treat as a supported Community API.
2. **Dropdown implementation drift**: Home built as “styled Dropdown” couples to `@web/core/dropdown/*` internals (`menuRef`, `state.isOpen`, popover behavior). Prefer inherit + subclass over deep private API use.
3. **Layout conflict**: Core flex vs addon grid is intentional but high-churn; keep shell layout CSS isolated and defensive for fullscreen/print/mobile.
4. **Two sidebars on small screens**: Core mobile AppsMenu.Sidebar vs product Apps Sidebar — MuK hides persistent bar below `md`; product should decide the same explicitly.
5. **Enterprise coexistence**: MuK theme `excludes: web_enterprise`. Product map already outscopes Enterprise; do not design against `o_home_menu`.
6. Ticket `01` (color/asset pipeline) may refine how Brand Tokens land in `_assets_primary_variables`; this note only pins *which* shell hooks consume those tokens.
