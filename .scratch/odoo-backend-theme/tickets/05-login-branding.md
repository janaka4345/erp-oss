# 05 — Light-touch login branding

**What to build:** The login page (next full load) shows the company logo, company Favicon, and login-scoped Brand Token CSS variables for primary/background — without a custom login layout or marketing landing.

**Blocked by:** 02 — Company Theme fields + Brand Token paint contract

**Status:** done

- [x] Login reuses the company logo binary route (core logo / `logo_web`)
- [x] Favicon comes from the company Favicon Binary via `web.layout` `x_icon`
- [x] Primary/background Brand Tokens inject as login-scoped CSS variables on the login layout (separate from backend `$o-*` pipeline)
- [x] Stock login markup is preserved (light-touch only)
- [x] Branding updates appear on the next full login page load after save (no soft-apply)
- [x] Test covers observable login branding for an active/default company (logo/favicon/CSS vars present as specified)

## Parent

[spec.md](../spec.md)

## Comments

- 2026-07-25: Implemented light-touch login branding per plan docs/superpowers/plans/2026-07-25-tweak-ticket-05-login-branding.md.
