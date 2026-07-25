# Tweak (Backend Theme)

Status: ready-for-agent

Product spec for Odoo 19 Community Backend Theme **Tweak**. Domain language: [CONTEXT.md](../../CONTEXT.md). Architecture: [ADR 0001](../../docs/adr/0001-backend-theme-clean-room-monolith.md), [ADR 0002](../../docs/adr/0002-company-brand-tokens-css-vars.md). Decision map: [map.md](map.md).

## Problem Statement

Odoo 19 Community’s stock web client looks generic and is hard for multi-company admins to brand. Third-party themes either fork MuK’s multi-module stack, paint colors as database-global SCSS replaces (not company-owned), or assume Enterprise dark assets. Operators need one installable product that brands the shell per company, gives each user Light/Dark and Apps Sidebar control, and lets admins preview Theme Settings drafts without painting the live session.

## Solution

Ship **Tweak** — a single clean-room monolith under `extra-addons/tweak/` — that:

- Owns **Company Theme** (Brand Tokens, logo/favicon/Home background, Font allowlist pickers, Density, Corner radius) edited in Theme Settings for the Settings company and painted from the **active** company via CSS custom properties.
- Owns **User Shell Prefs** (Apps Sidebar mode + Color scheme) in Preferences, with Soft SaaS chrome and user-menu writers for the same prefs.
- Restyles **Home** as the Operator console and the in-app shell as a Soft SaaS dock with collapsible Apps Sidebar.
- Embeds a draft-bound **Theme Settings Preview** mock (Home | In-app) that never paints the live session; Save/Reset reload only when Settings company = active.
- Enables Community **Color scheme** (dark bundle) and light-touch **login** branding via a separate frontend CSS-var path.
- Applies Soft SaaS continuity (tokens + density/radius) to list/form/kanban/search and light chatter/dialog polish — no per-widget redesign.

## User Stories

1. As an admin, I want to install one Apps module named **Tweak**, so that the full Backend Theme arrives without optional companion addons.
2. As an admin, I want Theme Settings under Settings → Backend Theme, so that Company Theme lives with other company configuration.
3. As an admin, I want a user-menu link into Theme Settings, so that I can open branding without hunting the Settings app.
4. As an admin, I want Theme Settings to edit the company selected in Settings, so that multi-company branding is explicit.
5. As a user, I want the live shell to paint Brand Tokens from my **active** company, so that switching company updates chrome colors.
6. As an admin, I want Brand Tokens Primary, Brand (Navbar), Destructive, Background (Page background), Surface, Foreground (Text), and Sidebar (Apps Sidebar), each with Light and Dark hex values, so that both schemes stay on-brand.
7. As an admin, I want role labels on color rows (not raw token jargon alone), so that I know what each swatch affects.
8. As an admin, I want Reset colors to restore Corporate Modern Brand Token defaults for all light+dark pairs, so that I can undo experiments safely.
9. As an admin, I want to set the company Logo via the normal company logo field, so that I do not maintain a parallel Tweak logo.
10. As an admin, I want a company Favicon Binary that feeds `web.layout` `x_icon`, so that browser tabs show our mark.
11. As an admin, I want an optional Home background image under a paper Brand Token veil, so that Home can show company imagery without losing readability.
12. As an admin, I want Reset images to clear Favicon and Home background only (Logo untouched), so that identity resets are precise.
13. As an admin, I want Sans / Serif / Mono pickers limited to the Font allowlist, so that fonts stay licensed and offline.
14. As an admin, I want defaults Inter / Merriweather / JetBrains Mono, so that Corporate Modern typography works out of the box.
15. As an admin, I want Density Compact / Comfortable / Spacious (default Comfortable), so that spacing is preset rather than a free slider.
16. As an admin, I want Corner radius 0–24px with None/Sharp/Soft/Rounded snaps (default Soft 8), so that roundness is tunable but guided.
17. As an admin, I want Reset layout to restore fonts + Density + Corner radius defaults, so that typography/layout experiments reset together.
18. As an admin, I want Theme Settings sections Identity → Colors → Typography → Layout, so that the form reads as a curated product surface.
19. As an admin, I want Theme Settings to exclude Apps Sidebar mode and Color scheme, so that personal shell prefs stay personal.
20. As an admin, I want an embedded Theme Settings Preview that shows draft Company Theme values, so that I can judge branding before Save.
21. As an admin, I want Preview scenes Home | In-app (default In-app), so that I can check both launcher and Soft SaaS dock miniatures.
22. As an admin, I want preview-only Light|Dark that defaults to my current Color scheme and does not write User Shell Prefs, so that exploring dark drafts does not flip my session.
23. As an admin, I want the In-app preview sidebar always Expanded, so that the Soft SaaS dock is readable in the rail without Collapsed/Hidden controls.
24. As an admin, I want the In-app preview to use a thin `screen.png`-vernacular stub (not a full dashboard collage), so that the rail stays quiet.
25. As an admin, I want Preview on a sticky Soft dock card rail (~50dvw wide) that collapses above Save on narrow viewports, so that drafts stay visible while editing.
26. As an admin, I want Preview to update from unsaved form values (short debounce on hex typing) and after Resets, ungated by Save, so that the mock is draft-faithful.
27. As an admin, I want drafts never to paint the live session shell, so that unfinished branding cannot surprise other users of my session.
28. As an admin, when I Save or Reset and Settings company equals my active company, I want a full webclient reload, so that live CSS vars and shell match what I saved.
29. As an admin, when I Save or Reset a non-active company, I want persistence only (no reload / no live paint change), so that editing another company does not disrupt my current session.
30. As a visitor on the login page, I want the next full load after a Brand Token/logo/favicon save to show updated login branding, so that login stays light-touch without soft-apply.
31. As a user, I want Home to be a full-viewport Operator console of installed apps only, so that launching feels like instrument plaques not a stock apps dropdown.
32. As a user, I want glass plaques with a Signal live rail and JetBrains Mono name tags, so that Home matches the accepted visual prototype.
33. As a user, I want a `>` command strip to filter installed apps, so that I can find apps without drag-reorder.
34. As a user, I want Home app order from the menu service only, so that v1 stays simple and consistent with core menus.
35. As a user, I want Home’s top Brand bar with systray and user menu, so that notifications and account stay reachable on Home.
36. As a user, I want Home to follow my Color scheme and active-company Brand Tokens (paper Background by default; optional company image), so that Home stays on-brand.
37. As a user, I want short staggered plaque motion that respects `prefers-reduced-motion`, so that Home feels alive without harming accessibility.
38. As a user inside an app, I want a Soft SaaS dock Apps Sidebar with company lockup, so that navigation matches the accepted in-app prototype.
39. As a user, I want Apps Sidebar modes Expanded, Collapsed, and Hidden (default Expanded), so that I can choose density of left chrome.
40. As a user, I want Collapsed mode as an icon-only rail where hover shows ↔ cursor and a panel-expand icon (not ↔ as the button glyph), so that expand affordance is clear.
41. As a user, I want collapse/expand chrome to write the same Apps Sidebar User Shell Pref (not session-only state), so that the mode persists.
42. As a user, I want Preferences to be the canonical place for Apps Sidebar mode and Color scheme, so that Hidden users can recover the sidebar and scheme is discoverable.
43. As a user, I want Light or Dark Color scheme (default Light, no System follow), so that appearance is an explicit personal choice.
44. As a user, I want a user-menu Color scheme toggle that always full-reloads, so that dark assets and `--tweak-*` aliases rebind correctly.
45. As a user, I want Color scheme persisted on my user record and mirrored in the `color_scheme` cookie, so that bootstrap and assets agree after login and switches.
46. As a user on a narrow viewport (&lt; `md`), I want the Apps Sidebar hidden, so that I am not stuck with dual mobile sidebars.
47. As a user on mobile, I want Home still as Operator console via the AppsMenu seam when opened, so that launching stays consistent on small screens.
48. As a user, I want list/form/kanban/search to feel continuous with Soft SaaS (Brand Tokens + Density + Corner radius), so that curated views match the shell without per-widget redesign.
49. As a user, I want chatter and dialogs to pick up the same tokens/density/radius only, so that they match Soft SaaS material without a MuK-depth redesign.
50. As a user, I want calendar/graph/pivot/gantt to inherit only shared tokens already reached by global vars, so that deep chart chrome stays out of v1.
51. As a multi-company user, I want `session_info` to carry Brand Token hexes for allowed companies, so that client code can reason about company branding.
52. As an implementer, I want static Corporate Modern `$o-*` defaults in module SCSS for stock widgets we do not restyle, so that non-token surfaces stay coherent.
53. As an implementer, I want no MuK-style `ir.attachment`+`ir.asset` SCSS replace for Brand Tokens, so that colors stay company-owned CSS vars.
54. As an admin uninstalling Tweak, I want cleanup of Tweak-owned assets/hooks without leaving broken replaces, so that the database returns to stock Community behavior.

## Implementation Decisions

### Packaging and name

- One installable clean-room monolith: technical module `tweak`, Apps display name **Tweak**, summary “Community backend theme — branding, shell, and Theme Settings”, path under `extra-addons/tweak/`.
- Community 19 only; no `web_enterprise` coexistence requirement.
- MuK under `reference-only/` is structural reference only — do not fork, vendor, or redistribute as the product.
- Internal folders may separate concerns; package boundary stays one module (ADR 0001).

### Ownership split

- **Company Theme** (company record / Settings company): Brand Tokens (seven colors × Light|Dark as `#RRGGBB`), Logo (core company logo), Favicon Binary, Home background Binary, Font allowlist Sans/Serif/Mono, Density, Corner radius.
- **User Shell Prefs** (`res.users`, Preferences canonical): Apps Sidebar mode (Expanded|Collapsed|Hidden, default Expanded); Color scheme (Light|Dark, default Light; no System follow).
- **Paint company** = active company from `cids` ∩ allowed companies (fallback user default). **Edit company** = company selected in Settings / Theme Settings.
- No company-wide default for Apps Sidebar mode or Color scheme.

### Brand Tokens and assets

- Editable Brand Tokens: Primary, Brand, Destructive, Background, Surface, Foreground, Sidebar — each light+dark hex on the company.
- Live paint = CSS custom properties on Tweak-owned surfaces (Home, Apps Sidebar, Soft SaaS chrome, login, curated views wired to tokens).
- Backend first paint: early QWeb inline `<style>` on `web.webclient_bootstrap` (head, before screen assets), resolving paint company from `cids`; also attach light+dark hex on `session_info.user_companies.allowed_companies`.
- Live `--tweak-*` aliases follow `color_scheme()` on bootstrap.
- Static module SCSS bakes Corporate Modern `$o-*` defaults into `_assets_primary_variables` / dark bundle for stock widgets; **do not** use MuK color `ir.asset` replace for Brand Tokens (ADR 0002).
- Remaining theme-guide tokens stay fixed (not in Theme Settings).

### Community dark mode

- Stock Community hardcodes light and never loads `web.assets_web_dark`. Tweak must enable `color_scheme()` and the dark bundle, plus own dark surfaces.
- Color scheme switch: Preferences + user-menu toggle; persist on user + mirror `color_scheme` cookie on login and every switch; **always full reload** (no live CSS-only swap).

### Theme Settings UI

- Sections top→bottom: Identity → Colors → Typography → Layout.
- Identity: Logo (core), Favicon, Home background; footer **Reset images** (Favicon + Home bg; Logo untouched).
- Colors: paired Light|Dark hex per Brand Token with role labels; footer **Reset colors**.
- Typography: Sans / Serif / Mono from Font allowlist (defaults Inter / Merriweather / JetBrains Mono).
- Layout: Density (Compact 12 / Comfortable 16 / Spacious 20), Corner radius (0–24 step 1; snaps None 0 / Sharp 4 / Soft 8 / Rounded 12; default Soft 8); footer **Reset layout** (fonts + Density + radius).
- Labels never say database-global / system.
- Required user-menu entry into Theme Settings (separate from Color scheme toggle).

### Theme Settings Preview

- Embed seam: `view_widgets` OWL widget inside Theme Settings `<app>` on `res.config.settings` (`js_class="base_settings"`); drafts via `props.record.data`; sticky rail via CSS inside the app; isolated `--tweak-*` root for the mock.
- Not a client action; no bootstrap rewrite for drafts; fallback patch `SettingsPage` only if sticky-in-app fails.
- Drivers: all Company Theme fields; no User Shell Prefs.
- Preview-only Light|Dark (local widget state); Home | In-app scenes (default In-app); In-app always Expanded Soft SaaS + thin `screen.png` stub; Login is not a scene.
- Visual acceptance: Soft dock card (prototype variant B) at ~50dvw; narrow collapse above Save.
- Draft-bound updates; short debounce for hex typing; Resets re-drive preview; Save does not gate preview.

### Save / apply

- No soft-apply of drafts to the live session.
- Save/Reset: full-page webclient reload when Settings company = active; else persist-only.
- Login branding: next full login page load only.

### Shell extension seams

- **Home**: restyle `web.NavBar.AppsMenu` into full-viewport Operator console (no Enterprise HomeMenu). Visual acceptance = prototype variant A (Operator console).
- **Apps Sidebar**: new WebClient child + CSS grid layout override. Visual acceptance = prototype variant B (Soft SaaS dock).
- Supporting: OWL inherit/patch, SCSS bundles, QWeb bootstrap, systray/user_menuitems, core menu service.
- Home app order = menu-service / `getApps()` order only — no Tweak `homemenu_config` or drag-reorder in v1.

### Mobile

- Below `md`: hide/unmount Apps Sidebar; use core mobile AppsMenu for app switching; Home remains Operator console via the same AppsMenu seam when opened.
- At/above `md`: Soft SaaS dock follows User Shell Pref mode.

### Font allowlist

- 14 families bundled as woff2 under the module with license files (SIL OFL 1.1 or Apache-2.0): Sans — Inter (default), Roboto, Open Sans, Source Sans 3, IBM Plex Sans, Lato, Nunito Sans; Serif — Merriweather, Lora, Source Serif 4; Mono — JetBrains Mono (default), Fira Code, Source Code Pro, IBM Plex Mono.
- No CDN / runtime Google Fonts.

### Login

- Light-touch: keep stock login markup; reuse company logo route; favicon via company Binary + `web.layout` `x_icon`; inject primary/background Brand Tokens as login-scoped CSS variables on the login layout (frontend Bootstrap `$primary` ≠ `$o-brand-primary` — separate from backend `$o-*` pipeline).

### View polish depth

- List/form/kanban/search: Soft SaaS continuity via Brand Tokens + Density + Corner radius on shared hooks; stock structure retained.
- Chatter/dialogs: same depth class only — no MuK-parity redesign.
- Calendar/graph/pivot/gantt: shared tokens only.

### Prototype locks (visual)

Decision-rich visuals live in throwaway prototypes (keep the answer, not the HTML as runtime):

- Home Operator console: `prototypes/home-launcher/` `?variant=A`
- Soft SaaS dock: `prototypes/in-app-shell/` `?variant=B`
- Theme Settings Preview Soft dock card: `prototypes/theme-settings-preview/` `?variant=B` @ 50dvw

Corporate Modern reference hexes used in prototypes: ink `#1E293B`, paper `#F8FAFC`, panel `#FFFFFF`, Signal `#6366F1`, danger `#EF4444`, hairline `#D1D5DB`, muted `#6B7280`, sidebar `#F3F4F6`, radius `8px`, Comfortable `16px`.

## Testing Decisions

### What makes a good test

Test **external behavior** at the seams below — observable HTML/session/cookie/ORM outcomes — not internal helper structure, SCSS variable names inside the compiler, or OWL component tree shape. Prefer one assertion cluster per seam contract. Do not assert MuK attachment-replace behavior; Tweak’s Brand Tokens are company fields + CSS vars.

### Seams (confirmed)

1. **Brand Token paint contract** — Given Brand Tokens on a company and that company active (`cids`): webclient bootstrap exposes the CSS custom properties; `session_info` carries light+dark hexes for allowed companies. Paint follows active company; Theme Settings edits Settings company. Save/Reset → full reload only when Settings company = active; otherwise persist-only. Login branding applies on the next full login load.
2. **User Shell Prefs** — Apps Sidebar mode and Color scheme persist on the user; Preferences is canonical; chrome / user-menu writers update the same prefs; Color scheme always full-reloads and mirrors the cookie; `color_scheme()` enables the dark bundle when Dark.
3. **Theme Settings Preview isolation** — Embedded mock binds to unsaved form drafts (all Company Theme fields). Preview-only Light|Dark and Home|In-app do not write User Shell Prefs or paint the live session shell.

Visual Home / Soft SaaS / Preview-rail acceptance is locked by prototypes + manual/tour checks, not as the primary unit seam.

### Modules under test

- The `tweak` module only (plus core `web` / `base` behaviors it extends). No tests that require `web_enterprise` or installed MuK packages.

### Prior art

- Core `web`: `HttpCase` session_info / assets / login patterns; QUnit/HOOT for client widgets where needed.
- MuK reference (shape only): `TransactionCase` / `HttpCase` around session_info and settings editors — adapt to company fields + CSS-var assertions, not SCSS replace.

### Suggested coverage map

| Seam | Likely style | Examples |
|------|----------------|----------|
| Brand Token paint | `HttpCase` + optional `TransactionCase` | Bootstrap HTML contains expected custom properties for active company; `get_session_info` includes token hexes; non-active Settings company save leaves active paint unchanged |
| User Shell Prefs | `TransactionCase` / `HttpCase` | User fields persist; cookie mirror on scheme change; `color_scheme()` dark when pref Dark |
| Preview isolation | OWL/QUnit or HttpCase tour | Draft changes do not mutate user Color scheme / live company CSS vars; widget reads form record data |
| Resets | `TransactionCase` | Reset colors/layout/images touch only their buckets; Reset images leaves Logo |

## Out of Scope

- Odoo Enterprise / `web_enterprise` coexistence
- Forking or redistributing MuK packages as the product
- Full design-token editor (every `theme-guide` variable)
- Deep restyle of calendar/graph/pivot/gantt beyond shared tokens
- Full custom login layout / marketing landing
- Runtime Google Fonts / CDN font loading
- Website (frontend) themes
- Painting the **real** session shell from Theme Settings **drafts** (preview is an embedded mock only)
- Login page as a Theme Settings Preview scene
- User-reorderable Home app order / MuK `homemenu_config` polyfill
- Deep MuK-parity chatter/dialog redesign
- Per-widget list/form/kanban/search redesign beyond Soft SaaS token continuity
- Soft-apply / live CSS swap for Color scheme without reload
- Company-wide default Apps Sidebar mode or Color scheme

## Further Notes

- Wayfinder decisions **01–23** under `issues/` are resolved and folded into this spec; do not re-open product shape in implementation tickets unless a build blocker forces an ADR.
- Research write-ups under `research/` and MuK under `reference-only/` are supporting evidence, not product locks beyond what this spec and ADRs state.
- Visual defaults and screenshots: `theme-guide/` (Corporate Modern tokens, `screen.png`, `odoo-home-screen.png` as reference — dark rayed Home screenshot is not the product default).
- Build tickets: [tickets/01–09](tickets/) (`ready-for-agent`). Frontier: [01 — Installable Tweak scaffold](tickets/01-tweak-scaffold-corporate-modern.md). Work one ticket per fresh session with `/implement`.
