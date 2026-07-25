# Tweak Ticket 07 — Home Operator Console Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restyle `web.NavBar.AppsMenu` into a full-viewport Operator console Home (glass plaques, Signal live rail, JetBrains Mono tags, `>` filter, Brand bar) matching home-launcher prototype variant A, using menu-service app order only.

**Architecture:** Patch `NavBar` to register a Tweak `HomeAppsMenu` (Dropdown subclass) and inherit `web.NavBar.AppsMenu` so opening Home shows a full-viewport console — not Enterprise HomeMenu, not MuK code. Apps come from `menuService.getApps()` only. Background uses paper `--tweak-background` with optional company `tweak_home_background` under a veil. Staggered plaque motion respects `prefers-reduced-motion`. Same AppsMenu seam on mobile (`isSmall`).

**Tech Stack:** Odoo 19 Community, OWL Dropdown, `web.assets_backend`, SCSS, `TransactionCase` for asset registration + optional HOOT smoke

## Global Constraints

- Technical module name: `tweak` → `extra-addons/tweak/`
- Apps display name: **Tweak**; summary: `Community backend theme — branding, shell, and Theme Settings`
- Depends on Community `web` only; `excludes`: `web_enterprise`; no MuK packages
- Clean-room: inspired by MuK asset *seams*, never copy MuK module code
- No MuK-style `ir.attachment` + `ir.asset` SCSS replace for colors
- Product language: [CONTEXT.md](../../../CONTEXT.md); map: [2026-07-25-tweak-full-module-map-design.md](../specs/2026-07-25-tweak-full-module-map-design.md); ticket: [.scratch/odoo-backend-theme/tickets/07-home-operator-console.md](../../../.scratch/odoo-backend-theme/tickets/07-home-operator-console.md); visual lock: `.scratch/odoo-backend-theme/prototypes/home-launcher/?variant=A`
- Always pass `--addons-path=addons,extra-addons`
- Layer-3 CSS consumes live `--tweak-*` from tickets 02/03; Density / radius from company fields
- **Blocked by:** tickets 02 and 03 — assume Brand Token paint + Color scheme already land
- No `homemenu_config`, no drag-reorder, no Enterprise HomeMenu

### Prerequisite interfaces (assume present)

| Symbol | Contract |
|--------|----------|
| `--tweak-background`, `--tweak-surface`, `--tweak-foreground`, `--tweak-primary`, `--tweak-brand`, `--tweak-destructive`, `--tweak-radius`, `--tweak-font-mono` | Live aliases on `:root` |
| `res.company.tweak_home_background` | Binary; optional Home image |
| `session.user_companies.allowed_companies[id].has_tweak_home_background` | Boolean from ticket 02 (add in this plan’s `session_info` enrichment if missing) |
| `menuService.getApps()` | Installed apps in menu-service order |

---

## File structure (ticket 07)

| Path | Responsibility |
|------|----------------|
| `extra-addons/tweak/static/src/webclient/home/home_apps_menu.js` | Dropdown subclass + filter state + bg URL |
| `extra-addons/tweak/static/src/webclient/home/home_apps_menu.xml` | Operator console template |
| `extra-addons/tweak/static/src/webclient/home/navbar.js` | Patch NavBar components + setup |
| `extra-addons/tweak/static/src/webclient/home/navbar.xml` | Inherit `web.NavBar.AppsMenu` |
| `extra-addons/tweak/static/src/webclient/home/home.scss` | Prototype A styles + reduced-motion |
| `extra-addons/tweak/models/ir_http.py` | Ensure `has_tweak_home_background` on allowed companies |
| `extra-addons/tweak/tests/test_home_operator.py` | Asset / session seam tests |
| `extra-addons/tweak/__manifest__.py` | Register home assets |

---

### Task 1: session_info Home background flag + failing asset test

**Files:**
- Modify: `extra-addons/tweak/models/ir_http.py`
- Create: `extra-addons/tweak/tests/test_home_operator.py`
- Modify: `extra-addons/tweak/tests/__init__.py`
- Test: `extra-addons/tweak/tests/test_home_operator.py`

**Interfaces:**
- Consumes: `res.company.tweak_home_background` (Binary from ticket 02)
- Produces: `session_info["user_companies"]["allowed_companies"][id]["has_tweak_home_background"]: bool`

- [ ] **Step 1: Write the failing tests**

Create `extra-addons/tweak/tests/test_home_operator.py`:

```python
import base64

from odoo.tests import TransactionCase, tagged

# 1x1 PNG
_PNG = base64.b64encode(
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
    b"\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0c"
    b"IDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00"
    b"\x00IEND\xaeB`\x82"
)


@tagged("post_install", "-at_install")
class TestTweakHomeOperator(TransactionCase):
    def test_session_info_home_background_flag(self):
        company = self.env.company
        company.tweak_home_background = _PNG
        info = self.env["ir.http"].session_info()
        allowed = info["user_companies"]["allowed_companies"][company.id]
        self.assertTrue(allowed.get("has_tweak_home_background"))

    def test_home_assets_registered(self):
        for path in (
            "tweak/static/src/webclient/home/home_apps_menu.js",
            "tweak/static/src/webclient/home/navbar.js",
        ):
            assets = self.env["ir.asset"].search(
                [("path", "=", path), ("bundle", "=", "web.assets_backend")]
            )
            self.assertTrue(assets, f"Expected {path} on web.assets_backend")

    def test_no_homemenu_config_model(self):
        self.assertNotIn(
            "tweak.homemenu.config",
            self.env,
            "v1 Home order is menu-service only — no homemenu_config",
        )
```

Add import in `tests/__init__.py`:

```python
from . import test_home_operator
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakHomeOperator
```

Expected: `test_session_info_home_background_flag` may FAIL if flag missing; `test_home_assets_registered` FAIL (no assets yet).

- [ ] **Step 3: Ensure session_info flag**

In the ticket 02 `session_info` enrichment that builds each `allowed_companies` entry, add:

```python
"has_tweak_home_background": bool(comp.tweak_home_background),
```

Example shape (merge into existing loop — do not replace Brand Token hex keys):

```python
allowed_companies[comp.id].update(
    {
        "has_tweak_home_background": bool(comp.tweak_home_background),
    }
)
```

- [ ] **Step 4: Run session flag test alone (expect PASS; assets still FAIL)**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakHomeOperator.test_session_info_home_background_flag
```

Expected: PASS for flag test.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/ir_http.py \
  extra-addons/tweak/tests/test_home_operator.py \
  extra-addons/tweak/tests/__init__.py
git commit -m "$(cat <<'EOF'
feat(tweak): expose Home background flag on session_info

Let Home Operator console know when to veil company imagery.
EOF
)"
```

---

### Task 2: HomeAppsMenu OWL + NavBar inherit (full critical files)

**Files:**
- Create: `extra-addons/tweak/static/src/webclient/home/home_apps_menu.js`
- Create: `extra-addons/tweak/static/src/webclient/home/home_apps_menu.xml`
- Create: `extra-addons/tweak/static/src/webclient/home/navbar.js`
- Create: `extra-addons/tweak/static/src/webclient/home/navbar.xml`
- Create: `extra-addons/tweak/static/src/webclient/home/home.scss`
- Modify: `extra-addons/tweak/__manifest__.py`

**Interfaces:**
- Consumes: `menuService.getApps()` / `selectMenu`; `user.activeCompany`; `has_tweak_home_background`; live `--tweak-*`
- Produces: Full-viewport Operator console when AppsMenu opens (desktop + mobile AppsMenu seam); filter query state; no homemenu_config

- [ ] **Step 1: Implement HomeAppsMenu JS**

`extra-addons/tweak/static/src/webclient/home/home_apps_menu.js`:

```javascript
import { useEffect, useState } from "@odoo/owl";
import { Dropdown } from "@web/core/dropdown/dropdown";
import { useBus, useService } from "@web/core/utils/hooks";
import { user } from "@web/core/user";
import { url } from "@web/core/utils/urls";

export class HomeAppsMenu extends Dropdown {
    static template = "tweak.HomeAppsMenu";

    setup() {
        super.setup();
        this.menuService = useService("menu");
        this.state = useState({
            ...this.state,
            filter: "",
        });

        const company = user.activeCompany;
        if (company?.has_tweak_home_background) {
            this.homeBackgroundUrl = url("/web/image", {
                model: "res.company",
                field: "tweak_home_background",
                id: company.id,
            });
        } else {
            this.homeBackgroundUrl = null;
        }

        useBus(this.env.bus, "ACTION_MANAGER:UI-UPDATED", () => {
            if (this.state.isOpen) {
                this.state.close();
            }
        });

        useEffect(
            (isOpen) => {
                document.body.classList.toggle("o_tweak_home_open", Boolean(isOpen));
                return () => document.body.classList.remove("o_tweak_home_open");
            },
            () => [this.state.isOpen]
        );
    }

    get apps() {
        return this.menuService.getApps();
    }

    get filteredApps() {
        const q = (this.state.filter || "").trim().toLowerCase();
        if (!q) {
            return this.apps;
        }
        return this.apps.filter((app) => (app.name || "").toLowerCase().includes(q));
    }

    get companyName() {
        return user.activeCompany?.name || "";
    }

    onFilterInput(ev) {
        this.state.filter = ev.target.value;
    }

    onSelectApp(app) {
        this.state.close();
        return this.menuService.selectMenu(app);
    }

    plaqueDelay(index) {
        return `${Math.min(index, 12) * 30}ms`;
    }
}
```

- [ ] **Step 2: Implement HomeAppsMenu XML**

`extra-addons/tweak/static/src/webclient/home/home_apps_menu.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="tweak.HomeAppsMenu" t-inherit="web.Dropdown" t-inherit-mode="primary">
        <xpath expr="//div[hasclass('o-dropdown--menu')]" position="attributes">
            <attribute name="class" add="o_tweak_home_menu" separator=" "/>
        </xpath>
    </t>

    <t t-name="tweak.HomeAppsMenu.Content">
        <div class="o_tweak_home"
             t-att-class="{ 'o_tweak_home_has_company_bg': homeBackgroundUrl }"
             t-attf-style="{{ homeBackgroundUrl ? ('--tweak-home-company-bg: url(' + homeBackgroundUrl + ')') : '' }}">
            <header class="o_tweak_home_brandbar">
                <div class="o_tweak_home_brandbar_left">
                    <span class="o_tweak_home_brand_mark" aria-hidden="true">T</span>
                    <span class="o_tweak_home_brand_title">
                        <t t-esc="companyName"/>
                        <span class="o_tweak_home_brand_sep">/</span>
                        Home
                    </span>
                </div>
                <div class="o_tweak_home_brandbar_right">
                    <!-- Systray + user menu remain on the real NavBar behind/above;
                         Brand bar mirrors product chrome; do not re-host systray here. -->
                    <span class="o_tweak_home_brandbar_hint">Operator console</span>
                </div>
            </header>
            <div class="o_tweak_home_body">
                <div class="o_tweak_home_inner">
                    <label class="o_tweak_home_command">
                        <span class="o_tweak_home_command_prompt" aria-hidden="true">&gt;</span>
                        <input type="search"
                               class="o_tweak_home_command_input"
                               placeholder="filter installed apps"
                               t-att-value="state.filter"
                               t-on-input="onFilterInput"
                               autocomplete="off"/>
                    </label>
                    <div class="o_tweak_home_meta">
                        <span>Installed</span>
                        <span t-esc="filteredApps.length"/>
                    </div>
                    <ul class="o_tweak_home_grid" role="menu">
                        <t t-foreach="filteredApps" t-as="app" t-key="app.id">
                            <li class="o_tweak_home_grid_item o_tweak_home_rise"
                                t-attf-style="animation-delay: {{ plaqueDelay(app_index) }}">
                                <button type="button"
                                        class="o_tweak_home_tile"
                                        role="menuitem"
                                        t-att-data-menu-xmlid="app.xmlid"
                                        t-on-click="() => this.onSelectApp(app)">
                                    <span class="o_tweak_home_plaque">
                                        <img t-if="app.webIconData"
                                             class="o_tweak_home_glyph"
                                             t-att-src="app.webIconData"
                                             alt=""/>
                                        <img t-else=""
                                             class="o_tweak_home_glyph"
                                             src="/base/static/description/icon.png"
                                             alt=""/>
                                    </span>
                                    <span class="o_tweak_home_tag" t-esc="app.name"/>
                                </button>
                            </li>
                        </t>
                    </ul>
                </div>
            </div>
        </div>
    </t>
</templates>
```

Note: Odoo 19 Dropdown slot wiring varies by build. Prefer the NavBar inherit below that places Operator console content inside the AppsMenu dropdown slot using `t-call` / component slots — if `t-inherit="web.Dropdown"` primary rename is awkward on your build, keep `HomeAppsMenu` extending `Dropdown` and supply content exclusively via the NavBar XML replace in Step 3 (recommended path).

- [ ] **Step 3: Patch NavBar (recommended mounting path)**

`extra-addons/tweak/static/src/webclient/home/navbar.js`:

```javascript
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { NavBar } from "@web/webclient/navbar/navbar";
import { HomeAppsMenu } from "@tweak/webclient/home/home_apps_menu";

patch(NavBar.prototype, {
    setup() {
        super.setup();
        this.tweakHomeMenuService = useService("menu");
    },
});

patch(NavBar, {
    components: {
        ...NavBar.components,
        HomeAppsMenu,
    },
});
```

`extra-addons/tweak/static/src/webclient/home/navbar.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="tweak.NavBar.AppsMenu"
       t-inherit="web.NavBar.AppsMenu"
       t-inherit-mode="extension">
        <!-- Desktop: replace stock Dropdown with HomeAppsMenu Operator console -->
        <xpath expr="//div[hasclass('o_navbar_apps_menu')]/Dropdown" position="replace">
            <HomeAppsMenu menuClass="'o_tweak_home_dropdown'">
                <button data-hotkey="h" title="Home Menu" class="o_tweak_home_toggle">
                    <i class="oi oi-apps"/>
                </button>
                <t t-set-slot="content">
                    <div class="o_tweak_home"
                         t-att-class="{ 'o_tweak_home_has_company_bg': this.homeBackgroundUrl }"
                         t-attf-style="{{ this.homeBackgroundUrl ? ('--tweak-home-company-bg: url(' + this.homeBackgroundUrl + ')') : '' }}">
                        <header class="o_tweak_home_brandbar">
                            <div class="o_tweak_home_brandbar_left">
                                <span class="o_tweak_home_brand_mark" aria-hidden="true">T</span>
                                <span class="o_tweak_home_brand_title">Home</span>
                            </div>
                            <div class="o_tweak_home_brandbar_right">
                                <!-- Real NavBar systray/user remain reachable; Brand bar is Home chrome -->
                            </div>
                        </header>
                        <div class="o_tweak_home_body">
                            <div class="o_tweak_home_inner">
                                <label class="o_tweak_home_command">
                                    <span class="o_tweak_home_command_prompt">&gt;</span>
                                    <input type="search"
                                           class="o_tweak_home_command_input"
                                           placeholder="filter installed apps"
                                           t-att-value="state.filter"
                                           t-on-input="onFilterInput"
                                           autocomplete="off"/>
                                </label>
                                <div class="o_tweak_home_meta">
                                    <span>Installed</span>
                                    <span t-esc="filteredApps.length"/>
                                </div>
                                <ul class="o_tweak_home_grid" role="menu">
                                    <t t-foreach="filteredApps" t-as="app" t-key="app.id">
                                        <li class="o_tweak_home_grid_item o_tweak_home_rise"
                                            t-attf-style="animation-delay: {{ plaqueDelay(app_index) }}">
                                            <button type="button"
                                                    class="o_tweak_home_tile"
                                                    role="menuitem"
                                                    t-on-click="() => this.onSelectApp(app)">
                                                <span class="o_tweak_home_plaque">
                                                    <img t-if="app.webIconData"
                                                         class="o_tweak_home_glyph"
                                                         t-att-src="app.webIconData"
                                                         alt=""/>
                                                    <img t-else=""
                                                         class="o_tweak_home_glyph"
                                                         src="/base/static/description/icon.png"
                                                         alt=""/>
                                                </span>
                                                <span class="o_tweak_home_tag" t-esc="app.name"/>
                                            </button>
                                        </li>
                                    </t>
                                </ul>
                            </div>
                        </div>
                    </div>
                </t>
            </HomeAppsMenu>
        </xpath>

        <!-- Mobile: when All Apps list shows, keep Operator console feel via same classes on sidebar apps list -->
        <xpath expr="//t[@t-else='']/ul" position="attributes">
            <attribute name="class" add="o_tweak_home_mobile_apps" separator=" "/>
        </xpath>
    </t>
</templates>
```

If the desktop xpath fails on your exact `web.NavBar.AppsMenu` arch, print the compiled template once and adjust the xpath to the stock `<Dropdown>` under `.o_navbar_apps_menu` — keep the same `HomeAppsMenu` + Operator console markup.

Simplify `home_apps_menu.xml` to only register helpers if content lives in NavBar slot — keep `HomeAppsMenu` class methods (`filteredApps`, `onFilterInput`, `onSelectApp`, `plaqueDelay`, `homeBackgroundUrl`) as the sole source of behavior.

- [ ] **Step 4: Implement Home SCSS (prototype A)**

`extra-addons/tweak/static/src/webclient/home/home.scss`:

```scss
.o_tweak_home_dropdown,
.o-dropdown--menu.o_tweak_home_menu,
.o-dropdown--menu:has(.o_tweak_home) {
    position: fixed !important;
    inset: 0 !important;
    width: 100vw !important;
    height: 100vh !important;
    max-width: none !important;
    max-height: none !important;
    margin: 0 !important;
    padding: 0 !important;
    border: 0 !important;
    border-radius: 0 !important;
    overflow: hidden !important;
    z-index: 2000;
    background: transparent;
}

.o_tweak_home {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    color: var(--tweak-foreground, #1e293b);
    background: var(--tweak-background, #f8fafc);

    &.o_tweak_home_has_company_bg {
        background-image:
            linear-gradient(
                180deg,
                color-mix(in srgb, var(--tweak-background, #f8fafc) 88%, transparent),
                color-mix(in srgb, var(--tweak-background, #f8fafc) 92%, transparent)
            ),
            var(--tweak-home-company-bg);
        background-size: cover;
        background-position: center;
    }
}

.o_tweak_home_brandbar {
    height: 48px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 16px;
    background: var(--tweak-brand, var(--tweak-primary, #6366f1));
    color: #fff;
    z-index: 2;
}

.o_tweak_home_brandbar_left,
.o_tweak_home_brandbar_right {
    display: flex;
    align-items: center;
    gap: 10px;
}

.o_tweak_home_brand_mark {
    width: 22px;
    height: 22px;
    border: 1.5px solid currentColor;
    border-radius: 4px;
    display: grid;
    place-items: center;
    font-family: var(--tweak-font-mono, "JetBrains Mono", ui-monospace, monospace);
    font-size: 11px;
    font-weight: 600;
}

.o_tweak_home_brand_title {
    font-size: 13px;
    font-weight: 600;
    letter-spacing: -0.01em;
}

.o_tweak_home_brand_sep {
    opacity: 0.55;
    font-weight: 400;
    margin: 0 6px;
}

.o_tweak_home_brandbar_hint {
    font-family: var(--tweak-font-mono, "JetBrains Mono", ui-monospace, monospace);
    font-size: 11px;
    opacity: 0.85;
}

.o_tweak_home_body {
    flex: 1;
    min-height: 0;
    overflow: auto;
}

.o_tweak_home_inner {
    max-width: 920px;
    margin: 0 auto;
    padding: 40px 24px 120px;
}

.o_tweak_home_command {
    display: flex;
    align-items: center;
    gap: 12px;
    width: 100%;
    max-width: 520px;
    margin: 0 auto 36px;
    padding: 12px 14px;
    border-radius: var(--tweak-radius, 8px);
    background: var(--tweak-surface, #ffffff);
    border: 1px solid #d1d5db;
    box-shadow: 0 8px 20px rgba(30, 41, 59, 0.04);
    font-family: var(--tweak-font-mono, "JetBrains Mono", ui-monospace, monospace);
    font-size: 13px;

    &:focus-within {
        border-color: var(--tweak-primary, #6366f1);
        box-shadow: 0 0 0 3px color-mix(in srgb, var(--tweak-primary, #6366f1) 15%, transparent);
    }
}

.o_tweak_home_command_prompt {
    color: var(--tweak-primary, #6366f1);
    font-weight: 600;
    user-select: none;
}

.o_tweak_home_command_input {
    flex: 1;
    border: none;
    outline: none;
    background: transparent;
    font: inherit;
    color: var(--tweak-foreground, #1e293b);
    min-width: 0;

    &::placeholder {
        color: #6b7280;
    }
}

.o_tweak_home_meta {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 18px;
    padding: 0 4px;
    font-family: var(--tweak-font-mono, "JetBrains Mono", ui-monospace, monospace);
    font-size: 11px;
    color: #6b7280;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.o_tweak_home_grid {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    gap: 28px 12px;
    justify-items: center;
}

@media (max-width: 900px) {
    .o_tweak_home_grid {
        grid-template-columns: repeat(4, 1fr);
    }
}

@media (max-width: 560px) {
    .o_tweak_home_grid {
        grid-template-columns: repeat(3, 1fr);
    }
}

.o_tweak_home_tile {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
    padding: 0;
    border: none;
    background: none;
    color: inherit;
    font: inherit;
    cursor: pointer;
    text-align: center;

    &:focus-visible {
        outline: 2px solid var(--tweak-primary, #6366f1);
        outline-offset: 4px;
        border-radius: 6px;
    }

    &:hover .o_tweak_home_plaque {
        transform: translateY(-2px);
        box-shadow:
            0 1px 0 rgba(255, 255, 255, 0.95) inset,
            0 14px 28px color-mix(in srgb, var(--tweak-primary, #6366f1) 12%, transparent);
    }

    &:hover .o_tweak_home_plaque::before {
        opacity: 1;
    }
}

.o_tweak_home_plaque {
    position: relative;
    width: 76px;
    height: 76px;
    border-radius: var(--tweak-radius, 8px);
    background: rgba(255, 255, 255, 0.72);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(30, 41, 59, 0.08);
    box-shadow:
        0 1px 0 rgba(255, 255, 255, 0.9) inset,
        0 10px 24px rgba(30, 41, 59, 0.06);
    display: grid;
    place-items: center;
    transition: transform 0.14s ease, box-shadow 0.14s ease;

    &::before {
        content: "";
        position: absolute;
        top: 0;
        left: 10px;
        right: 10px;
        height: 2px;
        border-radius: 0 0 2px 2px;
        background: var(--tweak-primary, #6366f1);
        opacity: 0.35;
        transition: opacity 0.14s ease;
    }
}

.o_tweak_home_glyph {
    width: 36px;
    height: 36px;
    border-radius: 8px;
    object-fit: contain;
}

.o_tweak_home_tag {
    font-family: var(--tweak-font-mono, "JetBrains Mono", ui-monospace, monospace);
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.02em;
    color: var(--tweak-foreground, #1e293b);
    max-width: 96px;
    line-height: 1.25;
}

@keyframes o-tweak-home-rise {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.o_tweak_home_rise {
    animation: o-tweak-home-rise 0.38s ease both;
}

@media (prefers-reduced-motion: reduce) {
    .o_tweak_home_rise {
        animation: none !important;
    }
    .o_tweak_home_plaque,
    .o_tweak_home_plaque::before {
        transition: none !important;
    }
}

// Keep real NavBar systray visible above Home overlay when open
body.o_tweak_home_open .o_main_navbar .o_menu_systray {
    position: relative;
    z-index: 2100;
}
```

- [ ] **Step 5: Register assets**

Append to `web.assets_backend` in `__manifest__.py`:

```python
            "tweak/static/src/webclient/home/home_apps_menu.js",
            "tweak/static/src/webclient/home/home_apps_menu.xml",
            "tweak/static/src/webclient/home/navbar.js",
            "tweak/static/src/webclient/home/navbar.xml",
            "tweak/static/src/webclient/home/home.scss",
```

- [ ] **Step 6: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakHomeOperator
```

Expected: all three tests PASS.

- [ ] **Step 7: Manual / tour visual check (prototype A)**

```bash
./odoo-bin -d odoo_dev --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --http-port=8069
```

Checklist vs `prototypes/home-launcher/?variant=A`:
1. Hotkey `h` / apps button → full-viewport Operator console.
2. Glass plaques + Signal live rail + mono tags; `>` filter narrows installed apps.
3. Order matches Apps menu / `getApps()` (no drag-reorder).
4. Paper Brand Token background; with `tweak_home_background` set, veiled company image.
5. Follows Color scheme / `--tweak-*`.
6. `prefers-reduced-motion: reduce` disables plaque stagger.
7. Narrow viewport: same AppsMenu seam still opens Operator console (fewer columns OK). Systray/user remain reachable via Brand bar / navbar.

- [ ] **Step 8: Commit**

```bash
git add extra-addons/tweak/static/src/webclient/home \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_home_operator.py
git commit -m "$(cat <<'EOF'
feat(tweak): restyle Home as Operator console

Replace AppsMenu dropdown with prototype-A full-viewport launcher.
EOF
)"
```

---

### Task 3: Close ticket 07

**Files:**
- Modify: `.scratch/odoo-backend-theme/tickets/07-home-operator-console.md`

- [ ] **Step 1: Mark ticket complete**

Set `**Status:** done`, check all acceptance boxes, append:

```markdown
- 2026-07-25: Home Operator console per plan docs/superpowers/plans/2026-07-25-tweak-ticket-07-home-operator-console.md.
```

- [ ] **Step 2: Commit**

```bash
git add .scratch/odoo-backend-theme/tickets/07-home-operator-console.md
git commit -m "$(cat <<'EOF'
docs(tweak): close ticket 07 Home Operator console

Record AppsMenu Operator console delivery.
EOF
)"
```

---

## Out of scope

- Apps Sidebar (ticket 06)
- Theme Settings Preview (ticket 08)
- View polish (ticket 09)
- `homemenu_config` / drag-reorder
- Copying `reference-only/muk_web_theme` AppsMenu source

## Self-review notes

- Ticket 07 acceptance maps to Tasks 1–3.
- Menu-service-only order enforced by code + `test_no_homemenu_config_model`.
- Visual acceptance is manual/tour against prototype A; reduced-motion covered in SCSS.
- Brand bar + reachable systray called out; no Enterprise HomeMenu.
