# Login branding hooks

Type: research
Status: resolved
Blocked by:

## Question

How does Odoo 19 Community expose login/layout branding (logo, favicon, colors) for a light-touch restyle, and what is the least-fragile way for the Backend Theme to apply Company Theme identity on first paint?

## Answer

Community login is QWeb + `web.assets_frontend` (not the backend client). Logo is already first-paint via `/web/binary/company_logo` → `res.company.logo_web`. Favicon is only the `web.layout` `x_icon` hook (default static ICO; no company field in core) — MuK’s clean pattern is a company Binary + `x_icon` inherit. Login `.btn-primary` / `bg-100` use frontend Bootstrap `$primary` (blue), **not** `$o-brand-primary` or report `primary_color`, so MuK’s `_assets_primary_variables` pipeline does not restyle login. Least-fragile light-touch: keep login markup; reuse company logo; add favicon via `x_icon`; inject primary/background Brand Tokens as CSS variables on `web.login_layout` for first paint.

Findings: [research/login-branding-hooks.md](../research/login-branding-hooks.md)
