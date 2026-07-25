# Company-scoped colors vs global SCSS assets

Type: grilling
Status: resolved
Blocked by: 01, 03

## Question

Company Theme owns Brand Tokens, but the MuK-style apply path (`ir.attachment` + `ir.asset` replace on `_assets_primary_variables` / `assets_web_dark`) is **database-global**, not per-company. How should v1 reconcile that — accept global color assets with company-only binaries (logo/favicon/Home image), inject per-company CSS another way, or restrict multi-company rebranding?

## Answer

**Inject per-company CSS — do not accept global Brand Token assets, and do not restrict multi-company rebranding to binaries-only.**

1. **v1 Brand Tokens are per-company** — active company change repaints Tweak chrome colors, not only logo/favicon/Home image.
2. **Paint path:** runtime **CSS custom properties** from company-stored hex tokens (same spirit as [Login branding hooks](11-login-branding-hooks.md)). **No** MuK `ir.attachment` + `ir.asset` replace for Brand Tokens.
3. **Narrow paint:** Home, Apps Sidebar, Soft SaaS chrome, login, and curated views wired to those vars. Stock Sass `$o-*` chrome stays **Corporate Modern defaults** from **static module SCSS** (not DB replace).
4. **Paint = user’s active company; edit = company selected in Theme Settings;** tokens stored on that company.
5. **Binaries** remain company Binary fields as already decided.

ADR: [0002 company Brand Tokens via CSS variables](../../../docs/adr/0002-company-brand-tokens-css-vars.md). Backend injection seam: [Backend Brand Token CSS injection seam](15-backend-brand-token-css-injection.md).

## Comments

- Context: [MuK color and branding asset pipeline](01-muk-color-asset-pipeline.md), [theme-guide tokens to Odoo SCSS mapping](03-theme-guide-odoo-token-map.md), Notes lock on company-owned Brand Tokens.
- Login already needs a separate per-paint path ([Login branding hooks](11-login-branding-hooks.md)).
- 2026-07-25: claimed; grilled (multi-company paint, CSS-var path, narrow scope, edit vs paint company, drop MuK color replace); human confirmed package; resolved.
