# In-app shell visual acceptance

Type: prototype
Status: resolved
Blocked by: 02

## Question

What does “done” look like for the in-app shell (Apps Sidebar + top navbar + control panel) against `theme-guide/screen.png` / Corporate Modern — active states, density, logo placement — enough to judge product feel before full view polish?

## Answer

**Done = variant B — Soft SaaS dock**, with a **collapsible Apps Sidebar**.

Acceptance locked:

- **Shell chrome:** Surface top navbar (app name in Signal + underlined menu tabs + search pill + systray); classic control panel (breadcrumb + Filters / Group By / New). Soft radius / Comfortable density defaults.
- **Logo seat:** Company lockup at the top of the Apps Sidebar (not Brand-colored navbar like Home).
- **Active app (expanded):** Filled Signal pill + white label.
- **Active app (collapsed):** Icon-only with inset Signal ring on Surface rail (not a full-width pill).
- **Apps Sidebar — expanded:** Soft labeled dock (~220px): company lockup, “Installed” section, icon+name rows, footer links (Home / Theme Settings). Explicit **collapse** control in the brand row.
- **Apps Sidebar — collapsed:** Icon-only rail (~64px): no labels/section text; distinct Surface strip style (shadowed rail vs soft gradient dock when open).
- **Expand affordance:** While collapsed, hovering the sidebar uses the **↔ cursor** (`ew-resize`); the company logo swaps to a **panel-expand icon** (click expands). Collapse uses a **panel-collapse icon** in the brand row when expanded.
- **Tokens:** Corporate Modern Brand Tokens (paper / Surface / Sidebar / Signal). Stub list only — view polish out of scope.

Asset: [prototypes/in-app-shell/index.html](../prototypes/in-app-shell/index.html) (`?variant=B`). Collapse via brand-row control; expand via hover↔ on collapsed logo.

## Comments

- Seams: new WebClient child + CSS grid layout override for Apps Sidebar ([Home and shell extension seams](02-home-shell-extension-seams.md)). Flex→grid and dual mobile sidebars are the main risk notes in research §6.
- 2026-07-25: claimed; prototype under `/frontend-design` — [prototypes/in-app-shell/index.html](../prototypes/in-app-shell/index.html) (`?variant=A|B|C`). Waiting on human pick before resolve.
- 2026-07-25: human picked **B Soft SaaS dock**; required collapsible icon-only rail + hover ↔ (logo → expand) for both collapsed/expanded sidebar styles. Resolved.
