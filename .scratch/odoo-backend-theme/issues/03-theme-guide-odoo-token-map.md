# theme-guide tokens to Odoo SCSS mapping

Type: research
Status: resolved
Blocked by:

## Question

How should `theme-guide` design tokens (OKLCH CSS variables in `styles-prferencec.md` / `DESIGN.md`) map onto Odoo 19 backend styling seams (`web/static/src/scss/primary_variables.scss`, backend assets, dark bundle)? Which tokens are Brand Tokens (settings-editable) vs fixed defaults, and what format should stored colors use?

## Answer

Bake theme-guide OKLCH into **hex SCSS** that overrides `$o-*` on `web._assets_primary_variables` (light) and `web.assets_web_dark` (dark)—MuK’s seam pattern, clean-room code. **Brand Tokens** (settings, light+dark `#RRGGBB`): Primary, Brand (navbar), Destructive, Background, Surface, Foreground, Sidebar. All other theme-guide tokens stay **fixed**. Store colors as hex (libsass + `widget="color"`), not OKLCH.

Full mapping table and citations: [research/theme-guide-odoo-token-map.md](../research/theme-guide-odoo-token-map.md).
