# 07 — Home Operator console

**What to build:** Opening Home shows a full-viewport Operator console of installed apps (glass plaques, Signal live rail, JetBrains Mono tags, `>` command filter, Brand top bar, paper Brand Token background with optional company image). App order is menu-service only. Visual acceptance matches home-launcher prototype variant A. On mobile, the same AppsMenu seam still opens Operator console (fewer columns OK).

**Blocked by:** 02 — Company Theme fields + Brand Token paint contract; 03 — Color scheme User Shell Pref + Community dark enablement

**Status:** ready-for-agent

- [ ] Home restyles `web.NavBar.AppsMenu` into a full-viewport Operator console (no Enterprise HomeMenu)
- [ ] Installed apps only; order from menu service / `getApps()` — no homemenu_config or drag-reorder
- [ ] Plaques, Signal live rail, mono tags, `>` filter, Brand bar + systray/user match prototype A
- [ ] Background is paper Brand Token by default; optional company Home background under a light veil
- [ ] Follows Color scheme and active-company Brand Tokens
- [ ] Short staggered plaque motion respects `prefers-reduced-motion`
- [ ] Below `md`, Home still opens as Operator console via the AppsMenu seam (no second mobile-only Home shell)
- [ ] Manual/tour check against home-launcher prototype A

## Parent

[spec.md](../spec.md)

## Comments
