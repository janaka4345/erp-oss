# MuK color and branding asset pipeline

Type: research
Status: resolved
Blocked by:

## Question

How do the MuK reference modules (`muk_web_colors`, `muk_web_theme`, related) persist and apply dynamic brand colors / assets in Odoo 19 (models, `ir.asset` / SCSS attachment, light vs dark bundles, reset)? What patterns should a clean-room Backend Theme mirror versus avoid?

## Answer

MuK persists **colors as customized SCSS** (`ir.attachment` at `/_custom/<bundle><url>` + `ir.asset` `replace`), not as company/config fields. Light tokens hit `web._assets_primary_variables` (`colors_light.scss`); dark hit `web.assets_web_dark` (`colors_dark.scss`, documented as Enterprise). Theme shell colors reuse the same editor against `muk_web_theme/.../colors.scss`. **Favicon / Home background / appsbar logo** are company Binary fields + layout/session/`/web/image`. Reset deletes the custom attachment+asset (and often client-reloads); uninstall hooks clean color overrides.

**Mirror:** attachment+`ir.asset` replace apply path, light/dark bundle split when dark exists, Settings as editor UI, uninstall cleanup, company binaries for images, override `$o-brand-*` from a small token set.  
**Avoid:** SCSS-as-sole-source (global, not Company Theme), fragile `$mk_*` regex edits, assuming Community loads dark bundles, hiding dark UI while still resetting dark assets, forking MuK/Website code or multi-module packaging.

Full write-up: [research/muk-color-asset-pipeline.md](../research/muk-color-asset-pipeline.md).

## Comments

Fog for parent (no new tickets created): company-scoped Brand Tokens vs global bundle replace; Community light/dark enablement; Save vs reload; which reset buckets are independent.
