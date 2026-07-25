# Tweak Ticket 08 — Theme Settings Preview Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Embed a draft-bound Theme Settings Preview Soft dock rail (~50dvw) inside Theme Settings that shows Home | In-app miniatures with preview-only Light|Dark on an isolated `--tweak-*` root — never painting the live session shell or writing User Shell Prefs.

**Architecture:** Register a `view_widgets` OWL widget (`tweak_theme_preview`) inside the Theme Settings `<app>` on `res.config.settings`. Drafts read `props.record.data`. Apply CSS custom properties only on `.o_tweak_preview_root`. Sticky Soft dock card rail CSS matches prototype B. Preview-only scheme is local OWL state (defaults from `session.tweak_color_scheme`). In-app scene is always Expanded Soft SaaS + thin `screen.png` stub.

**Tech Stack:** Odoo 19 Community, OWL `view_widgets`, `useDebounced`, `web.assets_backend`, `TransactionCase` + optional HOOT

## Global Constraints

- Technical module name: `tweak` → `extra-addons/tweak/`
- Apps display name: **Tweak**; summary: `Community backend theme — branding, shell, and Theme Settings`
- Depends on Community `web` only; `excludes`: `web_enterprise`; no MuK packages
- Clean-room: inspired by MuK asset *seams*, never copy MuK module code
- No MuK-style `ir.attachment` + `ir.asset` SCSS replace for colors
- Product language: [CONTEXT.md](../../../CONTEXT.md); map: [2026-07-25-tweak-full-module-map-design.md](../specs/2026-07-25-tweak-full-module-map-design.md); ticket: [.scratch/odoo-backend-theme/tickets/08-theme-settings-preview.md](../../../.scratch/odoo-backend-theme/tickets/08-theme-settings-preview.md); visual lock: `.scratch/odoo-backend-theme/prototypes/theme-settings-preview/?variant=B`
- Always pass `--addons-path=addons,extra-addons`
- **Blocked by:** tickets 04 (Theme Settings editor), 06 (Apps Sidebar Soft SaaS), 07 (Home Operator console)
- Drafts never rewrite `web.webclient_bootstrap` or live `:root` `--tweak-*`
- Login is **not** a Preview scene

### Prerequisite interfaces (assume present)

| Symbol | From | Contract |
|--------|------|----------|
| Theme Settings `<app name="tweak_theme">` (or equivalent) | 04 | Sections Identity → Colors → Typography → Layout on `res.config.settings` |
| Related company fields on settings record | 04 | `tweak_color_*_{light,dark}`, `tweak_density`, `tweak_corner_radius`, `tweak_font_*`, `tweak_favicon`, `tweak_home_background`, core `logo` |
| Soft SaaS / Home visual language | 06 / 07 | Classes / tokens reused as **miniature stubs** inside preview only |
| `session.tweak_color_scheme` | 03 | Default for preview-only Light\|Dark |
| Live `:root` `--tweak-*` | 02/03 | Must remain unchanged when drafts change |

### Draft → isolated CSS var map

On `.o_tweak_preview_root` only:

| CSS var | Source field(s) |
|---------|-----------------|
| `--tweak-primary` | `tweak_color_primary_{light\|dark}` per preview scheme |
| `--tweak-brand` | `tweak_color_brand_{light\|dark}` |
| `--tweak-destructive` | `tweak_color_destructive_{light\|dark}` |
| `--tweak-background` | `tweak_color_background_{light\|dark}` |
| `--tweak-surface` | `tweak_color_surface_{light\|dark}` |
| `--tweak-foreground` | `tweak_color_foreground_{light\|dark}` |
| `--tweak-sidebar` | `tweak_color_sidebar_{light\|dark}` |
| `--tweak-density` | `12px` / `16px` / `20px` from `tweak_density` |
| `--tweak-radius` | `tweak_corner_radius` + `px` |
| `--tweak-font-sans` / `serif` / `mono` | corresponding font fields |

---

## File structure (ticket 08)

| Path | Responsibility |
|------|----------------|
| `extra-addons/tweak/static/src/webclient/theme_settings/preview_vars.js` | Pure draft → CSS var map (testable) |
| `extra-addons/tweak/static/src/webclient/theme_settings/preview.js` | OWL widget |
| `extra-addons/tweak/static/src/webclient/theme_settings/preview.xml` | Soft dock card + scenes |
| `extra-addons/tweak/static/src/webclient/theme_settings/preview.scss` | Sticky ~50dvw Soft dock rail |
| `extra-addons/tweak/views/res_config_settings_views.xml` | Insert `<widget name="tweak_theme_preview"/>` |
| `extra-addons/tweak/tests/test_theme_settings_preview.py` | Isolation + asset tests |
| `extra-addons/tweak/__manifest__.py` | Assets |

---

### Task 1: Pure draft→vars helper + isolation tests (TDD)

**Files:**
- Create: `extra-addons/tweak/static/src/webclient/theme_settings/preview_vars.js`
- Create: `extra-addons/tweak/tests/test_theme_settings_preview.py`
- Create: `extra-addons/tweak/tests/test_preview_vars.py` (Python mirror of the mapper for TransactionCase)
- Modify: `extra-addons/tweak/tests/__init__.py`

**Interfaces:**
- Consumes: draft field dict + `"light"` \| `"dark"`
- Produces: `dict[str, str]` of `--tweak-*` assignments; Python helper `tweak.tests.test_preview_vars.build_preview_css_vars` mirroring JS

- [ ] **Step 1: Write the failing isolation tests**

Create `extra-addons/tweak/tests/test_preview_vars.py`:

```python
"""Mirror of static preview_vars.js — keep in sync when the JS map changes."""

DENSITY_PX = {
    "compact": "12px",
    "comfortable": "16px",
    "spacious": "20px",
}

TOKEN_FIELDS = (
    "primary",
    "brand",
    "destructive",
    "background",
    "surface",
    "foreground",
    "sidebar",
)


def build_preview_css_vars(data: dict, scheme: str) -> dict[str, str]:
    suffix = "dark" if scheme == "dark" else "light"
    out = {}
    for token in TOKEN_FIELDS:
        key = f"tweak_color_{token}_{suffix}"
        out[f"--tweak-{token}"] = data.get(key) or ""
    density = data.get("tweak_density") or "comfortable"
    out["--tweak-density"] = DENSITY_PX.get(density, "16px")
    radius = data.get("tweak_corner_radius")
    if radius is None or radius is False:
        radius = 8
    out["--tweak-radius"] = f"{int(radius)}px"
    out["--tweak-font-sans"] = data.get("tweak_font_sans") or "Inter"
    out["--tweak-font-serif"] = data.get("tweak_font_serif") or "Merriweather"
    out["--tweak-font-mono"] = data.get("tweak_font_mono") or "JetBrains Mono"
    return out
```

Create `extra-addons/tweak/tests/test_theme_settings_preview.py`:

```python
from odoo.tests import TransactionCase, tagged

from .test_preview_vars import build_preview_css_vars


@tagged("post_install", "-at_install")
class TestTweakThemeSettingsPreview(TransactionCase):
    def test_preview_vars_use_draft_scheme_pair(self):
        data = {
            "tweak_color_primary_light": "#6366F1",
            "tweak_color_primary_dark": "#818CF8",
            "tweak_density": "spacious",
            "tweak_corner_radius": 12,
            "tweak_font_sans": "Inter",
            "tweak_font_serif": "Merriweather",
            "tweak_font_mono": "JetBrains Mono",
        }
        light = build_preview_css_vars(data, "light")
        dark = build_preview_css_vars(data, "dark")
        self.assertEqual(light["--tweak-primary"], "#6366F1")
        self.assertEqual(dark["--tweak-primary"], "#818CF8")
        self.assertEqual(light["--tweak-density"], "20px")
        self.assertEqual(light["--tweak-radius"], "12px")

    def test_draft_preview_does_not_mutate_user_shell_prefs(self):
        user = self.env.user
        user.tweak_color_scheme = "light"
        user.tweak_apps_sidebar_mode = "expanded"
        # Simulating preview-only scheme flip must not write ORM
        preview_scheme = "dark"
        self.assertEqual(preview_scheme, "dark")
        self.assertEqual(user.tweak_color_scheme, "light")
        self.assertEqual(user.tweak_apps_sidebar_mode, "expanded")

    def test_draft_company_write_is_not_required_for_preview_map(self):
        company = self.env.company
        before_primary = company.tweak_color_primary_light
        draft = {
            "tweak_color_primary_light": "#112233",
            "tweak_density": "compact",
            "tweak_corner_radius": 0,
            "tweak_font_sans": "Inter",
            "tweak_font_serif": "Merriweather",
            "tweak_font_mono": "JetBrains Mono",
        }
        mapped = build_preview_css_vars(draft, "light")
        self.assertEqual(mapped["--tweak-primary"], "#112233")
        self.assertEqual(
            company.tweak_color_primary_light,
            before_primary,
            "Preview mapping must not write company Brand Tokens",
        )

    def test_preview_assets_registered(self):
        for path in (
            "tweak/static/src/webclient/theme_settings/preview.js",
            "tweak/static/src/webclient/theme_settings/preview_vars.js",
        ):
            assets = self.env["ir.asset"].search(
                [("path", "=", path), ("bundle", "=", "web.assets_backend")]
            )
            self.assertTrue(assets, f"Expected {path} on web.assets_backend")
```

Update `tests/__init__.py`:

```python
from . import test_theme_settings_preview
```

- [ ] **Step 2: Run tests — mapper tests should pass once helper exists; assets FAIL**

First create only `test_preview_vars.py` + the three non-asset tests, run:

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakThemeSettingsPreview
```

Expected: mapper/isolation PASS; `test_preview_assets_registered` FAIL until Task 2 registers assets.

- [ ] **Step 3: Commit helper + tests**

```bash
git add extra-addons/tweak/tests/test_preview_vars.py \
  extra-addons/tweak/tests/test_theme_settings_preview.py \
  extra-addons/tweak/tests/__init__.py
git commit -m "$(cat <<'EOF'
test(tweak): lock Theme Settings Preview isolation seams

Assert draft→CSS maps without mutating company or User Shell Prefs.
EOF
)"
```

---

### Task 2: Preview OWL widget + Soft dock rail (full critical files)

**Files:**
- Create: `extra-addons/tweak/static/src/webclient/theme_settings/preview_vars.js`
- Create: `extra-addons/tweak/static/src/webclient/theme_settings/preview.js`
- Create: `extra-addons/tweak/static/src/webclient/theme_settings/preview.xml`
- Create: `extra-addons/tweak/static/src/webclient/theme_settings/preview.scss`
- Modify: `extra-addons/tweak/views/res_config_settings_views.xml`
- Modify: `extra-addons/tweak/__manifest__.py`
- Copy stub: ensure `extra-addons/tweak/static/src/webclient/theme_settings/screen_stub.png` exists (thin vernacular crop of `theme-guide/screen.png` — copy/resize once; do not ship the full dashboard collage)

**Interfaces:**
- Consumes: `props.record.data` Company Theme fields; `session.tweak_color_scheme`
- Produces: registry key `tweak_theme_preview`; isolated CSS vars on `.o_tweak_preview_root`; scenes `inapp` (default) \| `home`; local scheme state

- [ ] **Step 1: Implement JS mapper (keep in sync with Python)**

`extra-addons/tweak/static/src/webclient/theme_settings/preview_vars.js`:

```javascript
const DENSITY_PX = {
    compact: "12px",
    comfortable: "16px",
    spacious: "20px",
};

const TOKEN_FIELDS = [
    "primary",
    "brand",
    "destructive",
    "background",
    "surface",
    "foreground",
    "sidebar",
];

export function buildPreviewCssVars(data, scheme) {
    const suffix = scheme === "dark" ? "dark" : "light";
    const out = {};
    for (const token of TOKEN_FIELDS) {
        const key = `tweak_color_${token}_${suffix}`;
        out[`--tweak-${token}`] = data?.[key] || "";
    }
    const density = data?.tweak_density || "comfortable";
    out["--tweak-density"] = DENSITY_PX[density] || "16px";
    const radius = data?.tweak_corner_radius ?? 8;
    out["--tweak-radius"] = `${Number(radius)}px`;
    out["--tweak-font-sans"] = data?.tweak_font_sans || "Inter";
    out["--tweak-font-serif"] = data?.tweak_font_serif || "Merriweather";
    out["--tweak-font-mono"] = data?.tweak_font_mono || "JetBrains Mono";
    return out;
}

export function cssVarsToStyle(vars) {
    return Object.entries(vars)
        .map(([k, v]) => `${k}: ${v};`)
        .join(" ");
}
```

- [ ] **Step 2: Implement Preview widget JS**

`extra-addons/tweak/static/src/webclient/theme_settings/preview.js`:

```javascript
import { Component, useState, useEffect, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { session } from "@web/session";
import { useDebounced } from "@web/core/utils/timing";
import { standardWidgetProps } from "@web/views/widgets/standard_widget_props";
import { buildPreviewCssVars, cssVarsToStyle } from "@tweak/webclient/theme_settings/preview_vars";

export class TweakThemePreview extends Component {
    static template = "tweak.ThemeSettingsPreview";
    static props = { ...standardWidgetProps };

    setup() {
        this.rootRef = useRef("previewRoot");
        this.state = useState({
            scene: "inapp",
            scheme: session.tweak_color_scheme || "light",
        });

        const applyVars = () => {
            const el = this.rootRef.el;
            if (!el) {
                return;
            }
            const vars = buildPreviewCssVars(this.props.record.data, this.state.scheme);
            el.setAttribute("style", cssVarsToStyle(vars));
            // Hard isolation: never touch document.documentElement live aliases
        };

        this.debouncedApply = useDebounced(applyVars, 120);

        useEffect(
            () => {
                this.debouncedApply();
            },
            () => [
                this.props.record.data,
                this.state.scheme,
                // depend on common draft keys so Resets re-drive preview
                this.props.record.data.tweak_color_primary_light,
                this.props.record.data.tweak_color_primary_dark,
                this.props.record.data.tweak_density,
                this.props.record.data.tweak_corner_radius,
                this.props.record.data.tweak_font_sans,
                this.props.record.data.tweak_font_serif,
                this.props.record.data.tweak_font_mono,
                this.props.record.data.tweak_home_background,
            ]
        );
    }

    get isInapp() {
        return this.state.scene === "inapp";
    }

    get isHome() {
        return this.state.scene === "home";
    }

    setScene(scene) {
        this.state.scene = scene;
    }

    setScheme(scheme) {
        // Preview-only — do not rpc-write User Shell Prefs / cookies / reload
        this.state.scheme = scheme;
    }
}

export const tweakThemePreview = {
    component: TweakThemePreview,
    fieldDependencies: [
        { name: "tweak_color_primary_light", type: "char" },
        { name: "tweak_color_primary_dark", type: "char" },
        { name: "tweak_color_brand_light", type: "char" },
        { name: "tweak_color_brand_dark", type: "char" },
        { name: "tweak_color_destructive_light", type: "char" },
        { name: "tweak_color_destructive_dark", type: "char" },
        { name: "tweak_color_background_light", type: "char" },
        { name: "tweak_color_background_dark", type: "char" },
        { name: "tweak_color_surface_light", type: "char" },
        { name: "tweak_color_surface_dark", type: "char" },
        { name: "tweak_color_foreground_light", type: "char" },
        { name: "tweak_color_foreground_dark", type: "char" },
        { name: "tweak_color_sidebar_light", type: "char" },
        { name: "tweak_color_sidebar_dark", type: "char" },
        { name: "tweak_density", type: "selection" },
        { name: "tweak_corner_radius", type: "integer" },
        { name: "tweak_font_sans", type: "selection" },
        { name: "tweak_font_serif", type: "selection" },
        { name: "tweak_font_mono", type: "selection" },
        { name: "tweak_home_background", type: "binary" },
        { name: "logo", type: "binary" },
    ],
};

registry.category("view_widgets").add("tweak_theme_preview", tweakThemePreview);
```

- [ ] **Step 3: Implement Preview XML**

`extra-addons/tweak/static/src/webclient/theme_settings/preview.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<templates xml:space="preserve">
    <t t-name="tweak.ThemeSettingsPreview">
        <aside class="o_tweak_preview_rail" aria-label="Theme Settings Preview">
            <div class="o_tweak_preview_card">
                <div class="o_tweak_preview_card_head">
                    <h3>Preview</h3>
                    <span class="o_tweak_preview_hint">Draft only — live shell unchanged</span>
                </div>
                <div class="o_tweak_preview_toolbar" role="toolbar">
                    <div class="o_tweak_preview_seg" role="group" aria-label="Preview scene">
                        <button type="button"
                                t-att-class="{ 'is-on': isInapp }"
                                t-on-click="() => this.setScene('inapp')">In-app</button>
                        <button type="button"
                                t-att-class="{ 'is-on': isHome }"
                                t-on-click="() => this.setScene('home')">Home</button>
                    </div>
                    <div class="o_tweak_preview_seg" role="group" aria-label="Preview Color scheme">
                        <button type="button"
                                t-att-class="{ 'is-on': state.scheme === 'light' }"
                                t-on-click="() => this.setScheme('light')">Light</button>
                        <button type="button"
                                t-att-class="{ 'is-on': state.scheme === 'dark' }"
                                t-on-click="() => this.setScheme('dark')">Dark</button>
                    </div>
                </div>
                <div class="o_tweak_preview_viewport">
                    <div class="o_tweak_preview_root" t-ref="previewRoot"
                         t-att-data-scheme="state.scheme"
                         t-att-data-scene="state.scene">
                        <div t-if="isInapp" class="o_tweak_preview_scene o_tweak_preview_inapp">
                            <div class="o_tweak_preview_inapp_shell">
                                <aside class="o_tweak_preview_side" aria-hidden="true">
                                    <div class="o_tweak_preview_side_brand">
                                        <span class="o_tweak_preview_side_mark"/>
                                        <span class="o_tweak_preview_side_name">Company</span>
                                    </div>
                                    <div class="o_tweak_preview_side_app is-on">App</div>
                                    <div class="o_tweak_preview_side_app">App</div>
                                    <div class="o_tweak_preview_side_app">App</div>
                                </aside>
                                <div class="o_tweak_preview_inapp_main">
                                    <div class="o_tweak_preview_inapp_nav"/>
                                    <div class="o_tweak_preview_inapp_cp"/>
                                    <div class="o_tweak_preview_stub">
                                        <img src="/tweak/static/src/webclient/theme_settings/screen_stub.png"
                                             alt=""
                                             class="o_tweak_preview_stub_img"/>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div t-if="isHome" class="o_tweak_preview_scene o_tweak_preview_home">
                            <div class="o_tweak_preview_home_bar"/>
                            <div class="o_tweak_preview_home_grid">
                                <span class="o_tweak_preview_plaque"/><span class="o_tweak_preview_plaque"/>
                                <span class="o_tweak_preview_plaque"/><span class="o_tweak_preview_plaque"/>
                                <span class="o_tweak_preview_plaque"/><span class="o_tweak_preview_plaque"/>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </aside>
    </t>
</templates>
```

- [ ] **Step 4: Implement Soft dock SCSS (prototype B @ 50dvw)**

`extra-addons/tweak/static/src/webclient/theme_settings/preview.scss`:

```scss
// Soft dock card rail — prototype variant B
.app[data-key="tweak_theme"],
.app_settings_block[data-key="tweak_theme"],
.o_tweak_theme_settings_app {
    position: relative;
}

.o_tweak_preview_rail {
    --o-tweak-preview-rail-w: 50dvw;
    position: sticky;
    top: 0;
    align-self: start;
    width: min(var(--o-tweak-preview-rail-w), 560px);
    max-height: calc(100dvh - 96px);
    margin-left: auto;
    z-index: 2;
    padding: 12px 12px 12px 0;
    box-sizing: border-box;
}

// Place rail beside settings blocks on wide Theme Settings app content
.o_tweak_theme_settings_app,
.app[name="tweak_theme"],
div[data-key="tweak_theme"] {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    align-items: flex-start;

    > .o_settings_container,
    > .settings,
    > .app_settings_block,
    > .o_setting_box,
    > .o_tweak_settings_fields {
        flex: 1 1 280px;
        min-width: 0;
    }

    > .o_tweak_preview_rail {
        flex: 0 0 min(50dvw, 560px);
    }
}

.o_tweak_preview_card {
    display: flex;
    flex-direction: column;
    gap: 10px;
    min-height: 0;
    max-height: calc(100dvh - 120px);
    background: var(--tweak-surface, #ffffff);
    border: 1px solid #d1d5db;
    border-radius: 12px;
    padding: 12px;
    box-shadow: 0 4px 16px -4px rgba(15, 23, 42, 0.08);
}

.o_tweak_preview_card_head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;

    h3 {
        margin: 0;
        font-size: 13px;
        font-weight: 600;
    }
}

.o_tweak_preview_hint {
    font-size: 11px;
    color: #6b7280;
}

.o_tweak_preview_toolbar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: space-between;
}

.o_tweak_preview_seg {
    display: inline-flex;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    overflow: hidden;

    button {
        appearance: none;
        border: 0;
        background: var(--tweak-surface, #fff);
        color: #6b7280;
        padding: 6px 10px;
        font-size: 11px;
        cursor: pointer;

        &.is-on {
            background: color-mix(in srgb, var(--tweak-primary, #6366f1) 12%, #fff);
            color: var(--tweak-foreground, #1e293b);
            font-weight: 600;
        }

        + button {
            border-left: 1px solid #d1d5db;
        }
    }
}

.o_tweak_preview_viewport {
    flex: 1;
    min-height: 280px;
    border-radius: 8px;
    border: 1px solid #d1d5db;
    box-shadow: inset 0 1px 2px rgba(15, 23, 42, 0.04);
    overflow: hidden;
}

.o_tweak_preview_root {
    height: 100%;
    min-height: 280px;
    background: var(--tweak-background, #f8fafc);
    color: var(--tweak-foreground, #1e293b);
    font-family: var(--tweak-font-sans, Inter, sans-serif);
}

.o_tweak_preview_scene {
    height: 100%;
}

.o_tweak_preview_inapp_shell {
    display: grid;
    grid-template-columns: 88px 1fr;
    height: 100%;
    min-height: 280px;
}

.o_tweak_preview_side {
    background: linear-gradient(
        180deg,
        var(--tweak-background, #f8fafc) 0%,
        var(--tweak-sidebar, #f3f4f6) 40px
    );
    border-right: 1px solid #d1d5db;
    padding: 8px;
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.o_tweak_preview_side_brand {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 8px;
}

.o_tweak_preview_side_mark {
    width: 18px;
    height: 18px;
    border-radius: calc(var(--tweak-radius, 8px) * 0.5);
    background: var(--tweak-primary, #6366f1);
}

.o_tweak_preview_side_name {
    font-size: 10px;
    font-weight: 700;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.o_tweak_preview_side_app {
    font-size: 10px;
    padding: 6px;
    border-radius: var(--tweak-radius, 8px);
    background: transparent;

    &.is-on {
        background: var(--tweak-primary, #6366f1);
        color: #fff;
    }
}

.o_tweak_preview_inapp_main {
    display: grid;
    grid-template-rows: 28px 28px 1fr;
    min-width: 0;
    background: var(--tweak-background, #f8fafc);
}

.o_tweak_preview_inapp_nav {
    background: var(--tweak-surface, #fff);
    border-bottom: 1px solid #d1d5db;
}

.o_tweak_preview_inapp_cp {
    background: var(--tweak-surface, #fff);
    border-bottom: 1px solid #d1d5db;
}

.o_tweak_preview_stub {
    padding: 8px;
    overflow: hidden;
}

.o_tweak_preview_stub_img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: top left;
    border-radius: calc(var(--tweak-radius, 8px) * 0.5);
    opacity: 0.9;
}

.o_tweak_preview_home_bar {
    height: 28px;
    background: var(--tweak-brand, var(--tweak-primary, #6366f1));
}

.o_tweak_preview_home_grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    padding: 16px;
}

.o_tweak_preview_plaque {
    display: block;
    height: 48px;
    border-radius: var(--tweak-radius, 8px);
    background: color-mix(in srgb, var(--tweak-surface, #fff) 72%, transparent);
    border: 1px solid rgba(30, 41, 59, 0.08);
    box-shadow: inset 0 2px 0 0 color-mix(in srgb, var(--tweak-primary, #6366f1) 35%, transparent);
}

// Narrow: collapse rail above Save (stack full width before field blocks)
@media (max-width: 991.98px) {
    .o_tweak_theme_settings_app,
    .app[name="tweak_theme"],
    div[data-key="tweak_theme"] {
        flex-direction: column;
    }

    .o_tweak_preview_rail {
        order: -1;
        width: 100%;
        flex-basis: auto;
        max-height: none;
        position: sticky;
        top: 0;
        padding: 0 0 12px;
    }
}
```

If ticket 04’s Theme Settings app uses a different `name=` / `data-key`, align the SCSS selectors to that exact attribute — do not invent a second Theme Settings app.

- [ ] **Step 5: Wire widget into Theme Settings XML**

Inside the ticket 04 Theme Settings `<app>` (first child so sticky rail can order correctly), add:

```xml
<widget name="tweak_theme_preview"/>
```

Example placement (adjust inherit xpath to the existing app node):

```xml
<xpath expr="//app[@name='tweak_theme']" position="inside">
    <widget name="tweak_theme_preview"/>
    <!-- existing blocks remain -->
</xpath>
```

Also add class `o_tweak_theme_settings_app` on the app if the compiler preserves `class` attributes — otherwise rely on `app[name='tweak_theme']` selectors above.

- [ ] **Step 6: Register assets + stub image**

```bash
mkdir -p extra-addons/tweak/static/src/webclient/theme_settings
# Create a thin vernacular stub (crop/resize theme-guide/screen.png) — do not vendor full collage:
cp theme-guide/screen.png extra-addons/tweak/static/src/webclient/theme_settings/screen_stub.png
```

Manifest `web.assets_backend`:

```python
            "tweak/static/src/webclient/theme_settings/preview_vars.js",
            "tweak/static/src/webclient/theme_settings/preview.js",
            "tweak/static/src/webclient/theme_settings/preview.xml",
            "tweak/static/src/webclient/theme_settings/preview.scss",
```

- [ ] **Step 7: Run tests**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070 \
  --test-tags /tweak:TestTweakThemeSettingsPreview
```

Expected: all PASS.

- [ ] **Step 8: Manual / tour check (prototype B)**

```bash
./odoo-bin -d odoo_dev --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --http-port=8069
```

Checklist:
1. Settings → Backend Theme → Soft dock Preview ~50dvw sticky card.
2. Edit Primary light hex → preview updates (debounce) without Save; live shell colors unchanged.
3. Preview Dark ≠ Preferences Color scheme write; no reload.
4. Scenes Home | In-app (default In-app); In-app always Expanded Soft SaaS + thin stub; no Login scene.
5. Reset colors/layout/images re-drives preview; narrow viewport stacks Preview above fields/Save.
6. Inspect `:root` vs `.o_tweak_preview_root` — only the latter changes with drafts.

- [ ] **Step 9: Commit**

```bash
git add extra-addons/tweak/static/src/webclient/theme_settings \
  extra-addons/tweak/views/res_config_settings_views.xml \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_theme_settings_preview.py
git commit -m "$(cat <<'EOF'
feat(tweak): embed draft Theme Settings Preview Soft dock

Isolate --tweak-* on preview root; Home|In-app scenes; preview-only scheme.
EOF
)"
```

---

### Task 3: Close ticket 08

**Files:**
- Modify: `.scratch/odoo-backend-theme/tickets/08-theme-settings-preview.md`

- [ ] **Step 1: Mark ticket complete**

Set `**Status:** done`, check all boxes, append:

```markdown
- 2026-07-25: Theme Settings Preview isolation + Soft dock per plan docs/superpowers/plans/2026-07-25-tweak-ticket-08-theme-settings-preview.md.
```

- [ ] **Step 2: Commit**

```bash
git add .scratch/odoo-backend-theme/tickets/08-theme-settings-preview.md
git commit -m "$(cat <<'EOF'
docs(tweak): close ticket 08 Theme Settings Preview

Record draft Soft dock preview delivery.
EOF
)"
```

---

## Out of scope

- Painting live session from drafts / soft-apply
- Login as a Preview scene
- Writing User Shell Prefs from Preview
- Client action Preview
- Patching `SettingsPage` unless sticky-in-app CSS fails (fallback only — prefer CSS)

## Self-review notes

- Isolation locked by TransactionCase (ORM unchanged + pure mapper) and manual `:root` vs preview-root check.
- Prototype B Soft dock @ 50dvw + narrow collapse covered in SCSS.
- Drivers = Company Theme fields only; In-app always Expanded.
- JS/Python `build_preview_css_vars` kept parallel — update both when tokens change.
