# 04 — Theme Settings editor + resets + save/apply

**What to build:** Admins edit Company Theme under Settings → Backend Theme (plus a user-menu link). Form sections Identity → Colors → Typography → Layout with the three resets. Font allowlist files ship with the module. Save/Reset full-reloads only when Settings company = active; otherwise persist-only. No User Shell Prefs on this form.

**Blocked by:** 02 — Company Theme fields + Brand Token paint contract

**Status:** ready-for-agent

- [ ] Theme Settings app/block edits the Settings company with sections Identity → Colors → Typography → Layout and role labels (no “database-global” / “system” wording)
- [ ] Identity: core Logo, Favicon, Home background; **Reset images** clears Favicon + Home background only (Logo untouched)
- [ ] Colors: paired Light|Dark hex pickers for all seven Brand Tokens; **Reset colors** restores Corporate Modern defaults for all pairs
- [ ] Typography: Sans/Serif/Mono pickers limited to the Font allowlist; allowlist woff2 + license files bundled (no CDN)
- [ ] Layout: Density Compact/Comfortable/Spacious; Corner radius 0–24 with None/Sharp/Soft/Rounded snaps; **Reset layout** restores fonts + Density + Corner radius
- [ ] User-menu link opens Theme Settings (separate from Color scheme toggle)
- [ ] Apps Sidebar mode and Color scheme are **not** on Theme Settings
- [ ] Save/Reset: full-page reload when Settings company = active; persist-only when editing another company
- [ ] Tests cover reset buckets (Logo untouched on Reset images) and the save/apply reload vs persist-only rule

## Parent

[spec.md](../spec.md)

## Comments
