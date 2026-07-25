# Theme Settings live preview UX

Type: grilling
Status: resolved
Blocked by: 05

## Question

What is the v1 product shape of **Theme Settings Preview** — surface (embedded mock vs live session paint), which Company Theme fields drive it, Light|Dark and Home|In-app controls, layout placement, draft-update timing, and In-app sidebar treatment — so Theme Settings can ship live feedback without re-deciding UX?

## Answer

**Theme Settings Preview** (v1):

1. **Surface:** embedded mock inside Theme Settings — drafts never repaint the real session shell (edit company ≠ active company; Settings sits in live chrome). Post-save real shell = [Theme Settings save vs soft-apply](16-theme-settings-save-apply.md).
2. **Drivers:** all Company Theme fields on Theme Settings — Brand Token Light|Dark pairs, Font allowlist (Sans/Serif/Mono), Density, Corner radius, Logo / Favicon / Home background when draft binary set. No User Shell Prefs.
3. **Light | Dark:** preview-only toggle; defaults to admin’s current Color scheme; local widget state only — does not write User Shell Prefs or reload; swaps which token pair the mock paints.
4. **Scenes:** one preview, **Home | In-app** switch; default **In-app**. Home = Operator console miniature. In-app = Soft SaaS dock + thin content stub in `theme-guide/screen.png` vernacular (metric strip / list rows / primary control — not the full dashboard collage). Login is not a scene.
5. **Placement:** sticky right-hand rail on wide screens; collapsible panel above Save on narrow. Mount path: [Theme Settings preview embed seam](18-theme-settings-preview-embed-seam.md).
6. **Timing:** bind unsaved form values; update on every picker/slider/file change; short debounce for hex typing; Resets re-drive preview; Save does not gate preview.
7. **In-app sidebar:** always **Expanded Soft SaaS dock** — no Collapsed/Hidden toggle in preview chrome.

Glossary: **Theme Settings Preview** in [CONTEXT.md](../../../CONTEXT.md). Pixel fidelity → [Theme Settings preview visual acceptance](19-theme-settings-preview-visual-acceptance.md).

## Comments

- Graduated from charting session (live style preview while adjusting Theme Settings).
- Neighbor: [Theme Settings save vs soft-apply](16-theme-settings-save-apply.md) owns post-save real-shell paint; this ticket owns draft-time preview only.
- **Provisional package from charting grill (confirm on resolve):**
  1. **Embedded mock** inside Theme Settings — do **not** repaint the real session shell from drafts (edit company ≠ active company; Settings sits in live chrome).
  2. **Drivers:** all Company Theme fields on Theme Settings — Brand Token Light|Dark pairs, Font allowlist (Sans/Serif/Mono), Density, Corner radius, Logo / Favicon / Home background when draft binary set. No User Shell Prefs.
  3. **Preview-only Light | Dark toggle** — defaults to admin’s current Color scheme; does **not** write User Shell Prefs; swaps which token pair the mock paints.
  4. **Scenes:** one preview, **Home | In-app** switch; Home = Operator console miniature; In-app = Soft SaaS dock + stub list/CP; default **In-app**.
  5. **Placement:** sticky right-hand rail on wide screens; collapsible panel above Save on narrow.
  6. **Timing:** bind **unsaved form values**; update on every picker/slider/file change (short debounce for hex typing); Resets re-drive preview; Save does not gate preview.
  7. **In-app scene:** always **Expanded Soft SaaS dock** — no Collapsed/Hidden toggle in preview chrome.
- On resolve: add glossary term **Theme Settings Preview** to [CONTEXT.md](../../../CONTEXT.md); link prototype acceptance from [Theme Settings preview visual acceptance](19-theme-settings-preview-visual-acceptance.md) when that closes.
- Embed seam locked by research: [Theme Settings preview embed seam](18-theme-settings-preview-embed-seam.md) — `view_widgets` OWL widget + sticky CSS rail; drafts via `props.record.data`; no client action / bootstrap drafts.
- 2026-07-25: claimed; grilled package (surface → drivers → Light|Dark → scenes/`screen.png` stub fidelity → placement → timing → Expanded-only dock). Human confirmed; resolved. In-app scene sharpened vs charting: Soft SaaS + thin `screen.png` vernacular stub, not full collage.
