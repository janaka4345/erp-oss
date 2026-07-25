# Odoo 19 Home and shell extension seams

Type: research
Status: resolved
Blocked by:

## Question

What are the supported (or least-fragile) Odoo 19 Community webclient extension points to restyle **Home** (apps launcher), the top navbar, and a persistent **Apps Sidebar** — OWL patches, XML inheritance, SCSS asset bundles — without depending on `web_enterprise`? What does MuK’s appsbar/theme actually hook, and what is core-owned?

## Answer

Community has no full-screen Home and no persistent Apps Sidebar. Stock launcher is `web.NavBar.AppsMenu` (desktop Dropdown + mobile slide-out). Least-fragile seams: OWL `t-inherit` + `patch` on NavBar/WebClient, SCSS via `web._assets_primary_variables` / `web.assets_backend`, QWeb inherit of `web.webclient_bootstrap`, registries (`systray`, `user_menuitems`), and core `menu` service. MuK theme turns the AppsMenu Dropdown into a full-viewport Home; MuK appsbar invents Apps Sidebar by injecting into `web.WebClient` and replacing flex layout with CSS grid. Both are addon-owned patterns on core-owned NavBar/WebClient/menu — not Enterprise APIs.

Full write-up: [research/home-shell-extension-seams.md](../research/home-shell-extension-seams.md)

## Comments

- Fog: `homemenu_config` used by MuK `app_menu` is not present on Community `res.users.settings` in this tree (soft-fails). Layout flex→grid override and dual mobile sidebars are the main implementation risks; see research §6.
