# Tweak Ticket 06 — Soft SaaS Apps Sidebar Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship a Soft SaaS dock Apps Sidebar as a WebClient child with Expanded / Collapsed / Hidden User Shell Pref persistence (Preferences canonical + chrome writers), mobile hide below `md`, and visual lock to in-app prototype variant B.

**Architecture:** Extend `res.users` with `tweak_apps_sidebar_mode`, expose it on Preferences and `session_info`, then mount a clean-room `AppsSidebar` OWL component via WebClient patch + CSS grid layout override (MuK seam shape only — never copy MuK code). Collapse/expand chrome ORM-writes the same user field. Below `md` (`ui.isSmall`) the sidebar unmounts.

**Tech Stack:** Odoo 19 Community, OWL, `web.assets_backend`, Bootstrap SCSS breakpoints, `TransactionCase` (`post_install`)

## Global Constraints

- Technical module name: `tweak` → `extra-addons/tweak/`
- Apps display name: **Tweak**; summary: `Community backend theme — branding, shell, and Theme Settings`
- Depends on Community `web` only; `excludes`: `web_enterprise`; no MuK packages
- Clean-room: inspired by MuK asset *seams*, never copy MuK module code
- No MuK-style `ir.attachment` + `ir.asset` SCSS replace for colors
- Product language: [CONTEXT.md](../../../CONTEXT.md); map: [2026-07-25-tweak-full-module-map-design.md](../specs/2026-07-25-tweak-full-module-map-design.md); ticket: [.scratch/odoo-backend-theme/tickets/06-apps-sidebar-soft-saas.md](../../../.scratch/odoo-backend-theme/tickets/06-apps-sidebar-soft-saas.md); visual lock: `.scratch/odoo-backend-theme/prototypes/in-app-shell/?variant=B`
- Always pass `--addons-path=addons,extra-addons`
- Layer-3 CSS **consumes** live `--tweak-*` (+ Density / radius) from tickets 02/03 — never write Brand Token hex into `$o-*`
- **Blocked by:** tickets 02 (Brand Token paint) and 03 (Color scheme User Shell Pref) — treat those as already landed

### Prerequisite interfaces (assume present from tickets 02–03)

| Symbol | Location | Contract |
|--------|----------|----------|
| Live CSS vars | bootstrap `<style>` on `:root` | `--tweak-primary`, `--tweak-brand`, `--tweak-destructive`, `--tweak-background`, `--tweak-surface`, `--tweak-foreground`, `--tweak-sidebar`, `--tweak-density` (px), `--tweak-radius` (px), `--tweak-font-sans`, `--tweak-font-serif`, `--tweak-font-mono` |
| `res.users.tweak_color_scheme` | `models/res_users.py` | Selection `light`/`dark`, default `light`, in `SELF_READABLE_FIELDS` / `SELF_WRITEABLE_FIELDS`, Preferences group `other_preferences` |
| `session.tweak_color_scheme` | `ir_http.session_info` | Current user’s scheme string |
| Company logo | core `res.company.logo` | Used for sidebar lockup via `/web/image` |

---

## File structure (ticket 06)

| Path | Responsibility |
|------|----------------|
| `extra-addons/tweak/models/res_users.py` | Add `tweak_apps_sidebar_mode`; extend SELF_* fields (keep Color scheme from 03) |
| `extra-addons/tweak/models/ir_http.py` | Add `tweak_apps_sidebar_mode` to `session_info` |
| `extra-addons/tweak/views/res_users_views.xml` | Preferences field next to Color scheme |
| `extra-addons/tweak/static/src/webclient/apps_sidebar/apps_sidebar.js` | OWL Apps Sidebar + mode writers |
| `extra-addons/tweak/static/src/webclient/apps_sidebar/apps_sidebar.xml` | Soft SaaS dock markup (prototype B) |
| `extra-addons/tweak/static/src/webclient/apps_sidebar/apps_sidebar.scss` | Expanded / Collapsed / Hidden + mobile |
| `extra-addons/tweak/static/src/webclient/apps_sidebar/webclient.js` | Patch `WebClient.components` |
| `extra-addons/tweak/static/src/webclient/apps_sidebar/webclient.xml` | Insert `<AppsSidebar/>` after `NavBar` |
| `extra-addons/tweak/static/src/webclient/apps_sidebar/webclient.scss` | CSS grid layout override |
| `extra-addons/tweak/tests/test_apps_sidebar_pref.py` | Pref persistence seam |
| `extra-addons/tweak/__manifest__.py` | Register data + assets |

---

### Task 1: Apps Sidebar mode User Shell Pref (ORM + Preferences + session_info)

**Files:**
- Modify: `extra-addons/tweak/models/res_users.py`
- Modify: `extra-addons/tweak/models/ir_http.py`
- Create or modify: `extra-addons/tweak/views/res_users_views.xml`
- Modify: `extra-addons/tweak/__manifest__.py` (`data` list)
- Modify: `extra-addons/tweak/models/__init__.py` (ensure `res_users` / `ir_http` imported)
- Create: `extra-addons/tweak/tests/test_apps_sidebar_pref.py`
- Modify: `extra-addons/tweak/tests/__init__.py`
- Test: `extra-addons/tweak/tests/test_apps_sidebar_pref.py`

**Interfaces:**
- Consumes: ticket 03 `tweak_color_scheme` field + Preferences inherit seam (`base.view_users_form_simple_modif` group `other_preferences`); `ir.http.session_info`
- Produces: `res.users.tweak_apps_sidebar_mode: Selection[expanded|collapsed|hidden]` default `expanded`; readable/writable by the user on self; `session_info["tweak_apps_sidebar_mode"]`; Preferences UI label **Apps Sidebar**

- [ ] **Step 1: Write the failing test**

Create `extra-addons/tweak/tests/test_apps_sidebar_pref.py`:

```python
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestTweakAppsSidebarPref(TransactionCase):
    def test_default_apps_sidebar_mode_is_expanded(self):
        user = self.env["res.users"].create(
            {
                "name": "Sidebar Pref User",
                "login": "tweak_sidebar_pref@example.com",
                "password": "tweak_sidebar_pref",
            }
        )
        self.assertEqual(user.tweak_apps_sidebar_mode, "expanded")

    def test_user_can_persist_collapsed_and_hidden(self):
        user = self.env.user
        user.tweak_apps_sidebar_mode = "collapsed"
        self.assertEqual(user.tweak_apps_sidebar_mode, "collapsed")
        user.tweak_apps_sidebar_mode = "hidden"
        self.assertEqual(user.tweak_apps_sidebar_mode, "hidden")
        user.tweak_apps_sidebar_mode = "expanded"
        self.assertEqual(user.tweak_apps_sidebar_mode, "expanded")

    def test_session_info_exposes_apps_sidebar_mode(self):
        self.env.user.tweak_apps_sidebar_mode = "collapsed"
        info = self.env["ir.http"].session_info()
        self.assertEqual(info.get("tweak_apps_sidebar_mode"), "collapsed")

    def test_no_company_wide_sidebar_default_field(self):
        """Apps Sidebar mode is User Shell Pref only — not Company Theme."""
        Company = self.env["res.company"]
        self.assertFalse(
            hasattr(Company, "tweak_apps_sidebar_mode"),
            "Do not add company-wide Apps Sidebar mode",
        )
```

Append to `extra-addons/tweak/tests/__init__.py`:

```python
from . import test_scaffold
from . import test_apps_sidebar_pref
```

(Keep any existing imports from tickets 02–05; add `test_apps_sidebar_pref` if missing.)

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakAppsSidebarPref
```

Expected: FAIL — `tweak_apps_sidebar_mode` missing on `res.users` / `session_info`.

- [ ] **Step 3: Write minimal implementation**

Ensure `extra-addons/tweak/models/__init__.py` imports users + http:

```python
from . import res_company
from . import res_users
from . import res_config_settings
from . import ir_http
```

In `extra-addons/tweak/models/res_users.py` (extend the ticket 03 file — keep `tweak_color_scheme`):

```python
from odoo import fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    tweak_color_scheme = fields.Selection(
        selection=[
            ("light", "Light"),
            ("dark", "Dark"),
        ],
        string="Color Scheme",
        default="light",
        required=True,
    )

    tweak_apps_sidebar_mode = fields.Selection(
        selection=[
            ("expanded", "Expanded"),
            ("collapsed", "Collapsed"),
            ("hidden", "Hidden"),
        ],
        string="Apps Sidebar",
        default="expanded",
        required=True,
    )

    @property
    def SELF_READABLE_FIELDS(self):
        return super().SELF_READABLE_FIELDS + [
            "tweak_color_scheme",
            "tweak_apps_sidebar_mode",
        ]

    @property
    def SELF_WRITEABLE_FIELDS(self):
        return super().SELF_WRITEABLE_FIELDS + [
            "tweak_color_scheme",
            "tweak_apps_sidebar_mode",
        ]
```

In `extra-addons/tweak/models/ir_http.py`, inside the existing `session_info` override (ticket 02/03), add the mode next to Color scheme:

```python
from odoo import models
from odoo.http import request


class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    def session_info(self):
        result = super().session_info()
        if request.session.uid:
            user = request.env.user
            result["tweak_color_scheme"] = user.tweak_color_scheme
            result["tweak_apps_sidebar_mode"] = user.tweak_apps_sidebar_mode
        return result
```

(Preserve any Brand Token / `allowed_companies` enrichment already present from ticket 02 — only add the sidebar key.)

Create / update `extra-addons/tweak/views/res_users_views.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_users_form_simple_modif_tweak_shell" model="ir.ui.view">
        <field name="name">res.users.preferences.form.tweak.shell</field>
        <field name="model">res.users</field>
        <field name="inherit_id" ref="base.view_users_form_simple_modif"/>
        <field name="arch" type="xml">
            <group name="other_preferences" position="inside">
                <field name="tweak_color_scheme"/>
                <field name="tweak_apps_sidebar_mode"/>
            </group>
        </field>
    </record>
</odoo>
```

If ticket 03 already added `tweak_color_scheme` in this view, add only `tweak_apps_sidebar_mode` beside it — do not duplicate the Color scheme field.

In `__manifest__.py`, ensure:

```python
    "data": [
        # … existing ticket 02–05 XML …
        "views/res_users_views.xml",
    ],
```

- [ ] **Step 4: Run test to verify it passes**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakAppsSidebarPref
```

Expected: all four tests PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/res_users.py \
  extra-addons/tweak/models/ir_http.py \
  extra-addons/tweak/views/res_users_views.xml \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_apps_sidebar_pref.py \
  extra-addons/tweak/tests/__init__.py
git commit -m "$(cat <<'EOF'
feat(tweak): add Apps Sidebar mode User Shell Pref

Persist Expanded/Collapsed/Hidden on res.users, expose it in Preferences and session_info.
EOF
)"
```

---

### Task 2: AppsSidebar OWL + WebClient child + Soft SaaS SCSS (prototype B)

**Files:**
- Create: `extra-addons/tweak/static/src/webclient/apps_sidebar/apps_sidebar.js`
- Create: `extra-addons/tweak/static/src/webclient/apps_sidebar/apps_sidebar.xml`
- Create: `extra-addons/tweak/static/src/webclient/apps_sidebar/apps_sidebar.scss`
- Create: `extra-addons/tweak/static/src/webclient/apps_sidebar/webclient.js`
- Create: `extra-addons/tweak/static/src/webclient/apps_sidebar/webclient.xml`
- Create: `extra-addons/tweak/static/src/webclient/apps_sidebar/webclient.scss`
- Modify: `extra-addons/tweak/__manifest__.py` (`web.assets_backend`)

**Interfaces:**
- Consumes: `session.tweak_apps_sidebar_mode`; `menu` service `getApps()` / `selectMenu()` / `getCurrentApp()`; `ui.isSmall` (≤ SM = below `md`); `orm.write` on `res.users`; live `--tweak-*` vars; company logo via `user.activeCompany.id`
- Produces: WebClient child `AppsSidebar`; CSS classes `o_tweak_apps_sidebar_expanded|collapsed|hidden` on `.o_web_client`; chrome writers that persist the same pref (no session-only mode)

Visual rules (prototype B):
- Expanded: labeled Soft SaaS dock (~220px), company lockup, collapse control = **panel-collapse** icon
- Collapsed: icon-only rail (~64px); hover cursor `ew-resize` (↔); brand toggle shows **panel-expand** icon (not ↔ glyph as the button)
- Hidden: sidebar not in layout; Preferences restores Expanded/Collapsed

- [ ] **Step 1: Write the failing asset-registration test**

Append to `TestTweakAppsSidebarPref` in `extra-addons/tweak/tests/test_apps_sidebar_pref.py`:

```python
    def test_apps_sidebar_assets_registered(self):
        paths = [
            "tweak/static/src/webclient/apps_sidebar/apps_sidebar.js",
            "tweak/static/src/webclient/apps_sidebar/webclient.js",
        ]
        for path in paths:
            assets = self.env["ir.asset"].search(
                [
                    ("path", "=", path),
                    ("bundle", "=", "web.assets_backend"),
                ]
            )
            self.assertTrue(assets, f"Expected {path} on web.assets_backend")
```

- [ ] **Step 2: Run test to verify new one fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakAppsSidebarPref.test_apps_sidebar_assets_registered
```

Expected: FAIL — assets not registered yet.

- [ ] **Step 3: Implement Apps Sidebar + WebClient seam (full critical files)**

`extra-addons/tweak/static/src/webclient/apps_sidebar/apps_sidebar.js`:

```javascript
import { Component, useState, onWillUnmount } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { session } from "@web/session";
import { user } from "@web/core/user";
import { url } from "@web/core/utils/urls";
import { rpc } from "@web/core/network/rpc";

const MODES = Object.freeze({
    EXPANDED: "expanded",
    COLLAPSED: "collapsed",
    HIDDEN: "hidden",
});

export class AppsSidebar extends Component {
    static template = "tweak.AppsSidebar";
    static props = {};

    setup() {
        this.menuService = useService("menu");
        this.ui = useService("ui");
        this.state = useState({
            mode: session.tweak_apps_sidebar_mode || MODES.EXPANDED,
        });
        this.companyLogoUrl = url("/web/image", {
            model: "res.company",
            field: "logo",
            id: user.activeCompany.id,
        });
        const rerender = () => this.render();
        this.env.bus.addEventListener("MENUS:APP-CHANGED", rerender);
        onWillUnmount(() => {
            this.env.bus.removeEventListener("MENUS:APP-CHANGED", rerender);
            this._clearShellClasses();
        });
        this._applyShellClasses();
    }

    get isSmall() {
        return this.ui.isSmall;
    }

    get shouldRender() {
        return !this.isSmall && this.state.mode !== MODES.HIDDEN;
    }

    get apps() {
        return this.menuService.getApps();
    }

    get currentApp() {
        return this.menuService.getCurrentApp();
    }

    get isCollapsed() {
        return this.state.mode === MODES.COLLAPSED;
    }

    get companyName() {
        return user.activeCompany.name;
    }

    _shellClassFor(mode) {
        return `o_tweak_apps_sidebar_${mode}`;
    }

    _clearShellClasses() {
        const root = document.querySelector(".o_web_client");
        if (!root) {
            return;
        }
        root.classList.remove(
            "o_tweak_shell",
            this._shellClassFor(MODES.EXPANDED),
            this._shellClassFor(MODES.COLLAPSED),
            this._shellClassFor(MODES.HIDDEN)
        );
    }

    _applyShellClasses() {
        const root = document.querySelector(".o_web_client");
        if (!root) {
            return;
        }
        this._clearShellClasses();
        root.classList.add("o_tweak_shell");
        const effective = this.isSmall ? MODES.HIDDEN : this.state.mode;
        root.classList.add(this._shellClassFor(effective));
    }

    async _persistMode(mode) {
        this.state.mode = mode;
        session.tweak_apps_sidebar_mode = mode;
        this._applyShellClasses();
        await rpc("/web/dataset/call_kw/res.users/write", {
            model: "res.users",
            method: "write",
            args: [[user.userId], { tweak_apps_sidebar_mode: mode }],
            kwargs: {},
        });
    }

    onCollapse() {
        return this._persistMode(MODES.COLLAPSED);
    }

    onExpand() {
        return this._persistMode(MODES.EXPANDED);
    }

    onAppClick(app) {
        return this.menuService.selectMenu(app);
    }
}
```

`extra-addons/tweak/static/src/webclient/apps_sidebar/apps_sidebar.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="tweak.AppsSidebar">
        <aside t-if="shouldRender"
               class="o_tweak_apps_sidebar"
               t-att-class="{ 'o_tweak_apps_sidebar_is_collapsed': isCollapsed }"
               t-att-aria-label="'Apps Sidebar'">
            <div class="o_tweak_apps_sidebar_brand">
                <button type="button"
                        class="o_tweak_apps_sidebar_brand_toggle"
                        t-on-click="onExpand"
                        t-att-aria-label="isCollapsed ? 'Expand Apps Sidebar' : 'Company'"
                        t-att-title="isCollapsed ? 'Expand sidebar' : companyName">
                    <span class="o_tweak_logo_face">
                        <img t-att-src="companyLogoUrl" alt="" class="o_tweak_apps_sidebar_logo_img"/>
                    </span>
                    <span class="o_tweak_expand_face" aria-hidden="true">
                        <!-- panel-expand icon — never ↔ as the button glyph -->
                        <svg viewBox="0 0 16 16" width="16" height="16" focusable="false">
                            <path fill="currentColor"
                                  d="M2 2h5v1.5H3.5V13H7V14.5H2zm7 0h5v12.5H9V13h3.5V3.5H9z"/>
                        </svg>
                    </span>
                </button>
                <div class="o_tweak_apps_sidebar_brand_copy">
                    <div class="o_tweak_apps_sidebar_brand_name" t-esc="companyName"/>
                    <div class="o_tweak_apps_sidebar_brand_plan">Apps</div>
                </div>
                <button t-if="!isCollapsed"
                        type="button"
                        class="o_tweak_apps_sidebar_collapse_btn"
                        title="Collapse Apps Sidebar"
                        aria-label="Collapse Apps Sidebar"
                        t-on-click="onCollapse">
                    <!-- panel-collapse icon -->
                    <svg viewBox="0 0 16 16" width="16" height="16" focusable="false">
                        <path fill="currentColor"
                              d="M9.5 2H14v12.5H9.5V13H12.5V3.5H9.5zM2 2h5v1.5H3.5V13H7v1.5H2z"/>
                    </svg>
                </button>
            </div>
            <div class="o_tweak_apps_sidebar_section">Apps</div>
            <nav class="o_tweak_apps_sidebar_nav" role="menu">
                <t t-foreach="apps" t-as="app" t-key="app.id">
                    <button type="button"
                            class="o_tweak_apps_sidebar_app"
                            t-att-class="{ 'o_tweak_apps_sidebar_app_active': currentApp and currentApp.id === app.id }"
                            role="menuitem"
                            t-att-title="app.name"
                            t-att-data-menu-xmlid="app.xmlid"
                            t-on-click="() => this.onAppClick(app)">
                        <img t-if="app.webIconData"
                             class="o_tweak_apps_sidebar_app_icon"
                             t-att-src="app.webIconData"
                             alt=""/>
                        <img t-else=""
                             class="o_tweak_apps_sidebar_app_icon"
                             src="/base/static/description/icon.png"
                             alt=""/>
                        <span class="o_tweak_apps_sidebar_app_label" t-esc="app.name"/>
                    </button>
                </t>
            </nav>
        </aside>
    </t>
</templates>
```

`extra-addons/tweak/static/src/webclient/apps_sidebar/apps_sidebar.scss`:

```scss
.o_tweak_apps_sidebar {
    --o-tweak-side-w: 220px;
    grid-area: tweak-sidebar;
    width: var(--o-tweak-side-w);
    display: flex;
    flex-direction: column;
    gap: 4px;
    padding: 0 12px 16px;
    overflow: hidden;
    background: linear-gradient(
        180deg,
        var(--tweak-background, #f8fafc) 0%,
        var(--tweak-sidebar, #f3f4f6) 48px
    );
    border-right: 1px solid #d1d5db;
    box-shadow: inset -1px 0 0 #d1d5db;
    color: var(--tweak-foreground, #1e293b);
    border-radius: 0;
    transition: width 180ms ease, padding 180ms ease, background 180ms ease;

    &.o_tweak_apps_sidebar_is_collapsed {
        --o-tweak-side-w: 64px;
        padding: 0 8px 12px;
        background: var(--tweak-surface, #ffffff);
        box-shadow: 2px 0 12px rgba(15, 23, 42, 0.06);
        align-items: center;
        cursor: ew-resize;

        .o_tweak_apps_sidebar_brand_copy,
        .o_tweak_apps_sidebar_collapse_btn,
        .o_tweak_apps_sidebar_section,
        .o_tweak_apps_sidebar_app_label {
            display: none;
        }

        .o_tweak_apps_sidebar_brand {
            justify-content: center;
            padding: 0;
            margin-bottom: 8px;
        }

        .o_tweak_apps_sidebar_brand_toggle {
            cursor: ew-resize;
        }

        .o_tweak_apps_sidebar_app {
            width: 40px;
            height: 40px;
            padding: 0;
            justify-content: center;
            border-radius: 8px;
        }

        &:hover .o_tweak_apps_sidebar_brand_toggle {
            background: color-mix(in srgb, var(--tweak-primary, #6366f1) 12%, #fff);
            color: var(--tweak-primary, #6366f1);
            box-shadow: 0 0 0 1px var(--tweak-primary, #6366f1);

            .o_tweak_logo_face {
                opacity: 0;
                transform: scale(0.85);
            }
            .o_tweak_expand_face {
                opacity: 1;
                transform: scale(1);
            }
        }
    }
}

.o_tweak_apps_sidebar_brand {
    display: flex;
    align-items: center;
    gap: 10px;
    height: 46px;
    padding: 0 8px;
    border-bottom: 1px solid #d1d5db;
    margin: 0 0 10px;
    width: 100%;
    flex-shrink: 0;
    box-sizing: border-box;
}

.o_tweak_apps_sidebar_brand_toggle {
    appearance: none;
    border: none;
    padding: 0;
    width: 32px;
    height: 32px;
    border-radius: var(--tweak-radius, 8px);
    background: var(--tweak-primary, #6366f1);
    color: #fff;
    display: grid;
    place-items: center;
    flex-shrink: 0;
    position: relative;
    cursor: default;

    .o_tweak_logo_face,
    .o_tweak_expand_face {
        grid-area: 1 / 1;
        line-height: 1;
        transition: opacity 120ms ease, transform 120ms ease;
    }
    .o_tweak_expand_face {
        opacity: 0;
        transform: scale(0.85);
        pointer-events: none;
        display: grid;
        place-items: center;
    }
}

.o_tweak_apps_sidebar_logo_img {
    width: 20px;
    height: 20px;
    object-fit: contain;
    border-radius: 4px;
}

.o_tweak_apps_sidebar_brand_copy {
    flex: 1;
    min-width: 0;
}

.o_tweak_apps_sidebar_brand_name {
    font-size: 14px;
    font-weight: 700;
    letter-spacing: -0.02em;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.o_tweak_apps_sidebar_brand_plan {
    font-size: 11px;
    color: #6b7280;
}

.o_tweak_apps_sidebar_collapse_btn {
    appearance: none;
    border: 1px solid #d1d5db;
    background: var(--tweak-surface, #ffffff);
    color: #6b7280;
    width: 28px;
    height: 28px;
    border-radius: 6px;
    display: grid;
    place-items: center;
    flex-shrink: 0;
    cursor: pointer;

    &:hover {
        color: var(--tweak-foreground, #1e293b);
        border-color: var(--tweak-primary, #6366f1);
        background: color-mix(in srgb, var(--tweak-primary, #6366f1) 12%, #fff);
    }
}

.o_tweak_apps_sidebar_section {
    font-family: var(--tweak-font-mono, "JetBrains Mono", ui-monospace, monospace);
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #6b7280;
    padding: 8px 10px 6px;
}

.o_tweak_apps_sidebar_nav {
    display: flex;
    flex-direction: column;
    gap: 2px;
    overflow: auto;
    flex: 1;
    min-height: 0;
}

.o_tweak_apps_sidebar_app {
    appearance: none;
    background: none;
    border: none;
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    padding: calc(var(--tweak-density, 16px) * 0.5) 10px;
    border-radius: var(--tweak-radius, 8px);
    font-size: 13px;
    font-weight: 500;
    color: var(--tweak-foreground, #1e293b);
    text-align: left;
    cursor: pointer;

    &:hover {
        background: #e5e7eb;
    }

    &.o_tweak_apps_sidebar_app_active {
        background: var(--tweak-primary, #6366f1);
        color: #fff;
    }
}

.o_tweak_apps_sidebar_app_icon {
    width: 22px;
    height: 22px;
    object-fit: contain;
    border-radius: 6px;
    flex-shrink: 0;
}

.o_tweak_apps_sidebar_is_collapsed .o_tweak_apps_sidebar_app_active {
    background: color-mix(in srgb, var(--tweak-primary, #6366f1) 12%, #fff);
    color: var(--tweak-foreground, #1e293b);
    box-shadow: inset 0 0 0 1.5px var(--tweak-primary, #6366f1);
}
```

`extra-addons/tweak/static/src/webclient/apps_sidebar/webclient.js`:

```javascript
import { patch } from "@web/core/utils/patch";
import { WebClient } from "@web/webclient/webclient";
import { AppsSidebar } from "@tweak/webclient/apps_sidebar/apps_sidebar";

patch(WebClient, {
    components: {
        ...WebClient.components,
        AppsSidebar,
    },
});
```

`extra-addons/tweak/static/src/webclient/apps_sidebar/webclient.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="tweak.WebClient"
       t-inherit="web.WebClient"
       t-inherit-mode="extension">
        <xpath expr="//NavBar" position="after">
            <AppsSidebar/>
        </xpath>
    </t>
</templates>
```

`extra-addons/tweak/static/src/webclient/apps_sidebar/webclient.scss`:

```scss
.o_web_client.o_tweak_shell {
    display: grid !important;
    grid-template-areas:
        "banner banner"
        "navbar navbar"
        "tweak-sidebar content"
        "components components";
    grid-template-rows: auto auto 1fr auto;
    grid-template-columns: auto 1fr;

    > div:has(#oe_neutralize_banner) {
        grid-area: banner;
    }
    > .o_navbar {
        grid-area: navbar;
        background: var(--tweak-surface, #ffffff);
    }
    > .o_tweak_apps_sidebar {
        grid-area: tweak-sidebar;
    }
    > .o_action_manager {
        grid-area: content;
        min-width: 0;
    }
    > .o-main-components-container {
        grid-area: components;
    }
    > iframe {
        grid-column: 1 / -1;
        width: 100%;
    }
}

.o_web_client.o_tweak_apps_sidebar_hidden,
.o_web_client.o_tweak_apps_sidebar_expanded.o_tweak_shell:has(.o_tweak_apps_sidebar:not(.o_tweak_apps_sidebar_is_collapsed)) {
    // column sizing driven by sidebar width; hidden collapses sidebar track
}

.o_web_client.o_tweak_apps_sidebar_hidden {
    grid-template-columns: 1fr;
    grid-template-areas:
        "banner"
        "navbar"
        "content"
        "components";
}

// Below md: force single column (sidebar unmounted via isSmall, belt-and-suspenders)
@include media-breakpoint-down(md) {
    .o_web_client.o_tweak_shell {
        grid-template-columns: 1fr;
        grid-template-areas:
            "banner"
            "navbar"
            "content"
            "components";

        > .o_tweak_apps_sidebar {
            display: none !important;
        }
    }
}
```

Register assets in `__manifest__.py` under `web.assets_backend` (append; keep existing entries):

```python
    "assets": {
        # … existing primary_variables / dark / tokens …
        "web.assets_backend": [
            # … existing layer-2 helpers …
            "tweak/static/src/webclient/apps_sidebar/apps_sidebar.js",
            "tweak/static/src/webclient/apps_sidebar/apps_sidebar.xml",
            "tweak/static/src/webclient/apps_sidebar/apps_sidebar.scss",
            "tweak/static/src/webclient/apps_sidebar/webclient.js",
            "tweak/static/src/webclient/apps_sidebar/webclient.xml",
            "tweak/static/src/webclient/apps_sidebar/webclient.scss",
        ],
    },
```

If the project uses an explicit module alias map and `@tweak/...` fails to resolve, change the import to a relative path or the Odoo asset module path your build already uses for ticket 03 (`@tweak/webclient/...` should work once the JS file lives under `tweak/static/src/`).

- [ ] **Step 4: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakAppsSidebarPref
```

Expected: PASS (pref + asset registration).

- [ ] **Step 5: Manual / tour visual check (required for prototype B)**

```bash
./odoo-bin -d odoo_dev --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --http-port=8069
```

Checklist (compare to `prototypes/in-app-shell/?variant=B`):
1. Open any installed app at desktop width → Soft SaaS dock with company lockup.
2. Collapse → icon rail; hover shows ↔ cursor and panel-expand icon on brand toggle (not ↔ as glyph).
3. Preferences → set Hidden → sidebar gone; set Expanded → restored.
4. Resize below Bootstrap `md` → sidebar gone (no dual mobile sidebars).
5. Colors / density / radius follow active-company `--tweak-*` vars.

- [ ] **Step 6: Commit**

```bash
git add extra-addons/tweak/static/src/webclient/apps_sidebar \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_apps_sidebar_pref.py
git commit -m "$(cat <<'EOF'
feat(tweak): add Soft SaaS Apps Sidebar WebClient child

Mount prototype-B dock with Expanded/Collapsed/Hidden chrome writers and md hide.
EOF
)"
```

---

### Task 3: Close ticket 06

**Files:**
- Modify: `.scratch/odoo-backend-theme/tickets/06-apps-sidebar-soft-saas.md`

**Interfaces:**
- Consumes: completed Tasks 1–2
- Produces: ticket marked done

- [ ] **Step 1: Mark ticket complete**

Set `**Status:** done`, check all acceptance boxes, append under `## Comments`:

```markdown
- 2026-07-25: Soft SaaS Apps Sidebar + mode pref per plan docs/superpowers/plans/2026-07-25-tweak-ticket-06-apps-sidebar.md.
```

- [ ] **Step 2: Commit**

```bash
git add .scratch/odoo-backend-theme/tickets/06-apps-sidebar-soft-saas.md
git commit -m "$(cat <<'EOF'
docs(tweak): close ticket 06 Apps Sidebar

Record Soft SaaS dock + User Shell Pref delivery.
EOF
)"
```

---

## Out of scope (do not do in this plan)

- Home Operator console / AppsMenu restyle (ticket 07)
- Theme Settings Preview (ticket 08)
- Curated view polish (ticket 09)
- Company-wide Apps Sidebar default
- Copying files from `reference-only/muk_web_appsbar`

## Self-review notes

- Ticket 06 acceptance maps to Tasks 1–3 (pref, WebClient child, visual/mobile, chrome sync).
- Pref persistence covered by `TransactionCase`; visuals explicitly manual/tour against prototype B.
- No TBD / “similar to”; expand affordance uses panel-expand SVG, not ↔ glyph.
- Field / session key names match Interfaces for tickets 07–09 consumers.
