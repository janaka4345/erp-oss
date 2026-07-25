# 0002. Company Brand Tokens via CSS variables (not global SCSS replace)

MuK paints brand colors with database-global `ir.attachment` + `ir.asset` replace on `_assets_primary_variables` / `assets_web_dark`. Tweak’s Company Theme owns Brand Tokens per company, so that path cannot be the product model.

**Decision:** Persist Brand Tokens on the company; paint Tweak-owned chrome (Home, Apps Sidebar, Soft SaaS shell, login, curated views wired to the tokens) with **runtime CSS custom properties** from the user’s **active company**. Theme Settings edits the **company selected in Settings**. Bake Corporate Modern defaults into **static module SCSS** `$o-*` for stock widgets; do **not** use MuK-style attachment replace for Brand Tokens. Stock Sass-compiled accents that we don’t restyle stay on those baked defaults in v1.

Backend first-paint seam (research): early QWeb `<style>` on `web.webclient_bootstrap`, company from `cids` cookie — see [Backend Brand Token CSS injection seam](../../.scratch/odoo-backend-theme/issues/15-backend-brand-token-css-injection.md).
