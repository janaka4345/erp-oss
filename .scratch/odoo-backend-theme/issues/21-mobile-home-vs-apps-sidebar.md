# Mobile Home vs Apps Sidebar

Type: grilling
Status: resolved
Blocked by: 02, 07, 08

## Question

On small screens, core already has a mobile AppsMenu slide-out while Tweak adds a persistent Apps Sidebar — what is the v1 policy so they do not fight (hide Apps Sidebar below a breakpoint like MuK `md`, collapse to icon rail only, or another rule), and how does Operator-console Home open on mobile?

## Answer

**Hide Apps Sidebar below `md`** (MuK-aligned); do not run dual sidebars.

- **&lt; md:** Apps Sidebar not shown (width zero / unmounted from layout). App switching uses core mobile AppsMenu slide-out + systray/nav patterns. No Collapsed icon rail competing with core’s slide-out.
- **≥ md:** Soft SaaS dock as locked in [In-app shell visual acceptance](08-in-app-shell-visual-acceptance.md) (Expanded / Collapsed / Hidden per User Shell Pref).
- **Home on mobile:** Operator console remains full-viewport when the apps launcher is open (same visual language as desktop; wrapping plaques may drop column count). Opened via the same NavBar AppsMenu seam — not a second mobile-only Home shell.

## Comments

- Graduated from research risk §6 in [Home and shell extension seams](02-home-shell-extension-seams.md) (dual mobile sidebars) — was never ticketed while shell visuals locked desktop-first.
- 2026-07-25: human accepted recommendation package for gap tickets; resolved.
