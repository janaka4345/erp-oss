# Dark mode switch UX

Type: grilling
Status: resolved
Blocked by: 13

## Question

Since stock Community never loads dark CSS until `color_scheme()` is enabled, how should v1 expose light/dark switching — user-menu toggle, User Shell Pref, OS preference follow, cookie vs persisted user setting — and must a reload always follow the switch?

## Answer

**Color scheme is a User Shell Pref** — **Light | Dark** only, product default **Light**. No System / OS `prefers-color-scheme` follow in v1.

**Surfaces:** Preferences (canonical) + user-menu toggle; both write the same pref. Not on Theme Settings (Company Theme stays Brand Token Light|Dark *pairs*, not the active scheme). Amend [User Shell Pref exact set](09-user-shell-pref-set.md): prefs = Apps Sidebar mode + Color scheme.

**Persistence:** `res.users` field = source of truth; mirror to `color_scheme` cookie on login and on every switch so `IrHttp.color_scheme()` and secondary JS readers (charts, lazy dark) stay aligned.

**Reload:** always after a switch — write pref + cookie, then full webclient reload so QWeb selects the other CSS bundle and bootstrap rebinds `--tweak-*` aliases. No live CSS swap path in v1.

## Comments

- Fact base: [Community dark mode asset enablement](13-community-dark-mode-assets.md) — override `IrHttp.color_scheme()`, register both bundles, Community dark stub is thin so theme owns dark surfaces.
- Brand Token light/dark pairs paint via company CSS vars ([Company-scoped colors vs global SCSS assets](12-company-scoped-vs-global-scss.md)); scheme switch still needs dark bundle enablement for static/default surfaces.
- Injection: live `--tweak-*` aliases bind from `color_scheme()` on `web.webclient_bootstrap` ([Backend Brand Token CSS injection seam](15-backend-brand-token-css-injection.md)).
- Overlaps [User Shell Pref exact set](09-user-shell-pref-set.md); resolve which prefs include scheme.
- 2026-07-25: claimed; grilled ownership → values → surfaces → persistence → reload. Human confirmed package; resolved.
