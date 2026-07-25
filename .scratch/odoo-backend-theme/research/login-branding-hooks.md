# Login branding hooks (Odoo 19 Community)

Question: How does Odoo 19 Community expose login/layout branding (logo, favicon, colors) for a light-touch restyle, and what is the least-fragile way for the Backend Theme to apply Company Theme identity on first paint?

## Summary

Community login is a **QWeb + `web.assets_frontend`** page, not the OWL web client. Identity hooks that already exist:

| Surface | Core hook | Company Theme fit |
| --- | --- | --- |
| Logo | `/web/binary/company_logo` → `res.company.logo_web` | Use as-is (set company logo) |
| Favicon | `web.layout` `x_icon` (default static ICO) | **No** company favicon field in core — add field + set `x_icon` |
| Colors | Login uses Bootstrap frontend `$primary` / `bg-100`, **not** `$o-brand-primary` or `res.company.primary_color` | Inject primary/background tokens via small login-scoped CSS (prefer QWeb CSS variables for first paint + per-company) |

Least-fragile light-touch path: **keep `web.login` / card markup**; drive logo via existing binary route; favicon via MuK-style `web.layout` `x_icon` inherit; colors via CSS custom properties on `web.login_layout` (or a tiny `assets_frontend` sheet scoped to login classes) — **do not** restyle login by only patching `web._assets_primary_variables` (that feeds the backend `$primary`, not the login frontend `$primary`).

## Call chain

1. `Home.web_login` (`/web/login`, `auth='none'`) renders `web.login` ([`addons/web/controllers/home.py`](../../../../addons/web/controllers/home.py)).
2. Before render, if no session user, `_auth_method_public()` runs so `request.env` is the public user (needed for `request.env.company` and company reads).
3. `web.login` → `web.login_layout` → `web.frontend_layout` → `web.layout` ([`addons/web/views/webclient_templates.xml`](../../../../addons/web/views/webclient_templates.xml)).
4. Head CSS/JS come from `web.assets_frontend*` (not `web.assets_web` / backend).

Login layout hard-codes light identity chrome:

- `body_classname = 'bg-100'`
- Card: `bg-100` + optional `login_card_classes`
- Logo `<img>` → `/web/binary/company_logo?dbname=…`
- Submit: `btn btn-primary`
- Favicon: from ancestor `web.layout` (`x_icon` or `/web/static/img/favicon.ico`)

`login_card_classes` is an unused-in-core QWeb settable for extra classes only (same template file).

## Logo

### Core fields

[`odoo/addons/base/models/res_company.py`](../../../../odoo/addons/base/models/res_company.py):

- `logo` — related to `partner_id.image_1920`
- `logo_web` — stored, non-attachment binary; resized to width 180 for the SQL/binary route
- Comment points at the company logo controller for performance

### Serving

[`Binary.company_logo`](../../../../addons/web/controllers/binary.py) routes `/web/binary/company_logo`, `/logo`, `/logo.png` with `auth="none"`:

- No DB → stock `web/static/img/logo.png`
- Else SQL on `res_company.logo_web` (by `company` query param, else current user’s `company_id`, with `SUPERUSER_ID` when unauthenticated session)
- Empty → `nologo.png`

Login template already wires this. Backend Theme does **not** need a logo template override for light-touch — Theme Settings should write the normal company logo (Brand Tokens / Company Theme ownership).

## Favicon

### Core

`web.layout` ([`webclient_templates.xml`](../../../../addons/web/views/webclient_templates.xml)):

```xml
<link type="image/x-icon" rel="shortcut icon" t-att-href="x_icon or '/web/static/img/favicon.ico'"/>
```

`res.company` has **no** favicon field in Community base. Website owns `website.favicon` and, when website is installed, sets `x_icon` from the website record ([`addons/website/views/website_templates.xml`](../../../../addons/website/views/website_templates.xml)) — that is website identity, out of Backend Theme product scope.

### MuK reference (pattern only)

[`reference-only/muk_web_theme/models/res_company.py`](../../../../reference-only/muk_web_theme/models/res_company.py) adds `favicon = fields.Binary(attachment=True)`.

[`reference-only/muk_web_theme/templates/web_layout.xml`](../../../../reference-only/muk_web_theme/templates/web_layout.xml) inherits `web.layout` and sets:

```text
x_icon = x_icon or '/web/image/res.company/%s/favicon' % request.env.company.id
```

That applies to **every** page using `web.layout` (login via `frontend_layout`, and `web.webclient_bootstrap`). Settings expose it as `theme_favicon` related to `company_id.favicon`.

Public can read `res.company` (`access_res_company_public` in base security), and `/web/image` is `auth='public'`, so this URL is viable on the login page after public auth simulation.

## Colors

### What login actually paints

- Page/card background: Bootstrap gray utility `bg-100` (from frontend gray map / `bootstrap_review_frontend.scss`).
- CTA: `.btn-primary`.

Frontend Bootstrap override ([`bootstrap_overridden_frontend.scss`](../../../../addons/web/static/src/scss/bootstrap_overridden_frontend.scss)):

```scss
$primary: $blue !default;  // Bootstrap blue, not $o-brand-primary
```

Backend override ([`bootstrap_overridden.scss`](../../../../addons/web/static/src/scss/bootstrap_overridden.scss)):

```scss
$primary: $o-brand-primary !default;
```

`web.assets_frontend` includes `_assets_helpers` → `_assets_primary_variables` (so `$o-brand-primary` exists), but **frontend `$primary` does not use it**. MuK’s color pipeline writing `$o-brand-primary` into `web._assets_primary_variables` ([`muk_web_colors`](../../../../reference-only/muk_web_colors/), [`muk_web_theme`](../../../../reference-only/muk_web_theme/__manifest__.py)) therefore **does not restyle login `.btn-primary`**. MuK also does not ship a dedicated login color template — only favicon via `web.layout`.

### `res.company.primary_color` / `secondary_color`

These drive **document/report** styling (`web.styles_company_report` / `asset_styles_company_report`), invalidated on write in `res.company` / `web.models.ResCompany` — **not** login or webclient shell. Do not reuse them as Backend Theme login Brand Tokens without an explicit product decision (they are a different domain).

## Website coexistence (caveat)

If `website` is installed, `website.login_layout` (priority 20) **replaces** `web.login_layout`’s `web.frontend_layout` call with `website.layout` ([`website_templates.xml`](../../../../addons/website/views/website_templates.xml)). That swaps the whole chrome (and favicon source). Product out-of-scope is full website theming; light-touch Backend Theme hooks should target **Community `web.login_layout` / `web.layout`** and either:

- document “best effort when website absent / do not fight website login”, or
- use a careful higher-priority inherit only for token CSS/logo if website DBs must still show Brand Tokens.

## Least-fragile first-paint recipe (recommendation)

Ordered by fragility (low → high):

1. **Logo** — no template change; persist Company Theme logo on `res.company.logo`. First paint after one `auth=none` image request.
2. **Favicon** — clean-room mirror of MuK: company Binary + inherit `web.layout` to set `x_icon` when unset. Head `<link>` = first paint. Prefer `x_icon or …` so website (or others) can still win when they set `x_icon` earlier.
3. **Primary + background tokens** — avoid rewriting login form/card structure. Prefer one of:
   - **Recommended:** inherit `web.login_layout` (or inject into `head` via `web.layout` only when rendering login) and emit a tiny `<style>` / CSS variables from `request.env.company` Brand Token fields (`--bt-login-primary`, `--bt-login-bg`, map onto `body.bg-100`, `.oe_login_form .btn-primary`, card). Per-company, no SCSS asset rewrite, no FOUC waiting on a second theme bundle.
   - **Alternative:** add a small SCSS file to `web.assets_frontend` scoped to `.o_database_list` / `.oe_login_form`. Good for static defaults; weak for per-company dynamic tokens unless combined with MuK-style asset rewrite (global, rebuild cost) or inline variables anyway.
4. **Avoid for login-only:** depending solely on `_assets_primary_variables` / backend `$o-brand-primary`; forking `web.login` markup; using report `primary_color` fields as the login API without renaming/ownership clarity.

`login_card_classes` is optional sugar for a class hook; not required if CSS variables target existing classes.

## Sources

- [`addons/web/views/webclient_templates.xml`](../../../../addons/web/views/webclient_templates.xml) — `web.layout`, `web.frontend_layout`, `web.login_layout`, `web.login`
- [`addons/web/controllers/home.py`](../../../../addons/web/controllers/home.py) — `/web/login`
- [`addons/web/controllers/binary.py`](../../../../addons/web/controllers/binary.py) — `company_logo`, `/web/image`
- [`addons/web/__manifest__.py`](../../../../addons/web/__manifest__.py) — `assets_frontend` vs `_assets_primary_variables`
- [`addons/web/static/src/scss/bootstrap_overridden_frontend.scss`](../../../../addons/web/static/src/scss/bootstrap_overridden_frontend.scss) vs [`bootstrap_overridden.scss`](../../../../addons/web/static/src/scss/bootstrap_overridden.scss)
- [`odoo/addons/base/models/res_company.py`](../../../../odoo/addons/base/models/res_company.py) — logo / report colors
- [`reference-only/muk_web_theme/templates/web_layout.xml`](../../../../reference-only/muk_web_theme/templates/web_layout.xml) + [`models/res_company.py`](../../../../reference-only/muk_web_theme/models/res_company.py) — favicon pattern
- [`addons/website/views/website_templates.xml`](../../../../addons/website/views/website_templates.xml) — website login/favicon override (coexistence caveat)
