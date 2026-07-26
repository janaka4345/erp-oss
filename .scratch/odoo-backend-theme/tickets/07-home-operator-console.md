# 07 — Home Operator console

**What to build:** Opening Home shows a full-viewport Operator console of installed apps (glass plaques, Signal live rail, JetBrains Mono tags, `>` command filter, Brand top bar, paper Brand Token background with optional company image). App order is menu-service only. Visual acceptance matches home-launcher prototype variant A. On mobile, the same AppsMenu seam still opens Operator console (fewer columns OK).

**Blocked by:** 02 — Company Theme fields + Brand Token paint contract; 03 — Color scheme User Shell Pref + Community dark enablement

**Status:** done

- [x] Home restyles `web.NavBar.AppsMenu` into a full-viewport Operator console (no Enterprise HomeMenu)
- [x] Installed apps only; order from menu service / `getApps()` — no homemenu_config or drag-reorder
- [x] Plaques, Signal live rail, mono tags, `>` filter, Brand bar + systray/user match prototype A
- [x] Background is paper Brand Token by default; optional company Home background under a light veil
- [x] Follows Color scheme and active-company Brand Tokens
- [x] Short staggered plaque motion respects `prefers-reduced-motion`
- [x] Below `md`, Home still opens as Operator console via the AppsMenu seam (no second mobile-only Home shell)
- [x] Manual/visual check against home-launcher prototype A

## Parent

[spec.md](../spec.md)

## Comments

- 2026-07-25: Home Operator console per plan docs/superpowers/plans/2026-07-25-tweak-ticket-07-home-operator-console.md.
- 2026-07-26: Manual/visual prototype-A checklist still outstanding (suite + code/asset smoke only); uncheck that AC until a browser tour is run.
- 2026-07-26: Prototype-A checklist verified on Windows Chrome CDP (`:9222`) against `tweak_test` @8072 — desktop Operator console (plaques/tags/`>` filter/`--tweak-primary`), Escape dismiss; isSmall Sidebar mount with Brand-bar × not covered (`elementFromPoint` hit close; systray `z-index: auto` below md). Also added automated tours + mobile systray stacking fix.
