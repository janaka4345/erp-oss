# 03 — Color scheme User Shell Pref + Community dark enablement

**What to build:** Each user can choose Color scheme Light or Dark (default Light, no System follow). Preferences is canonical; a user-menu toggle writes the same pref, mirrors the `color_scheme` cookie, and always full-reloads. Community dark assets actually load; live `--tweak-*` aliases follow the scheme.

**Blocked by:** 02 — Company Theme fields + Brand Token paint contract

**Status:** ready-for-agent

- [ ] Color scheme User Shell Pref on the user (Light|Dark, default Light); no company-wide Color scheme
- [ ] Preferences exposes Color scheme; user-menu toggle writes the same field
- [ ] Cookie `color_scheme` is mirrored on login and every switch
- [ ] Every Color scheme change triggers a full webclient reload (no live CSS-only swap)
- [ ] `color_scheme()` returns the user’s scheme; dark bundle + Tweak dark surfaces load when Dark
- [ ] Bootstrap live `--tweak-*` aliases follow Light|Dark Brand Token pairs for the active company
- [ ] Tests lock User Shell Prefs (scheme): persistence, cookie mirror, dark `color_scheme()` when pref is Dark

## Parent

[spec.md](../spec.md)

## Comments
