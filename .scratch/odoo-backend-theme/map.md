## Destination

A handoffable Odoo 19 Community **Tweak** (Backend Theme) product spec: one polished installable monolith under `extra-addons/tweak/`, with Company Theme branding, Home + Apps Sidebar shell, curated Theme Settings (incl. **Theme Settings Preview**, light/dark and user-menu link), and cohesive list/form/kanban/search polish — enough that an implementation agent can build without re-deciding product shape.

## Notes

- Domain: [CONTEXT.md](../../CONTEXT.md); ADRs: [0001 clean-room monolith](../../docs/adr/0001-backend-theme-clean-room-monolith.md), [0002 company Brand Tokens CSS vars](../../docs/adr/0002-company-brand-tokens-css-vars.md)
- Skills: `/grilling`, `/domain-modeling`, `/research`, `/prototype`, Odoo 19 skill when touching web client/assets
- Visual defaults: `theme-guide/` (Corporate Modern tokens + `screen.png` + `odoo-home-screen.png`)
- Structural reference only: `reference-only/` (MuK) — do not fork or vendor
- Standing prefs: module **Tweak** (`extra-addons/tweak/`); Community 19 only (`web_enterprise` excluded); company-owned Brand Tokens (CSS vars from active company; Theme Settings edits Settings company) + User Shell Prefs = Apps Sidebar mode + Color scheme ([User Shell Pref exact set](issues/09-user-shell-pref-set.md), [Dark mode switch UX](issues/14-dark-mode-switch-ux.md)); Font allowlist ([Font allowlist](issues/10-font-allowlist.md)); Settings → Backend Theme + required user-menu link; light-touch login; Home = Operator console (wrap glass plaques, Signal live rail, mono tags, `>` filter; paper + optional company image) — see [Home launcher visual acceptance](issues/07-home-launcher-visual-acceptance.md); in-app shell = Soft SaaS dock with collapsible Apps Sidebar (hover ↔ expand) — see [In-app shell visual acceptance](issues/08-in-app-shell-visual-acceptance.md)
- Theme Settings Preview ([Theme Settings live preview UX](issues/17-theme-settings-live-preview-ux.md)): embedded mock rail (not live session paint); all Company Theme fields; preview-only Light|Dark + Home|In-app (default In-app; In-app = Soft SaaS + thin `screen.png` stub, always Expanded); sticky Soft dock card rail at **50dvw** / narrow collapse ([Theme Settings preview visual acceptance](issues/19-theme-settings-preview-visual-acceptance.md)); draft-faithful updates — post-save: reload if Settings company = active, else persist-only; login = next load ([Theme Settings save vs soft-apply](issues/16-theme-settings-save-apply.md))
- Login is `web.assets_frontend` / QWeb — Brand Tokens for login must be injected separately from the backend `$o-*` SCSS pipeline (see [Login branding hooks](issues/11-login-branding-hooks.md))
- Brand Tokens (from research): Primary, Brand (navbar), Destructive, Background, Surface, Foreground, Sidebar — light+dark, stored as `#RRGGBB` hex on the company; live paint = CSS custom properties on Tweak surfaces ([Company-scoped colors vs global SCSS assets](issues/12-company-scoped-vs-global-scss.md)); backend inject = early QWeb `<style>` on `web.webclient_bootstrap` from `cids` (+ `session_info` tokens) — [Backend Brand Token CSS injection seam](issues/15-backend-brand-token-css-injection.md); static module SCSS bakes Corporate Modern `$o-*` defaults only — no MuK color `ir.asset` replace
- Dark mode is not free on Community: Backend Theme must enable `color_scheme()` and dark bundle for scheme switching (see [Community dark mode asset enablement](issues/13-community-dark-mode-assets.md)); Color scheme = User Shell Pref (Light|Dark; Preferences + user-menu; user field + cookie; always reload — [Dark mode switch UX](issues/14-dark-mode-switch-ux.md)); editable Brand Tokens still paint via company CSS vars (light+dark pairs; live `--tweak-*` aliases follow `color_scheme` on bootstrap)
- ADR: [0002 company Brand Tokens via CSS variables](../../docs/adr/0002-company-brand-tokens-css-vars.md)

## Decisions so far

- [MuK color and branding asset pipeline](issues/01-muk-color-asset-pipeline.md) — global `ir.attachment`+`ir.asset` SCSS replace (light/dark); company binaries for images; mirror apply path, not SCSS-as-source-of-truth
- [Odoo 19 Home and shell extension seams](issues/02-home-shell-extension-seams.md) — Home = restyle `web.NavBar.AppsMenu` (no Enterprise HomeMenu); Apps Sidebar = new WebClient child + layout override
- [theme-guide tokens to Odoo SCSS mapping](issues/03-theme-guide-odoo-token-map.md) — OKLCH → hex `$o-*` on `_assets_primary_variables` + `assets_web_dark`; Brand Tokens = Primary/Brand/Destructive/Background/Surface/Foreground/Sidebar (light+dark); rest fixed
- [Login branding hooks](issues/11-login-branding-hooks.md) — reuse company logo route; favicon = company Binary + `web.layout` `x_icon`; login colors = login-scoped CSS variables (frontend `$primary` ≠ `$o-brand-primary`)
- [Community dark mode asset enablement](issues/13-community-dark-mode-assets.md) — Community never loads `web.assets_web_dark` (`color_scheme()` always light); Backend Theme must enable dark + own dark surfaces; editable Brand Tokens paint via CSS vars (see [Company-scoped colors vs global SCSS assets](issues/12-company-scoped-vs-global-scss.md))
- [Module technical and display name](issues/04-module-technical-display-name.md) — technical `tweak`, Apps name **Tweak**, summary “Community backend theme — branding, shell, and Theme Settings”
- [Density and radius presets](issues/06-density-radius-presets.md) — radius: 0–24px slider + None/Sharp/Soft/Rounded snaps (default Soft 8); density: Compact/Comfortable/Spacious only (12/16/20, default Comfortable); company-wide shell+list/form/kanban/search
- [Home launcher visual acceptance](issues/07-home-launcher-visual-acceptance.md) — done = Operator console (A): Brand navbar, wrap glass plaques with Signal live rail, JetBrains Mono tags, `>` command filter, paper/optional company bg
- [In-app shell visual acceptance](issues/08-in-app-shell-visual-acceptance.md) — done = Soft SaaS dock (B): sidebar company lockup, Surface navbar + crumbs CP; collapsible icon-only rail; collapsed hover = ↔ cursor + expand icon (not ↔ as the button)
- [User Shell Pref exact set](issues/09-user-shell-pref-set.md) — v1 = Apps Sidebar mode + Color scheme; Preferences canonical; sidebar chrome sync + user-menu scheme toggle; no company sidebar/scheme default; branding/density/radius stay Company Theme
- [Font allowlist](issues/10-font-allowlist.md) — 14 OFL/Apache families (7 sans / 3 serif / 4 mono); defaults Inter + JetBrains Mono; `static/fonts/<family>/` woff2 + license file; no CDN
- [Company-scoped colors vs global SCSS assets](issues/12-company-scoped-vs-global-scss.md) — per-company Brand Tokens via CSS vars (narrow Tweak-surface paint); static `$o-*` defaults; no MuK color replace; paint = active company, edit = Settings company
- [Backend Brand Token CSS injection seam](issues/15-backend-brand-token-css-injection.md) — QWeb `<style>` on `web.webclient_bootstrap` from `cids` (+ session_info tokens); reload on company switch
- [Curated Theme Settings field inventory](issues/05-theme-settings-field-inventory.md) — Identity→Colors→Typography→Layout; role labels; Light|Dark paired rows; three resets (colors / layout / images; Logo untouched); fixed = non-Brand tokens + shell prefs + scheme switch
- [Dark mode switch UX](issues/14-dark-mode-switch-ux.md) — Color scheme User Shell Pref (Light|Dark, default Light); Preferences + user-menu toggle; `res.users` + cookie mirror; always reload; no System follow
- [Theme Settings preview embed seam](issues/18-theme-settings-preview-embed-seam.md) — `view_widgets` OWL widget in Theme Settings `<app>` + sticky CSS rail; drafts via `props.record.data`; no client action / bootstrap drafts ([research](research/theme-settings-preview-embed-seam.md))
- [Theme Settings save vs soft-apply](issues/16-theme-settings-save-apply.md) — no soft-apply; Save/Reset reload when Settings company = active, else persist-only; login = next full load
- [Theme Settings live preview UX](issues/17-theme-settings-live-preview-ux.md) — embedded mock; all Company Theme fields; preview-only Light|Dark; Home|In-app (default In-app, Soft SaaS + thin `screen.png` stub, Expanded-only); sticky rail / narrow collapse; draft-bound (debounce hex); Save ungated
- [Theme Settings preview visual acceptance](issues/19-theme-settings-preview-visual-acceptance.md) — done = Soft dock card (B) at 50dvw; Operator console + Soft SaaS Expanded miniatures; draft-readable Brand Token / density / radius / fonts
- [Home app order without homemenu_config](issues/20-home-app-order-without-homemenu-config.md) — v1 = menu-service order only; no Tweak homemenu_config / drag-reorder
- [Mobile Home vs Apps Sidebar](issues/21-mobile-home-vs-apps-sidebar.md) — hide Apps Sidebar below `md`; Home = full-viewport Operator console via AppsMenu seam; no dual mobile sidebars
- [Chatter and dialog polish depth](issues/22-chatter-dialog-polish-depth.md) — tokens + density/radius only; no MuK-depth chatter/dialog restyle
- [Curated view polish depth](issues/23-curated-view-polish-depth.md) — Soft SaaS continuity via Brand Tokens + density/radius on list/form/kanban/search; no per-widget redesign

## Not yet specified

_(empty — decision frontier clear. Spec: [spec.md](spec.md). Full-module map: [docs/superpowers/specs/2026-07-25-tweak-full-module-map-design.md](../../docs/superpowers/specs/2026-07-25-tweak-full-module-map-design.md). Plans: [01](../../docs/superpowers/plans/2026-07-25-tweak-ticket-01-scaffold.md) · [02](../../docs/superpowers/plans/2026-07-25-tweak-ticket-02-brand-token-paint.md) · [03](../../docs/superpowers/plans/2026-07-25-tweak-ticket-03-color-scheme-dark.md) · [04](../../docs/superpowers/plans/2026-07-25-tweak-ticket-04-theme-settings.md) · [05](../../docs/superpowers/plans/2026-07-25-tweak-ticket-05-login-branding.md) · [06](../../docs/superpowers/plans/2026-07-25-tweak-ticket-06-apps-sidebar.md) · [07](../../docs/superpowers/plans/2026-07-25-tweak-ticket-07-home-operator-console.md) · [08](../../docs/superpowers/plans/2026-07-25-tweak-ticket-08-theme-settings-preview.md) · [09](../../docs/superpowers/plans/2026-07-25-tweak-ticket-09-curated-view-polish.md). Build tickets: [tickets/01–09](tickets/). Frontier: finish/verify [01](tickets/01-tweak-scaffold-corporate-modern.md) then [02](tickets/02-company-theme-brand-token-paint.md).)_

## Out of scope

- Odoo Enterprise / `web_enterprise` coexistence
- Forking or redistributing MuK packages as the product
- Full design-token editor (every `theme-guide` variable)
- Deep restyle of calendar/graph/pivot/gantt beyond shared tokens
- Full custom login layout / marketing landing
- Runtime Google Fonts / CDN font loading
- Website (frontend) themes
- Painting the **real** session shell from Theme Settings **drafts** (preview is an embedded mock only; post-save is reload / persist-only per [Theme Settings save vs soft-apply](issues/16-theme-settings-save-apply.md))
- Login page as a Theme Settings Preview scene
- User-reorderable Home app order / MuK `homemenu_config` polyfill (v1 = menu-service order only — [Home app order without homemenu_config](issues/20-home-app-order-without-homemenu-config.md))
- Deep MuK-parity chatter/dialog redesign ([Chatter and dialog polish depth](issues/22-chatter-dialog-polish-depth.md))
- Per-widget list/form/kanban/search redesign beyond Soft SaaS token continuity ([Curated view polish depth](issues/23-curated-view-polish-depth.md))
