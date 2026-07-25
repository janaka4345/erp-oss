# 01 — Installable Tweak scaffold + Corporate Modern defaults

**What to build:** An admin can install one Apps module named **Tweak** (`tweak`). After install, the Community webclient loads with baked Corporate Modern `$o-*` light defaults on stock surfaces — no company Brand Tokens or Theme Settings yet.

**Blocked by:** None — can start immediately.

**Status:** ready-for-agent

- [ ] Module is installable as technical `tweak`, Apps display name **Tweak**, summary “Community backend theme — branding, shell, and Theme Settings”
- [ ] Depends on Community `web` only (no `web_enterprise`, no MuK packages)
- [ ] Static Corporate Modern `$o-*` defaults are registered on the light primary-variables path so stock chrome reflects the design-guide defaults after install
- [ ] Uninstall leaves the database without broken Tweak asset hooks
- [ ] Clean-room monolith under the extra-addons tree — no forked MuK code

## Parent

[spec.md](../spec.md)

## Comments
