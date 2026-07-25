# Theme Settings preview visual acceptance

Type: prototype
Status: resolved
Blocked by: 17, 07, 08

## Question

What does “done” look like for the Theme Settings Preview miniature (Home + In-app scenes, Light|Dark, sticky-rail chrome) against the locked Operator console / Soft SaaS dock language — enough to judge that draft Company Theme edits are readable in the mock before implementers wire the OWL embed?

## Answer

**Done = variant B — Soft dock card**, with a **50dvw** sticky preview rail.

Acceptance locked:

- **Rail chrome:** Quiet Surface card (soft elevation, “Preview” + “Draft only — session shell unchanged” hint); scene + scheme as soft segmented controls in the card; continuous with Soft SaaS / Settings — not Specimen well (A) or Draft stamp board (C).
- **Rail width:** `50dvw` on wide layouts; narrow = collapsible panel above Save (product lock from [Theme Settings live preview UX](17-theme-settings-live-preview-ux.md)).
- **Miniatures (unchanged product lock):** Home = Operator console (Brand top bar, `>` command strip, glass plaques + Signal live rail + mono tags). In-app = Soft SaaS dock always Expanded + thin `screen.png` vernacular stub (metric strip / list rows / primary) — not full collage. Preview-only Light|Dark paints draft Brand Token pairs, Density, Corner radius, fonts.
- **Draft readability:** Color / density / radius / font edits update the mock immediately (hex debounce); session Settings chrome stays fixed.

Asset: [prototypes/theme-settings-preview/index.html](../prototypes/theme-settings-preview/index.html) (`?variant=B`).

## Comments

- Depends on product lock in [Theme Settings live preview UX](17-theme-settings-live-preview-ux.md) — **resolved**: embedded mock; Home|In-app (default In-app); In-app = Soft SaaS + thin `screen.png` vernacular stub (not full collage); always Expanded; preview-only Light|Dark; sticky rail / narrow collapse.
- Visual language: [Home launcher visual acceptance](07-home-launcher-visual-acceptance.md), [In-app shell visual acceptance](08-in-app-shell-visual-acceptance.md); may reuse / slim [prototypes/home-launcher](../prototypes/home-launcher/index.html) and [prototypes/in-app-shell](../prototypes/in-app-shell/index.html).
- Embed mechanics locked: [Theme Settings preview embed seam](18-theme-settings-preview-embed-seam.md) — prototype the miniature chrome only; mount path is `view_widgets` + sticky CSS (not a client-action shell).
- 2026-07-25: claimed; prototype under `/frontend-design` — [prototypes/theme-settings-preview](../prototypes/theme-settings-preview/index.html) (`?variant=A|B|C`). Miniatures lock Operator console + Soft SaaS Expanded + thin stub; variants disagree on **rail chrome framing**. Waiting on human pick before resolve.
- 2026-07-25: human picked **B Soft dock card**; required preview rail width **50dvw**. Resolved.
