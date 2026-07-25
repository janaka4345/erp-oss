# Theme Settings preview embed seam

Type: research
Status: resolved
Blocked by: 05

## Question

In Odoo 19 Community, how can Tweak mount a **sticky right-rail Theme Settings Preview** beside the Theme Settings `res.config.settings` form — binding draft field values into a scoped preview root (CSS custom properties + miniature shell) — and which stock seams fit (form widget, settings layout inheritance, client action, OWL component)?

## Answer

**Seam:** register a `view_widgets` OWL widget (e.g. `tweak_theme_preview`), place it via Theme Settings `<app>` inherit on `res.config.settings` (`js_class="base_settings"`). Bind drafts from `props.record.data` (reactive `useState` model); debounce CSS-var apply for hex typing. Sticky right rail = CSS inside the Theme Settings app (stock settings has left tabs + scroll only — no side-panel API). Preview-only Light|Dark / Home|In-app = local widget state on an isolated `--tweak-*` root. **Out:** client action; bootstrap rewrite for drafts; MuK fork (MuK has no preview). Fallback: patch `SettingsPage` only if sticky-in-app fails.

Findings: [theme-settings-preview-embed-seam.md](../research/theme-settings-preview-embed-seam.md).

## Comments

- Product intent (provisional until [Theme Settings live preview UX](17-theme-settings-live-preview-ux.md) resolves): embedded mock, not live session paint; sticky right rail / narrow collapse; draft-faithful updates; Home | In-app scenes; preview-only Light|Dark.
- Brand Tokens already paint via CSS vars ([Company-scoped colors vs global SCSS assets](12-company-scoped-vs-global-scss.md), [Backend Brand Token CSS injection seam](15-backend-brand-token-css-injection.md)) — preview should set the same vars on an isolated root, not rewrite bootstrap.
- Do not fork MuK; structural reference only under `reference-only/` if useful for comparison.
- Findings go under `research/theme-settings-preview-embed-seam.md`.
