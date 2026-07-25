# Backend Brand Token CSS injection (Odoo 19 Community)

Research for [15-backend-brand-token-css-injection](../issues/15-backend-brand-token-css-injection.md).  
Primary sources: `addons/web/` (templates, `IrHttp`, user/company client, switch-company flow), `odoo/orm/environments.py` (company resolution), prior research `login-branding-hooks.md` / `community-dark-mode-assets.md` / `muk-color-asset-pipeline.md`; MuK under `reference-only/` for **session_info shape only**, not SCSS replace.  
Product locks: ADR [0002](../../../docs/adr/0002-company-brand-tokens-css-vars.md); paint = active company; CSS custom properties on Tweak surfaces; no MuK `ir.attachment`/`ir.asset` replace; light+dark token pairs; Community 19.

## Verdict

Inject the **active company’s** Brand Tokens as a tiny **inline `<style>` of CSS custom properties** in the backend webclient HTML head (same spirit as login-scoped vars on `web.login_layout`), resolving active company from the **`cids` cookie** (fallback: user’s default company). Enrich **`IrHttp.session_info()` → `user_companies.allowed_companies`** with per-company light+dark hex so OWL can re-apply without a second fetch. Company switch already **full-page reloads**, so first-paint re-runs with the new cookie — no separate paint RPC. Do **not** use MuK global SCSS replace; do **not** rely on bare `request.env.company` alone (that is default company, not cookie-active).

## Call chain (backend first paint)

```text
GET /web|/odoo  (Home.web_client, auth=none → session user)
  → ir.http.webclient_rendering_context()
       color_scheme()          # light|dark → which CSS bundle
       session_info()          # odoo.__session_info__
  → render web.webclient_bootstrap
       t-call web.layout
       head: __session_info__ + assets_web / assets_web_dark
  → body.o_web_client → OWL boot reads session + cids cookie
```

Sources: [`addons/web/controllers/home.py`](../../../addons/web/controllers/home.py) (`web_client` → `webclient_rendering_context` → `web.webclient_bootstrap`); [`addons/web/models/ir_http.py`](../../../addons/web/models/ir_http.py); [`addons/web/views/webclient_templates.xml`](../../../addons/web/views/webclient_templates.xml).

## Seam map

| Seam | What it is | Fit for Brand Tokens |
| --- | --- | --- |
| `web.webclient_bootstrap` head | QWeb sets `head_web` (session script + CSS/JS asset calls) then `head = head_web + (head or '')` | **Primary first-paint:** inherit and prepend/insert `<style>` with `--tweak-*` (or product-prefixed) custom properties **before** screen CSS, mirroring login QWeb vars |
| `web.layout` | Shared `<html><head>…</head><body>` for login + webclient | Prefer bootstrap inherit over layout so login keeps its own scoped path ([11](../issues/11-login-branding-hooks.md)) |
| `IrHttp.webclient_rendering_context()` | Supplies `session_info` + `color_scheme` to the template | Extend context with a ready-made CSS string / token dict for the paint company, or compute inside the template helper |
| `IrHttp.session_info()` | JSON in `odoo.__session_info__`; includes `user_companies.allowed_companies` (id, name, sequence, child_ids, parent_id, currency_id) | **Companion:** attach Brand Token hex (light+dark) per allowed company — same extension point MuK uses for `has_background_image` / `has_appsbar_image` |
| `IrHttp.color_scheme()` | Community always `"light"`; gates `assets_web` vs `assets_web_dark` | When Tweak enables dark ([13](../issues/13-community-dark-mode-assets.md)), use the same value to bind live `--tweak-*` to the light or dark pair at first paint |
| `cids` cookie | Client-only active company list (`id1-id2-…`); set in `user.js`; cleared on logout | **Must** drive paint company on the server for HTML injection; core does **not** put `cids` into `env.company` on bootstrap |
| `user.company_id` / `session_info.user_companies.current_company` | User’s **default** company | Fallback when no valid `cids`; **not** synonymous with active company after a switch |
| `user.activateCompanies` / switch-company menu | Updates cookie + context; **reloads** the page (`browser.location.reload` via router or default `reload: true`) | Switch = first-paint path again; optional OWL listener on `ACTIVE_COMPANIES_CHANGED` only if soft-switch without reload is ever used |
| MuK `ir.attachment` + `ir.asset` replace on `_assets_primary_variables` / `assets_web_dark` | Database-global SCSS rewrite | **Out** — ADR 0002 / ticket 12 |

## 1. Why not `request.env.company` alone?

`env.company` is `allowed_company_ids[0]` from **context**, else `user.company_id` ([`odoo/orm/environments.py`](../../../odoo/orm/environments.py)). The HTML bootstrap request does **not** populate `allowed_company_ids` from the `cids` cookie — that cookie is consumed in the browser by [`addons/web/static/src/core/user.js`](../../../addons/web/static/src/core/user.js) (`getCookieCompanyIds` → `updateActiveCompanies`). Server `session_info` still reports `current_company: user.company_id.id` (commented as “should be default_company”).

So a QWeb style that only reads `request.env.company` Brand Tokens would paint the **default** company after a multi-company switch until something else fixed it — wrong vs product lock “paint = active company”.

**Resolve paint company on the server as:** first id from request cookie `cids` (split on `-`, same as client; `IrHttp._sanitize_cookies` already normalizes commas to `-`), intersect with `user._get_company_ids()`, else `user.company_id`.

## 2. Recommended first-paint injection

Mirror login research: **inline CSS variables in QWeb**, not asset-bundle rewrite.

1. Inherit [`web.webclient_bootstrap`](../../../addons/web/views/webclient_templates.xml) (or add tokens via an extended `webclient_rendering_context` consumed by that inherit).
2. Early in `<head>` (ideally **before** `t-call-assets` screen CSS), emit:

   ```html
   <style id="tweak_brand_tokens">
     :root {
       /* pairs always present */
       --tweak-primary-light: #…;
       --tweak-primary-dark: #…;
       /* … Brand, Destructive, Background, Surface, Foreground, Sidebar … */
       /* live aliases for Tweak surfaces */
       --tweak-primary: var(--tweak-primary-light); /* or -dark when color_scheme == 'dark' */
       …
     }
   </style>
   ```

3. Bind live aliases from the same `color_scheme` already passed into the template (so light/dark pair selection matches which `$o-*` bundle loaded). Tweak SCSS for Home / Apps Sidebar / Soft SaaS / curated views consumes `var(--tweak-…)` only — stock `$o-*` stays Corporate Modern static defaults.

4. Keep login injection on `web.login_layout` / frontend ([login-branding-hooks](login-branding-hooks.md)); backend path is separate (`web.assets_web` vs `web.assets_frontend`).

This avoids FOUC from waiting on OWL mount and avoids a second network round-trip for colors.

## 3. session_info companion (OWL / soft paths)

Extend `IrHttp.session_info()` for internal users — MuK reference pattern only:

- [`reference-only/muk_web_theme/models/ir_http.py`](../../../reference-only/muk_web_theme/models/ir_http.py) — `has_background_image` on each `allowed_companies` entry  
- [`reference-only/muk_web_appsbar/models/ir_http.py`](../../../reference-only/muk_web_appsbar/models/ir_http.py) — `has_appsbar_image`

Attach a small token map (light+dark hex for the seven Brand Tokens) per allowed company. Client already deletes `session.user_companies` into `user.allowedCompanies` ([`user.js`](../../../addons/web/static/src/core/user.js)), so `user.activeCompany` can carry tokens after boot.

Uses:

- Theme Settings **live preview** of the Settings company (may differ from paint company) without inventing a new RPC.
- Optional soft re-apply if product later decides Settings save should not hard-refresh (still open on the map).
- Defensive: tiny blocking script after `__session_info__` could set properties from cookie + session if QWeb ever lacked cookie context — prefer QWeb as primary.

Do **not** put binary blobs in session_info; binaries stay `/web/image` / logo routes as today.

## 4. Active-company switch

[`CompanySelector.apply`](../../../addons/web/static/src/webclient/switch_company_menu/switch_company_menu.js) calls `user.activateCompanies(…, { reload: false })` then `router.pushState(…, { reload: true })` → [`router.js`](../../../addons/web/static/src/core/browser/router.js) `browser.location.reload()`. Default `activateCompanies` also reloads when `reload: true`.

After switch: new `cids` → full document reload → bootstrap QWeb reinjects tokens for the new active company. **No dedicated company-switch paint RPC is required** for v1.

`userBus` event `ACTIVE_COMPANIES_CHANGED` fires when the cookie/context updates; useful only for soft-switch scenarios (not the stock menu path).

## 5. Dark scheme

Community never loads `web.assets_web_dark` until something overrides `color_scheme()` ([community-dark-mode-assets](community-dark-mode-assets.md)). Brand Tokens still ship as **light+dark pairs** on the company and in the injected vars; live `--tweak-*` aliases follow `color_scheme` on that render. Scheme toggle that reloads (cookie + `color_scheme()`) re-binds aliases the same way company switch does.

Do not invent a second per-company dark SCSS attachment bundle.

## 6. Explicit non-seams

| Approach | Why not |
| --- | --- |
| MuK `ir.attachment` + `ir.asset` replace on `_assets_primary_variables` / `assets_web_dark` | Global DB assets; conflicts with per-company Brand Tokens (ADR 0002, ticket 12) |
| OWL service applying vars only after WebClient mount | FOUC on Home/shell chrome; weaker than QWeb first paint |
| Reusing `res.company.primary_color` / report layout CSS | Report domain, not shell Brand Tokens (login research) |
| Patching only static module `$o-*` SCSS | Correct for Corporate Modern **defaults**; cannot express per-company runtime paint |

## Recipe (implementation-facing)

1. Store Brand Tokens on `res.company` (hex `#RRGGBB`, light+dark for Primary, Brand, Destructive, Background, Surface, Foreground, Sidebar).
2. Helper: resolve active company id from `cids` ∩ allowed, else default company; build `:root { … }` CSS string; honor `color_scheme()` for live aliases.
3. QWeb inherit `web.webclient_bootstrap` → inject `<style>` early in head.
4. `IrHttp.session_info()` → add token dict on each `allowed_companies` entry.
5. Tweak surface SCSS uses `var(--tweak-…)`; static `$o-*` overrides remain baked Corporate Modern.
6. Rely on company-switch / scheme-switch **reload** for repaint; optional later: OWL apply from `user.activeCompany` tokens if Settings live-apply is chosen.

## Sources

- [`addons/web/views/webclient_templates.xml`](../../../addons/web/views/webclient_templates.xml) — `web.layout`, `web.webclient_bootstrap`, color_scheme asset gate
- [`addons/web/models/ir_http.py`](../../../addons/web/models/ir_http.py) — `webclient_rendering_context`, `color_scheme`, `session_info`, `cids` cookie sanitize/clear
- [`addons/web/controllers/home.py`](../../../addons/web/controllers/home.py) — `/web` `/odoo` bootstrap
- [`addons/web/static/src/core/user.js`](../../../addons/web/static/src/core/user.js) — `cids`, `activeCompany`, `activateCompanies`, `ACTIVE_COMPANIES_CHANGED`
- [`addons/web/static/src/webclient/switch_company_menu/switch_company_menu.js`](../../../addons/web/static/src/webclient/switch_company_menu/switch_company_menu.js) — switch → reload
- [`addons/web/static/src/core/browser/router.js`](../../../addons/web/static/src/core/browser/router.js) — `reload` → `location.reload`
- [`odoo/orm/environments.py`](../../../odoo/orm/environments.py) — `env.company` / `allowed_company_ids`
- Prior: [login-branding-hooks.md](login-branding-hooks.md), [community-dark-mode-assets.md](community-dark-mode-assets.md), [muk-color-asset-pipeline.md](muk-color-asset-pipeline.md)
- MuK reference (structure only): [`muk_web_theme/models/ir_http.py`](../../../reference-only/muk_web_theme/models/ir_http.py), [`muk_web_appsbar/models/ir_http.py`](../../../reference-only/muk_web_appsbar/models/ir_http.py)
- ADR: [0002-company-brand-tokens-css-vars.md](../../../docs/adr/0002-company-brand-tokens-css-vars.md)
