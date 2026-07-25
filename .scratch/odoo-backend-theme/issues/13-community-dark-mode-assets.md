# Community dark mode asset enablement

Type: research
Status: resolved
Blocked by: 01, 03

## Question

On Odoo 19 Community (no `web_enterprise`), when and how does `web.assets_web_dark` load, and what must the Backend Theme do so curated light+dark Brand Tokens both apply? What breaks if dark SCSS is written but Community never loads the dark bundle?

## Answer

Stock Community **never** loads `web.assets_web_dark`: `IrHttp.color_scheme()` hardcodes `"light"`, and the webclient template only selects the dark CSS bundle when `color_scheme == 'dark'`. The cookie is read by charts/lazy assets but does not gate main CSS without an override.

For light + dark Brand Tokens both to apply, Backend Theme must **enable** dark (`color_scheme()` + switch/reload), put **light** tokens on `web._assets_primary_variables` / `web.assets_web`, and put **dark** tokens on `web.assets_web_dark` early enough to override `$o-*` (and own dark surfaces — Community’s dark stub is thin without Enterprise `dark_mode_variables`). Dark SCSS alone stays latent; Settings dark pickers never tint the client.

Full write-up: [research/community-dark-mode-assets.md](../research/community-dark-mode-assets.md).

## Comments

- 2026-07-25: [Company-scoped colors vs global SCSS assets](12-company-scoped-vs-global-scss.md) supersedes “put Brand Tokens on SCSS bundles” for **editable** tokens — those are company CSS vars. This ticket’s enablement of `color_scheme()` + `web.assets_web_dark` still stands for scheme switching and for **static** dark `$o-*` defaults / thin Community dark stub ownership.
