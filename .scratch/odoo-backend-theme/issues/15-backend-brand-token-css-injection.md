# Backend Brand Token CSS injection seam

Type: research
Status: resolved
Blocked by: 12, 13

## Question

Where and how should Tweak inject the **active company’s** Brand Token CSS custom properties into the Odoo 19 Community **backend** web client for first paint (and on active-company switch), without MuK `ir.attachment`/`ir.asset` replace — mirroring the spirit of login-scoped CSS vars from [Login branding hooks](11-login-branding-hooks.md)?

## Answer

Inject active-company Brand Tokens as an early inline `<style>` of CSS custom properties on `web.webclient_bootstrap` (QWeb head, before screen assets)—same spirit as login-scoped vars. Resolve paint company from the `cids` cookie ∩ allowed companies (fallback: user default); do **not** use bare `request.env.company` alone. Also attach light+dark token hex on each `session_info.user_companies.allowed_companies` entry for OWL. Company switch already full-page reloads, so first paint re-runs; no MuK SCSS replace; bind live `--tweak-*` aliases from `color_scheme()`.

Findings: [research/backend-brand-token-css-injection.md](../research/backend-brand-token-css-injection.md)

## Comments

- Product lock: [Company-scoped colors vs global SCSS assets](12-company-scoped-vs-global-scss.md) — company CSS vars; narrow Tweak-surface paint; paint = active company.
- Dark scheme must still work with Community enablement from [Community dark mode asset enablement](13-community-dark-mode-assets.md) (light+dark token pairs as vars, not per-company SCSS bundles).
- 2026-07-25: researched against Community web client seams; resolved — QWeb `<style>` + `cids` + session_info companion.
