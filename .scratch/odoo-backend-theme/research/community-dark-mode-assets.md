# Community dark mode asset enablement (Odoo 19)

Research for [13-community-dark-mode-assets](../issues/13-community-dark-mode-assets.md).  
Primary sources: `addons/web/` (templates, `IrHttp`, asset manifests, cookie/JS consumers); `odoo/addons/base` asset directives only as needed; MuK under `reference-only/` as reference; prior research `muk-color-asset-pipeline.md` and `theme-guide-odoo-token-map.md`.  
Product locks: light + dark curated Brand Tokens; Community only (`web_enterprise` excluded); clean-room.

## Verdict

On stock Odoo 19 Community, **`web.assets_web_dark` never loads**. `IrHttp.color_scheme()` always returns `"light"`, and the webclient template only calls the dark CSS bundle when `color_scheme == 'dark'`. The dark bundle and `color_scheme` cookie are **extension seams** left for Enterprise (or a Community module that replaces that role).  

For light + dark Brand Tokens to both apply, the Backend Theme must (1) **enable** dark by overriding `color_scheme()` (cookie/user pref) and providing a switch + reload, (2) **register** light overrides on `web._assets_primary_variables` / `web.assets_web`, and (3) **register** dark overrides on `web.assets_web_dark` early enough to reassign `$o-*` before Bootstrap. Writing dark SCSS alone without enablement leaves dark tokens **latent** — Settings dark pickers never affect the running client.

## 1. When does `web.assets_web_dark` load?

### Server gate (authoritative for main CSS)

Webclient bootstrap gets `color_scheme` from `ir.http.webclient_rendering_context()` → `color_scheme()`:

```72:73:addons/web/models/ir_http.py
    def color_scheme(self):
        return "light"
```

Template (`addons/web/views/webclient_templates.xml`):

- `color_scheme == 'dark'` → `t-call-assets="web.assets_web_dark"` (CSS only, `media="screen"`)
- else → `t-call-assets="web.assets_web"` (CSS only)

JS for the client is always loaded from `web.assets_web` (`t-css="false"`); only the **screen CSS** bundle switches.

The `/web` / `/odoo` controller renders `web.webclient_bootstrap` with that context (`addons/web/controllers/home.py`).

### Community implication

Because Community hardcodes `"light"`, **the dark CSS bundle is never selected**, even if the browser has `color_scheme=dark` in cookies. That cookie is intentionally *not* read in the QWeb gate anymore: a Community refactor moved the decision behind `color_scheme()` so Enterprise can extend it without the template reading cookies directly (see commit note in Odoo history: default `"light"`, extend in enterprise).

### Cookie still exists (partial / secondary consumers)

`addons/web/static/src/core/browser/cookie.js` is a generic cookie helper. Nothing in Community **sets** `color_scheme`, but several places **read** it:

| Consumer | Behavior when cookie is `dark` |
|----------|--------------------------------|
| `views/view.js` | Lazy-loads `web.assets_backend_lazy_dark` instead of `web.assets_backend_lazy` (graph/pivot) |
| Charts / color helpers | `getColor` / `getCustomColor` pick dark palettes |
| Ace field, color picker, PDF viewer offline page | Theme / editor tweaks |
| `html_editor`, `mail`, stock/mrp dashboards | Same cookie reads |

So a **manually set** cookie on Community can tint charts and lazy assets while the **main chrome CSS stays light** — inconsistent, and not a supported dark mode.

Offline template (`webclient_offline`) checks `color_scheme=dark` in JS only for a hard-coded background color — not the asset bundle.

## 2. What is `web.assets_web_dark` on Community?

Manifest (`addons/web/__manifest__.py`):

```python
"web.assets_web_dark": [
    ('include', 'web.assets_web'),
    'web/static/src/**/*.dark.scss',
],
```

Light backend explicitly strips dark files:

```python
# Don't include dark mode files in light mode
('remove', 'web/static/src/**/*.dark.scss'),
```

So the dark bundle is **the full light webclient CSS recompiled as one SCSS unit**, plus Community’s few `*.dark.scss` files (emoji picker, file viewer, calendar — mostly CSS-variable / component tweaks, not a full palette remap).

Related lazy twin:

```python
'web.assets_backend_lazy_dark': [
    ('include', 'web.assets_backend_lazy'),
],
```

Modules may insert `*.variables.dark.scss` *before* light variables inside that lazy dark bundle (e.g. `web_hierarchy`). That pattern only matters after something loads the lazy dark bundle (cookie-driven in `view.js`).

### `web.dark_mode_variables` (documented, not wired in Community)

Official SCSS inheritance docs describe compilation starting with `web.dark_mode_variables` (dark primaries with `!default`), then `web._assets_primary_variables`, then Bootstrap / backend.  

In this Community tree, **only** `onboarding` contributes to `web.dark_mode_variables`. Community’s `web.assets_web_dark` **does not include** that bundle. Enterprise is expected to prepend dark variables there; without it, Community’s dark stub does not get a full gray/surface dark remapping from core.

Bootstrap’s own dark mode is off: `$enable-dark-mode: false` in `bootstrap_overridden.scss`. Odoo does **not** use `[data-bs-theme=dark]`; dark is a **second compiled CSS bundle**.

## 3. MuK reference (latent dark path)

`muk_web_colors` (reference only):

- Light: `colors_light.scss` → `web._assets_primary_variables`
- Dark: `colors_dark.scss` → `web.assets_web_dark`, placed **after** the `colors.scss` bridge (so dark `$o-*` reassignments sit early in the included primary-variables region of the dark compile)
- Docs: dark options are “also available for the dark mode on **Odoo Enterprise**”
- MuK does **not** override `color_scheme()` or ship a Community dark switch

So MuK’s dark SCSS is **prepared for** Enterprise’s enablement; on pure Community it does not appear in the browser.

## 4. What the Backend Theme must do (both token sets apply)

Product wants curated **light + dark Brand Tokens** on Community, without `web_enterprise`.

### A. Enable dark loading (required)

Without this, dark token assets never attach to the page.

1. **Override** `ir.http.color_scheme()` to return `"dark"` or `"light"` from a stored preference (Enterprise uses the `color_scheme` cookie; that matches existing JS readers).
2. **UI** to toggle preference (user menu / User Shell Pref — product shape elsewhere) that sets the cookie (or equivalent) and **reloads** the webclient so QWeb selects the other CSS bundle.
3. Do **not** depend on `web_enterprise` for the switch service.

### B. Register Brand Token SCSS on both seams

Align with prior token-map research:

| Mode | Bundle / seam | Role |
|------|----------------|------|
| Light | `web._assets_primary_variables` (feeds `web.assets_web`) | Override `$o-brand-primary`, `$o-brand-odoo`, surfaces, etc. from light Brand Tokens |
| Dark | `web.assets_web_dark` | Same overrides from dark Brand Tokens, **early** in the dark compile (after a bridge / before Bootstrap), not only as late `*.dark.scss` chrome tweaks |

Apply path can mirror MuK’s `ir.attachment` + `ir.asset` `replace` at `/_custom/<bundle><url>` (see pipeline research), or generate company-aware artifacts — persistence design is ticket `12`; this ticket only requires the **bundle targets**.

### C. Expect to own more than brand hex in dark

Community’s stock dark appendices are thin. Theme-guide dark Background / Surface / Foreground Brand Tokens should be baked into the dark SCSS so the dark bundle is a real dark UI, not light CSS with a few component overrides. Prefer compile-time `$o-*` (and `$o-webclient-color-scheme` if branching) over runtime `.dark` class toggles — Odoo’s model is two bundles, not a DOM theme class.

Optional Enterprise-shaped approach: contribute dark `!default` variables via `web.dark_mode_variables` **and** ensure `web.assets_web_dark` includes that bundle before primary variables. Community core does not do that include today; the product would have to wire it.

### D. Keep light and dark apply artifacts independent

Saving dark Brand Tokens must write the dark asset/bundle path; light must write the light path. Reset buckets should match so uninstall/reset does not orphan one side.

## 5. What breaks if dark SCSS is written but Community never loads the dark bundle?

| Symptom | Why |
|---------|-----|
| Dark Brand Tokens never visible | Template always serves `web.assets_web`; dark customized SCSS is never in the linked stylesheet |
| Theme Settings dark pickers are dead UX | Admins edit values that only affect an unloaded bundle |
| Only light tokens tint the client | Expected Community behavior today |
| Cookie set without `color_scheme()` override | Charts/lazy dark assets may flip while navbar/body stay light — worse than “no dark” |
| Assuming Enterprise-only enablement | Violates Community-only product lock; MuK’s doc stance is insufficient for this product |
| Late-only `*.dark.scss` without early `$o-*` | Even after enablement, brand/surface tokens may not recolor Bootstrap-derived rules |

**Does not break:** light Brand Tokens on `web.assets_web` / `_assets_primary_variables`; binary branding (favicon, Home image); login frontend injection (separate ticket). Those paths do not require the dark bundle.

## 6. Answers to the ticket questions (short)

1. **When / how does `web.assets_web_dark` load on Community?**  
   Only when template context `color_scheme == 'dark'`. Community’s `color_scheme()` always returns `"light"`, so **never**, unless a module (this Backend Theme) overrides that method. Cookie alone does not gate main CSS.

2. **What must Backend Theme do so light + dark Brand Tokens both apply?**  
   Enable dark (`color_scheme` + switch/reload), put light tokens on the primary-variables / light web CSS path, put dark tokens on `web.assets_web_dark` early enough to override `$o-*`, and treat dark surface tokens as part of making Community dark usable without Enterprise’s `dark_mode_variables` wiring.

3. **What breaks if dark SCSS exists but the dark bundle never loads?**  
   Dark tokens stay unused; dark settings lie; only light branding applies (or partial cookie-driven chart inconsistency if cookie is set without the server gate).

## Key citations

| Claim | Where |
|-------|--------|
| `color_scheme()` always `"light"` | `addons/web/models/ir_http.py` |
| Template CSS gate | `addons/web/views/webclient_templates.xml` (`webclient_bootstrap`) |
| Dark bundle composition | `addons/web/__manifest__.py` `web.assets_web_dark` |
| Light removes `*.dark.scss` | same manifest, `web.assets_backend` |
| BS dark mode disabled | `addons/web/static/src/scss/bootstrap_overridden.scss` |
| Cookie → lazy dark assets | `addons/web/static/src/views/view.js` |
| Cookie helper | `addons/web/static/src/core/browser/cookie.js` |
| Webclient render context | `addons/web/controllers/home.py` |
| `dark_mode_variables` contrib without Community include | `addons/onboarding/__manifest__.py`; docs `scss_inheritance.html` |
| MuK dark → `web.assets_web_dark` | `reference-only/muk_web_colors/__manifest__.py`, `res_config_settings.py` |
| MuK dark aimed at Enterprise | `reference-only/muk_web_colors/doc/index.rst` |
| Prior light/dark seam map | `research/theme-guide-odoo-token-map.md`, `research/muk-color-asset-pipeline.md` |
