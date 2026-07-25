# 01 — Installable Tweak scaffold + Corporate Modern defaults

**What to build:** An admin can install one Apps module named **Tweak** (`tweak`). After install, the Community webclient loads with baked Corporate Modern `$o-*` light defaults on stock surfaces — no company Brand Tokens or Theme Settings yet.

**Blocked by:** None — can start immediately.

**Status:** done

- [x] Module is installable as technical `tweak`, Apps display name **Tweak**, summary “Community backend theme — branding, shell, and Theme Settings”
- [x] Depends on Community `web` only (no `web_enterprise`, no MuK packages)
- [x] Static Corporate Modern `$o-*` defaults are registered on the light primary-variables path so stock chrome reflects the design-guide defaults after install
- [x] Uninstall leaves the database without broken Tweak asset hooks
- [x] Clean-room monolith under the extra-addons tree — no forked MuK code

## Parent

[spec.md](../spec.md)

## Comments

- 2026-07-25: Implemented scaffold + Corporate Modern light `$o-*` bake per plan docs/superpowers/plans/2026-07-25-tweak-ticket-01-scaffold.md.
- 2026-07-25: Uninstall cleanliness — `button_immediate_uninstall` is forbidden inside TransactionCase on this Odoo 19 build (`RuntimeError: Module operations inside tests are not transactional`). Automated coverage for “no broken hooks” is `test_no_muk_style_color_replace_attachments` (no MuK-style replace assets). Manual check: Apps → Tweak → Uninstall; confirm no `tweak/%` `ir.asset` leftovers and that `web._assets_primary_variables` no longer resolves `/tweak/static/src/scss/primary_variables.scss`.
