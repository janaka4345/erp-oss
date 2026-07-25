# User Shell Pref exact set

Type: grilling
Status: resolved
Blocked by:

## Question

Which User Shell Prefs exist in v1 (sidebar large/small/hidden, others?), where are they edited (user menu link vs Preferences), and what remains company-owned only?

## Answer

**v1 User Shell Prefs = two controls**

1. **Apps Sidebar mode** — **Expanded** / **Collapsed** / **Hidden**, hard product default **Expanded**.
2. **Color scheme** — **Light** / **Dark**, hard product default **Light** (no System / OS follow). Full switch UX: [Dark mode switch UX](14-dark-mode-switch-ux.md).

**Where edited**

- **Preferences** (My Preferences form) is canonical for both prefs — required so Hidden users can recover the sidebar, and so Color scheme is discoverable without hunting the menu.
- Soft SaaS chrome collapse/expand **writes the same** Apps Sidebar pref between Expanded ↔ Collapsed (no separate session-only state).
- User-menu **Color scheme toggle** writes the same Color scheme pref (then reload — see 14).
- **Not** on Theme Settings or the user-menu → Theme Settings link (those stay Company Theme / admin).

**Company-owned only (not User Shell Prefs)**

Brand Tokens, logo, favicon, Home background, fonts, Density, Corner radius. No company-wide Apps Sidebar default or company-wide Color scheme in Theme Settings — product defaults hold until the user overrides.

## Comments

- Light/dark switching detail: [Dark mode switch UX](14-dark-mode-switch-ux.md).
- 2026-07-25: claimed; grilled — modes, set size, edit surface, no company default. Human confirmed package; resolved. Theme Settings inventory should drop “sidebar defaults” ([Curated Theme Settings field inventory](05-theme-settings-field-inventory.md)).
- 2026-07-25: amended after [Dark mode switch UX](14-dark-mode-switch-ux.md) — Color scheme added as second User Shell Pref (Preferences + user-menu toggle; user field + cookie; always reload).
