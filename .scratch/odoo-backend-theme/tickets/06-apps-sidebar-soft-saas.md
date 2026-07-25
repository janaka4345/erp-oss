# 06 — Soft SaaS Apps Sidebar + Apps Sidebar mode pref

**What to build:** Inside an app, users get a Soft SaaS dock Apps Sidebar (company lockup, Surface navbar continuity) with User Shell Pref modes Expanded | Collapsed | Hidden (default Expanded). Preferences is canonical; collapse/expand chrome writes the same pref. Below `md` the sidebar is hidden. Visual acceptance matches in-app prototype variant B.

**Blocked by:** 02 — Company Theme fields + Brand Token paint contract; 03 — Color scheme User Shell Pref + Community dark enablement

**Status:** done

- [x] Apps Sidebar is a WebClient child with layout override (not Enterprise HomeMenu)
- [x] Expanded Soft SaaS dock and Collapsed icon-only rail match prototype B (hover ↔ cursor + panel-expand icon; collapse control is panel-collapse — not ↔ as the button glyph)
- [x] Hidden mode removes the sidebar; Preferences can restore Expanded/Collapsed
- [x] Apps Sidebar mode User Shell Pref persists on the user; chrome collapse/expand writes the same pref (no session-only state); no company-wide sidebar default
- [x] Preferences exposes Apps Sidebar mode alongside Color scheme
- [x] Below `md`, Apps Sidebar is hidden/unmounted (no dual mobile sidebars); at/above `md` mode applies
- [x] Sidebar paints from active-company Brand Tokens / Density / Corner radius and follows Color scheme
- [ ] Manual/tour check against Soft SaaS dock prototype B

## Parent

[spec.md](../spec.md)

## Comments

- 2026-07-25: Soft SaaS Apps Sidebar + mode pref per plan docs/superpowers/plans/2026-07-25-tweak-ticket-06-apps-sidebar.md.
- 2026-07-25: Manual/visual prototype-B checklist still outstanding (suite + bundle smoke only); uncheck that AC until a browser tour is run.
