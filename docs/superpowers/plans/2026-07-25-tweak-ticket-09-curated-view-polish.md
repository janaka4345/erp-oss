# Tweak Ticket 09 — Curated View Soft SaaS Continuity Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make list, form, kanban, and search feel continuous with the Soft SaaS shell via Brand Tokens + Density + Corner radius, with light chatter/dialog material depth only — no per-widget redesign and no deep calendar/graph/pivot/gantt work.

**Architecture:** Add layer-3 SCSS under `static/src/views/` that reads live `--tweak-*` / `--tweak-density` / `--tweak-radius` already painted by tickets 02/03. Target shared chrome hooks (control panel, sheet, list rows, kanban cards, search bar, chatter shell, modal dialog). Keep stock Odoo structure; do not rewrite widgets or chart renderers.

**Tech Stack:** Odoo 19 Community, libsass / Bootstrap mixins in `web.assets_backend`, `TransactionCase` for asset registration

## Global Constraints

- Technical module name: `tweak` → `extra-addons/tweak/`
- Apps display name: **Tweak**; summary: `Community backend theme — branding, shell, and Theme Settings`
- Depends on Community `web` only; `excludes`: `web_enterprise`; no MuK packages
- Clean-room: inspired by MuK asset *seams*, never copy MuK module code
- No MuK-style `ir.attachment` + `ir.asset` SCSS replace for colors
- Product language: [CONTEXT.md](../../../CONTEXT.md); map: [2026-07-25-tweak-full-module-map-design.md](../specs/2026-07-25-tweak-full-module-map-design.md); ticket: [.scratch/odoo-backend-theme/tickets/09-curated-view-soft-saas-continuity.md](../../../.scratch/odoo-backend-theme/tickets/09-curated-view-soft-saas-continuity.md)
- Always pass `--addons-path=addons,extra-addons`
- Feature SCSS **consumes** `--tweak-*` only — never writes Brand Token hex into `$o-*`
- **Blocked by:** tickets 02 (Brand Token paint + Density/radius vars) and 06 (Soft SaaS Apps Sidebar shell continuity)
- Out of scope: per-widget redesign; MuK-parity chatter/dialog; deep calendar/graph/pivot/gantt beyond shared tokens already on `:root`

### Prerequisite interfaces (assume present)

| Symbol | Contract |
|--------|----------|
| `--tweak-primary`, `--tweak-brand`, `--tweak-destructive`, `--tweak-background`, `--tweak-surface`, `--tweak-foreground`, `--tweak-sidebar` | Live aliases |
| `--tweak-density` | `12px` / `16px` / `20px` from company Density |
| `--tweak-radius` | `0–24px` from company Corner radius |
| Soft SaaS shell | Ticket 06 dock already using the same tokens |

---

## File structure (ticket 09)

| Path | Responsibility |
|------|----------------|
| `extra-addons/tweak/static/src/views/tweak_views.scss` | Shared Soft SaaS continuity for list/form/kanban/search + light chatter/dialog |
| `extra-addons/tweak/tests/test_view_polish.py` | Asset registration + “no deep chart restyle files” guard |
| `extra-addons/tweak/__manifest__.py` | Register SCSS on `web.assets_backend` |

---

### Task 1: Failing asset / scope tests

**Files:**
- Create: `extra-addons/tweak/tests/test_view_polish.py`
- Modify: `extra-addons/tweak/tests/__init__.py`
- Test: `extra-addons/tweak/tests/test_view_polish.py`

**Interfaces:**
- Consumes: `ir.asset` bundle registrations
- Produces: proof that curated-view SCSS is on `web.assets_backend` and that no deep graph/pivot/gantt/calendar SCSS leaves exist under `tweak/static/src/views/`

- [ ] **Step 1: Write the failing tests**

Create `extra-addons/tweak/tests/test_view_polish.py`:

```python
import os

from odoo.modules.module import get_module_path
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestTweakViewPolish(TransactionCase):
    def test_curated_view_scss_registered(self):
        assets = self.env["ir.asset"].search(
            [
                ("path", "=", "tweak/static/src/views/tweak_views.scss"),
                ("bundle", "=", "web.assets_backend"),
            ]
        )
        self.assertTrue(
            assets,
            "Expected tweak_views.scss on web.assets_backend",
        )

    def test_no_deep_chart_view_scss_leaves(self):
        """Ticket 09 must not add deep calendar/graph/pivot/gantt restyles."""
        module_path = get_module_path("tweak")
        views_dir = os.path.join(module_path, "static", "src", "views")
        forbidden_substrings = ("calendar", "graph", "pivot", "gantt")
        if not os.path.isdir(views_dir):
            self.fail("static/src/views must exist for curated Soft SaaS continuity")
        offenders = []
        for root, _dirs, files in os.walk(views_dir):
            for name in files:
                lower = name.lower()
                if any(s in lower for s in forbidden_substrings):
                    offenders.append(os.path.join(root, name))
        self.assertFalse(
            offenders,
            f"Do not add deep chart view SCSS leaves in v1: {offenders}",
        )
```

Append to `tests/__init__.py`:

```python
from . import test_view_polish
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakViewPolish
```

Expected: `test_curated_view_scss_registered` FAIL (file/asset missing). `test_no_deep_chart_view_scss_leaves` may FAIL until the views directory exists, or PASS once the directory exists empty of forbidden names.

- [ ] **Step 3: Commit failing tests**

```bash
git add extra-addons/tweak/tests/test_view_polish.py \
  extra-addons/tweak/tests/__init__.py
git commit -m "$(cat <<'EOF'
test(tweak): assert curated view Soft SaaS asset seam

Lock registration of views SCSS and ban deep chart leaves.
EOF
)"
```

---

### Task 2: Full curated Soft SaaS SCSS + manifest

**Files:**
- Create: `extra-addons/tweak/static/src/views/tweak_views.scss`
- Modify: `extra-addons/tweak/__manifest__.py`

**Interfaces:**
- Consumes: `--tweak-*`, `--tweak-density`, `--tweak-radius` on `:root`
- Produces: Soft SaaS continuity on control panel, list, form sheet, kanban, search, chatter shell, dialog — stock structure retained

- [ ] **Step 1: Implement full critical SCSS**

Create `extra-addons/tweak/static/src/views/tweak_views.scss`:

```scss
///
/// Tweak layer-3 curated view Soft SaaS continuity.
/// Consumes live --tweak-* from tickets 02/03. Do not assign Brand Token hex
/// into $o-* here. No per-widget redesign; no deep chart chrome.
///

.o_web_client {
    // Shared continuity surface for action chrome
    .o_control_panel,
    .o_cp_top,
    .o_cp_bottom {
        background: var(--tweak-surface, #ffffff);
        color: var(--tweak-foreground, #1e293b);
        border-color: #d1d5db;
    }

    .o_control_panel {
        padding-block: calc(var(--tweak-density, 16px) * 0.5);
        gap: calc(var(--tweak-density, 16px) * 0.5);
    }

    .o_control_panel .btn-primary,
    .o_control_panel .btn.btn-primary {
        background: var(--tweak-primary, #6366f1);
        border-color: var(--tweak-primary, #6366f1);
        border-radius: var(--tweak-radius, 8px);
    }

    .o_control_panel .btn-secondary,
    .o_control_panel .btn.btn-secondary {
        border-radius: var(--tweak-radius, 8px);
        color: var(--tweak-foreground, #1e293b);
        border-color: #d1d5db;
        background: var(--tweak-surface, #ffffff);
    }

    .o_searchview,
    .o_searchview .o_searchview_input_container {
        background: var(--tweak-surface, #ffffff);
        border-color: #d1d5db;
        border-radius: var(--tweak-radius, 8px);
        color: var(--tweak-foreground, #1e293b);
    }

    .o_searchview {
        padding: calc(var(--tweak-density, 16px) * 0.25)
            calc(var(--tweak-density, 16px) * 0.5);
    }

    .o_searchview_facet {
        border-radius: calc(var(--tweak-radius, 8px) * 0.75);
        background: color-mix(in srgb, var(--tweak-primary, #6366f1) 10%, #fff);
        border-color: color-mix(in srgb, var(--tweak-primary, #6366f1) 25%, #d1d5db);
    }

    // ——— List ———
    .o_list_view,
    .o_list_renderer {
        background: var(--tweak-background, #f8fafc);
        color: var(--tweak-foreground, #1e293b);
    }

    .o_list_renderer .o_list_table {
        --o-tweak-row-pad: calc(var(--tweak-density, 16px) * 0.5);

        thead th {
            background: var(--tweak-surface, #ffffff);
            color: var(--tweak-foreground, #1e293b);
            border-bottom: 1px solid #d1d5db;
            padding-top: var(--o-tweak-row-pad);
            padding-bottom: var(--o-tweak-row-pad);
        }

        tbody tr {
            background: var(--tweak-surface, #ffffff);

            td {
                border-color: #e5e7eb;
                padding-top: var(--o-tweak-row-pad);
                padding-bottom: var(--o-tweak-row-pad);
            }

            &:hover td {
                background: color-mix(in srgb, var(--tweak-sidebar, #f3f4f6) 70%, #fff);
            }

            &.o_row_selected td,
            &.table-active td {
                background: color-mix(in srgb, var(--tweak-primary, #6366f1) 10%, #fff);
            }
        }
    }

    // ——— Form ———
    .o_form_view {
        background: var(--tweak-background, #f8fafc);
        color: var(--tweak-foreground, #1e293b);

        .o_form_sheet_bg {
            background: var(--tweak-background, #f8fafc);
        }

        .o_form_sheet {
            background: var(--tweak-surface, #ffffff);
            border: 1px solid #d1d5db;
            border-radius: var(--tweak-radius, 8px);
            padding: var(--tweak-density, 16px);
            box-shadow: 0 8px 20px rgba(30, 41, 59, 0.04);
        }

        .o_notebook {
            .nav-tabs {
                border-bottom-color: #d1d5db;

                .nav-link {
                    color: #6b7280;
                    border-radius: var(--tweak-radius, 8px) var(--tweak-radius, 8px) 0 0;

                    &.active {
                        color: var(--tweak-foreground, #1e293b);
                        border-color: #d1d5db #d1d5db var(--tweak-surface, #fff);
                        background: var(--tweak-surface, #ffffff);
                    }
                }
            }
        }

        .o_field_widget input,
        .o_field_widget textarea,
        .o_field_widget .o_input,
        .o_field_widget .o-autocomplete--input {
            border-radius: calc(var(--tweak-radius, 8px) * 0.75);
            border-color: #d1d5db;
            background: var(--tweak-surface, #ffffff);
            color: var(--tweak-foreground, #1e293b);
        }

        .o_inner_group {
            row-gap: calc(var(--tweak-density, 16px) * 0.5);
        }
    }

    // ——— Kanban ———
    .o_kanban_view,
    .o_kanban_renderer {
        background: var(--tweak-background, #f8fafc);
        color: var(--tweak-foreground, #1e293b);
    }

    .o_kanban_record {
        background: var(--tweak-surface, #ffffff);
        border: 1px solid #d1d5db;
        border-radius: var(--tweak-radius, 8px);
        box-shadow: 0 4px 12px rgba(30, 41, 59, 0.04);
        padding: calc(var(--tweak-density, 16px) * 0.75);
        margin-bottom: calc(var(--tweak-density, 16px) * 0.5);

        &:hover {
            border-color: color-mix(in srgb, var(--tweak-primary, #6366f1) 35%, #d1d5db);
        }
    }

    .o_kanban_group {
        .o_kanban_header {
            color: var(--tweak-foreground, #1e293b);
            padding-block: calc(var(--tweak-density, 16px) * 0.5);
        }
    }

    // ——— Search panel (where present) ———
    .o_search_panel {
        background: var(--tweak-sidebar, #f3f4f6);
        border-right: 1px solid #d1d5db;
        color: var(--tweak-foreground, #1e293b);

        .o_search_panel_section_header {
            font-family: var(--tweak-font-mono, "JetBrains Mono", ui-monospace, monospace);
            font-size: 11px;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: #6b7280;
        }

        .o_search_panel_category_value,
        .o_search_panel_filter_value {
            border-radius: calc(var(--tweak-radius, 8px) * 0.75);
            padding: calc(var(--tweak-density, 16px) * 0.35)
                calc(var(--tweak-density, 16px) * 0.5);

            &.active,
            &:hover {
                background: color-mix(in srgb, var(--tweak-primary, #6366f1) 12%, #fff);
            }
        }
    }

    // ——— Chatter (tokens + density/radius only — no MuK-depth redesign) ———
    .o-mail-Chatter,
    .o-mail-Form-chatter {
        background: var(--tweak-background, #f8fafc);
        color: var(--tweak-foreground, #1e293b);
        border-color: #d1d5db;
    }

    .o-mail-Chatter-top,
    .o-mail-Chatter-fixedPanel {
        background: var(--tweak-surface, #ffffff);
        border-color: #d1d5db;
    }

    .o-mail-Message,
    .o-mail-Composer {
        border-radius: var(--tweak-radius, 8px);
    }

    .o-mail-Composer {
        background: var(--tweak-surface, #ffffff);
        border: 1px solid #d1d5db;
        padding: calc(var(--tweak-density, 16px) * 0.5);
    }

    // ——— Dialogs (material depth only) ———
    .modal-content,
    .o_dialog .modal-content {
        background: var(--tweak-surface, #ffffff);
        color: var(--tweak-foreground, #1e293b);
        border: 1px solid #d1d5db;
        border-radius: var(--tweak-radius, 8px);
        box-shadow: 0 16px 40px rgba(15, 23, 42, 0.12);
    }

    .modal-header,
    .modal-footer {
        border-color: #d1d5db;
        padding: calc(var(--tweak-density, 16px) * 0.75)
            var(--tweak-density, 16px);
    }

    .modal-body {
        padding: var(--tweak-density, 16px);
    }

    .modal-footer .btn-primary {
        background: var(--tweak-primary, #6366f1);
        border-color: var(--tweak-primary, #6366f1);
        border-radius: var(--tweak-radius, 8px);
    }

    .modal-footer .btn-secondary {
        border-radius: var(--tweak-radius, 8px);
    }
}

// Calendar / graph / pivot / gantt: intentionally no dedicated rules —
// they inherit only what shared :root --tweak-* already reaches.
```

- [ ] **Step 2: Register asset**

Append to `web.assets_backend` in `extra-addons/tweak/__manifest__.py`:

```python
            "tweak/static/src/views/tweak_views.scss",
```

- [ ] **Step 3: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakViewPolish
```

Expected: both tests PASS.

- [ ] **Step 4: Manual continuity check**

```bash
./odoo-bin -d odoo_dev --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --http-port=8069
```

Checklist:
1. Open a list view → sheet/rows pick Soft SaaS surface + density padding + radius on buttons/search.
2. Open a form → sheet card uses `--tweak-surface` / `--tweak-radius` / `--tweak-density`.
3. Open kanban → cards match shell radius/tokens.
4. Open search facets / search panel → continuity without new widget chrome.
5. Open chatter + a dialog → tokens/density/radius only; no MuK-style chatter rewrite.
6. Change company Density / Corner radius / Brand Tokens (active company) → after paint/reload, curated views update.
7. Open graph/pivot/calendar → no dedicated Tweak chart SCSS; only global token bleed-through.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/static/src/views/tweak_views.scss \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_view_polish.py
git commit -m "$(cat <<'EOF'
feat(tweak): Soft SaaS continuity for curated views

Apply Brand Tokens, density, and radius to list/form/kanban/search plus light chatter/dialog polish.
EOF
)"
```

---

### Task 3: Close ticket 09

**Files:**
- Modify: `.scratch/odoo-backend-theme/tickets/09-curated-view-soft-saas-continuity.md`

- [ ] **Step 1: Mark ticket complete**

Set `**Status:** done`, check all acceptance boxes, append:

```markdown
- 2026-07-25: Curated view Soft SaaS continuity per plan docs/superpowers/plans/2026-07-25-tweak-ticket-09-curated-view-polish.md.
```

- [ ] **Step 2: Commit**

```bash
git add .scratch/odoo-backend-theme/tickets/09-curated-view-soft-saas-continuity.md
git commit -m "$(cat <<'EOF'
docs(tweak): close ticket 09 curated view polish

Record Soft SaaS continuity for list/form/kanban/search.
EOF
)"
```

---

## Out of scope

- Per-widget list/form/kanban/search redesign
- MuK-parity chatter/dialog system rewrite
- Dedicated calendar/graph/pivot/gantt SCSS leaves
- Apps Sidebar / Home / Preview work (06–08)
- Writing Brand Token hex into `$o-*`

## Self-review notes

- Ticket 09 acceptance maps to Tasks 1–3.
- Full critical SCSS shipped in Task 2 (not deferred).
- Scope guard test blocks deep chart leaves.
- Continuity driven only by `--tweak-*` + density/radius from tickets 02/03; shell context from 06.
