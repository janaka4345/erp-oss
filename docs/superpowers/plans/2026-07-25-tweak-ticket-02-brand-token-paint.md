# Tweak Ticket 02 — Company Theme fields + Brand Token paint Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Persist Company Theme Brand Tokens (and layout/identity binaries) on `res.company`, inject active-company CSS custom properties on `web.webclient_bootstrap`, and publish light+dark hexes on `session_info` allowed companies — without Theme Settings UI yet.

**Architecture:** Company fields are the source of truth. `IrHttp` resolves the paint company from `cids` ∩ allowed companies (fallback `user.company_id`), builds a `:root` CSS string (pairs + live `--tweak-*` aliases bound to the light pair until ticket 03), and QWeb injects `<style id="tweak_brand_tokens">` early in the webclient head. Layer-2 `tokens.scss` only reads those vars. No MuK `ir.asset` replace.

**Tech Stack:** Odoo 19 Community, `res.company` fields, `IrHttp` / QWeb bootstrap, CSS custom properties, `TransactionCase` + `HttpCase` (`post_install`)

## Global Constraints

- Technical module name: `tweak` → `extra-addons/tweak/`
- Apps display name: **Tweak**; summary: `Community backend theme — branding, shell, and Theme Settings`
- Depends on Community `web` only; `excludes`: `web_enterprise`; no MuK packages
- Clean-room: inspired by MuK asset *seams*, never copy MuK module code
- No MuK-style `ir.attachment` + `ir.asset` SCSS replace for Brand Tokens (ADR 0002)
- Product language: [CONTEXT.md](../../../CONTEXT.md); map: [2026-07-25-tweak-full-module-map-design.md](../specs/2026-07-25-tweak-full-module-map-design.md); ticket: [.scratch/odoo-backend-theme/tickets/02-company-theme-brand-token-paint.md](../../../.scratch/odoo-backend-theme/tickets/02-company-theme-brand-token-paint.md)
- Always pass `--addons-path=addons,extra-addons` (stock `startup_readme.md` examples omit `extra-addons` — do not copy that omission)
- Test DB pattern: `./odoo-bin -d tweak_test --addons-path=addons,extra-addons --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo -i/-u tweak --test-enable --stop-after-init --http-port=8070`
- Domain names from CONTEXT.md: Company Theme, Brand Tokens, paint company = active company; edit company = Settings company (Theme Settings lands in ticket 04)

---

## File structure (ticket 02)

| Path | Responsibility |
|------|----------------|
| `extra-addons/tweak/models/res_company.py` | Company Theme fields + Corporate Modern defaults + CSS/helpers |
| `extra-addons/tweak/models/ir_http.py` | Paint company resolve; bootstrap CSS; `session_info` hexes |
| `extra-addons/tweak/models/__init__.py` | Import `res_company`, `ir_http` |
| `extra-addons/tweak/templates/webclient_bootstrap.xml` | Inject `<style id="tweak_brand_tokens">` early in head |
| `extra-addons/tweak/static/src/scss/tokens.scss` | Layer-2 helpers that consume `--tweak-*` only |
| `extra-addons/tweak/__manifest__.py` | Register data XML + `web.assets_backend` tokens.scss |
| `extra-addons/tweak/tests/test_brand_token_paint.py` | ORM defaults + HttpCase paint contract |
| `extra-addons/tweak/tests/__init__.py` | Import new test module |

### Corporate Modern defaults (bake into field defaults)

| Brand Token | Light | Dark |
|-------------|-------|------|
| Primary | `#6366F1` | `#818CF8` |
| Brand (Navbar) | `#6366F1` | `#818CF8` |
| Destructive | `#EF4444` | `#EF4444` |
| Background (Page background) | `#F8FAFC` | `#0F172A` |
| Surface | `#FFFFFF` | `#1E293B` |
| Foreground (Text) | `#1E293B` | `#E2E8F0` |
| Sidebar (Apps Sidebar) | `#F3F4F6` | `#1E293B` |

Layout defaults: Density `comfortable` (16px), Corner radius `8` (Soft), fonts Inter / Merriweather / JetBrains Mono.

### CSS custom property contract

Always emit pairs + live aliases (ticket 02 binds live aliases to **light** pair; ticket 03 rebinds from `color_scheme()`):

```css
:root {
  --tweak-primary-light: #6366F1;
  --tweak-primary-dark: #818CF8;
  --tweak-brand-light: #6366F1;
  --tweak-brand-dark: #818CF8;
  --tweak-destructive-light: #EF4444;
  --tweak-destructive-dark: #EF4444;
  --tweak-background-light: #F8FAFC;
  --tweak-background-dark: #0F172A;
  --tweak-surface-light: #FFFFFF;
  --tweak-surface-dark: #1E293B;
  --tweak-foreground-light: #1E293B;
  --tweak-foreground-dark: #E2E8F0;
  --tweak-sidebar-light: #F3F4F6;
  --tweak-sidebar-dark: #1E293B;
  --tweak-primary: var(--tweak-primary-light);
  --tweak-brand: var(--tweak-brand-light);
  --tweak-destructive: var(--tweak-destructive-light);
  --tweak-background: var(--tweak-background-light);
  --tweak-surface: var(--tweak-surface-light);
  --tweak-foreground: var(--tweak-foreground-light);
  --tweak-sidebar: var(--tweak-sidebar-light);
  --tweak-density: 16px;
  --tweak-radius: 8px;
  --tweak-font-sans: "Inter", sans-serif;
  --tweak-font-serif: "Merriweather", serif;
  --tweak-font-mono: "JetBrains Mono", monospace;
}
```

### `session_info` token map shape (per allowed company)

```python
{
    "tweak_brand_tokens": {
        "primary": {"light": "#6366F1", "dark": "#818CF8"},
        "brand": {"light": "#6366F1", "dark": "#818CF8"},
        "destructive": {"light": "#EF4444", "dark": "#EF4444"},
        "background": {"light": "#F8FAFC", "dark": "#0F172A"},
        "surface": {"light": "#FFFFFF", "dark": "#1E293B"},
        "foreground": {"light": "#1E293B", "dark": "#E2E8F0"},
        "sidebar": {"light": "#F3F4F6", "dark": "#1E293B"},
    }
}
```

---

### Task 1: Company Theme fields on `res.company`

**Files:**
- Create: `extra-addons/tweak/models/res_company.py`
- Modify: `extra-addons/tweak/models/__init__.py`
- Create: `extra-addons/tweak/tests/test_brand_token_paint.py`
- Modify: `extra-addons/tweak/tests/__init__.py`
- Test: `extra-addons/tweak/tests/test_brand_token_paint.py`

**Interfaces:**
- Consumes: Ticket 01 installable `tweak` module; core `res.company`
- Produces: Fields `tweak_primary_light/dark`, `tweak_brand_light/dark`, `tweak_destructive_light/dark`, `tweak_background_light/dark`, `tweak_surface_light/dark`, `tweak_foreground_light/dark`, `tweak_sidebar_light/dark`, `tweak_density`, `tweak_corner_radius`, `tweak_font_sans`, `tweak_font_serif`, `tweak_font_mono`, `tweak_favicon`, `tweak_home_background`; helpers `TWEAK_BRAND_TOKEN_KEYS`, `_tweak_density_px()`, `_tweak_font_css_family()`, `_tweak_brand_token_map()`, `_tweak_root_css(scheme="light")`

- [ ] **Step 1: Write the failing test**

Create `extra-addons/tweak/tests/test_brand_token_paint.py`:

```python
from odoo.tests import TransactionCase, HttpCase, tagged, new_test_user
from odoo import Command
import json
from uuid import uuid4


@tagged("post_install", "-at_install")
class TestTweakCompanyThemeFields(TransactionCase):
    def test_new_company_gets_corporate_modern_defaults(self):
        company = self.env["res.company"].create({"name": "Tweak Paint Co"})
        self.assertEqual(company.tweak_primary_light, "#6366F1")
        self.assertEqual(company.tweak_primary_dark, "#818CF8")
        self.assertEqual(company.tweak_brand_light, "#6366F1")
        self.assertEqual(company.tweak_brand_dark, "#818CF8")
        self.assertEqual(company.tweak_destructive_light, "#EF4444")
        self.assertEqual(company.tweak_destructive_dark, "#EF4444")
        self.assertEqual(company.tweak_background_light, "#F8FAFC")
        self.assertEqual(company.tweak_background_dark, "#0F172A")
        self.assertEqual(company.tweak_surface_light, "#FFFFFF")
        self.assertEqual(company.tweak_surface_dark, "#1E293B")
        self.assertEqual(company.tweak_foreground_light, "#1E293B")
        self.assertEqual(company.tweak_foreground_dark, "#E2E8F0")
        self.assertEqual(company.tweak_sidebar_light, "#F3F4F6")
        self.assertEqual(company.tweak_sidebar_dark, "#1E293B")
        self.assertEqual(company.tweak_density, "comfortable")
        self.assertEqual(company.tweak_corner_radius, 8)
        self.assertEqual(company.tweak_font_sans, "inter")
        self.assertEqual(company.tweak_font_serif, "merriweather")
        self.assertEqual(company.tweak_font_mono, "jetbrains_mono")
        self.assertFalse(company.tweak_favicon)
        self.assertFalse(company.tweak_home_background)

    def test_brand_token_map_shape(self):
        company = self.env["res.company"].create({"name": "Map Co"})
        token_map = company._tweak_brand_token_map()
        self.assertEqual(token_map["primary"]["light"], "#6366F1")
        self.assertEqual(token_map["primary"]["dark"], "#818CF8")
        self.assertEqual(set(token_map), {
            "primary", "brand", "destructive", "background",
            "surface", "foreground", "sidebar",
        })

    def test_root_css_emits_pairs_and_light_live_aliases(self):
        company = self.env["res.company"].create({
            "name": "CSS Co",
            "tweak_primary_light": "#111111",
            "tweak_primary_dark": "#EEEEEE",
        })
        css = company._tweak_root_css(scheme="light")
        self.assertIn("--tweak-primary-light: #111111;", css)
        self.assertIn("--tweak-primary-dark: #EEEEEE;", css)
        self.assertIn("--tweak-primary: var(--tweak-primary-light);", css)
        self.assertIn("--tweak-density: 16px;", css)
        self.assertIn("--tweak-radius: 8px;", css)
```

Update `extra-addons/tweak/tests/__init__.py`:

```python
from . import test_scaffold
from . import test_brand_token_paint
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — `res.company` has no `tweak_primary_light` (AttributeError / Invalid field).

- [ ] **Step 3: Write minimal implementation**

`extra-addons/tweak/models/res_company.py`:

```python
from odoo import api, fields, models

TWEAK_BRAND_TOKEN_KEYS = (
    "primary",
    "brand",
    "destructive",
    "background",
    "surface",
    "foreground",
    "sidebar",
)

TWEAK_DENSITY_PX = {
    "compact": 12,
    "comfortable": 16,
    "spacious": 20,
}

TWEAK_FONT_CSS = {
    "inter": '"Inter", sans-serif',
    "roboto": '"Roboto", sans-serif',
    "open_sans": '"Open Sans", sans-serif',
    "source_sans_3": '"Source Sans 3", sans-serif',
    "ibm_plex_sans": '"IBM Plex Sans", sans-serif',
    "lato": '"Lato", sans-serif',
    "nunito_sans": '"Nunito Sans", sans-serif',
    "merriweather": '"Merriweather", serif',
    "lora": '"Lora", serif',
    "source_serif_4": '"Source Serif 4", serif',
    "jetbrains_mono": '"JetBrains Mono", monospace',
    "fira_code": '"Fira Code", monospace',
    "source_code_pro": '"Source Code Pro", monospace',
    "ibm_plex_mono": '"IBM Plex Mono", monospace',
}

TWEAK_FONT_SANS_SELECTION = [
    ("inter", "Inter"),
    ("roboto", "Roboto"),
    ("open_sans", "Open Sans"),
    ("source_sans_3", "Source Sans 3"),
    ("ibm_plex_sans", "IBM Plex Sans"),
    ("lato", "Lato"),
    ("nunito_sans", "Nunito Sans"),
]

TWEAK_FONT_SERIF_SELECTION = [
    ("merriweather", "Merriweather"),
    ("lora", "Lora"),
    ("source_serif_4", "Source Serif 4"),
]

TWEAK_FONT_MONO_SELECTION = [
    ("jetbrains_mono", "JetBrains Mono"),
    ("fira_code", "Fira Code"),
    ("source_code_pro", "Source Code Pro"),
    ("ibm_plex_mono", "IBM Plex Mono"),
]


class ResCompany(models.Model):
    _inherit = "res.company"

    tweak_primary_light = fields.Char(default="#6366F1")
    tweak_primary_dark = fields.Char(default="#818CF8")
    tweak_brand_light = fields.Char(default="#6366F1")
    tweak_brand_dark = fields.Char(default="#818CF8")
    tweak_destructive_light = fields.Char(default="#EF4444")
    tweak_destructive_dark = fields.Char(default="#EF4444")
    tweak_background_light = fields.Char(default="#F8FAFC")
    tweak_background_dark = fields.Char(default="#0F172A")
    tweak_surface_light = fields.Char(default="#FFFFFF")
    tweak_surface_dark = fields.Char(default="#1E293B")
    tweak_foreground_light = fields.Char(default="#1E293B")
    tweak_foreground_dark = fields.Char(default="#E2E8F0")
    tweak_sidebar_light = fields.Char(default="#F3F4F6")
    tweak_sidebar_dark = fields.Char(default="#1E293B")

    tweak_density = fields.Selection(
        [
            ("compact", "Compact"),
            ("comfortable", "Comfortable"),
            ("spacious", "Spacious"),
        ],
        default="comfortable",
        required=True,
    )
    tweak_corner_radius = fields.Integer(default=8)

    tweak_font_sans = fields.Selection(
        TWEAK_FONT_SANS_SELECTION, default="inter", required=True
    )
    tweak_font_serif = fields.Selection(
        TWEAK_FONT_SERIF_SELECTION, default="merriweather", required=True
    )
    tweak_font_mono = fields.Selection(
        TWEAK_FONT_MONO_SELECTION, default="jetbrains_mono", required=True
    )

    tweak_favicon = fields.Binary(attachment=True)
    tweak_home_background = fields.Binary(attachment=True)

    def _tweak_density_px(self):
        self.ensure_one()
        return TWEAK_DENSITY_PX.get(self.tweak_density, 16)

    def _tweak_font_css_family(self, role):
        self.ensure_one()
        key = {
            "sans": self.tweak_font_sans,
            "serif": self.tweak_font_serif,
            "mono": self.tweak_font_mono,
        }[role]
        return TWEAK_FONT_CSS.get(key, TWEAK_FONT_CSS["inter" if role == "sans" else "merriweather" if role == "serif" else "jetbrains_mono"])

    def _tweak_brand_token_map(self):
        self.ensure_one()
        return {
            key: {
                "light": getattr(self, f"tweak_{key}_light") or "#000000",
                "dark": getattr(self, f"tweak_{key}_dark") or "#FFFFFF",
            }
            for key in TWEAK_BRAND_TOKEN_KEYS
        }

    def _tweak_root_css(self, scheme="light"):
        """Build :root CSS for Brand Tokens. scheme is light|dark (ticket 03 binds dark)."""
        self.ensure_one()
        scheme = "dark" if scheme == "dark" else "light"
        lines = [":root {"]
        for key in TWEAK_BRAND_TOKEN_KEYS:
            light = getattr(self, f"tweak_{key}_light") or "#000000"
            dark = getattr(self, f"tweak_{key}_dark") or "#FFFFFF"
            lines.append(f"  --tweak-{key}-light: {light};")
            lines.append(f"  --tweak-{key}-dark: {dark};")
        for key in TWEAK_BRAND_TOKEN_KEYS:
            suffix = "dark" if scheme == "dark" else "light"
            lines.append(f"  --tweak-{key}: var(--tweak-{key}-{suffix});")
        lines.append(f"  --tweak-density: {self._tweak_density_px()}px;")
        radius = max(0, min(24, int(self.tweak_corner_radius or 0)))
        lines.append(f"  --tweak-radius: {radius}px;")
        lines.append(f"  --tweak-font-sans: {self._tweak_font_css_family('sans')};")
        lines.append(f"  --tweak-font-serif: {self._tweak_font_css_family('serif')};")
        lines.append(f"  --tweak-font-mono: {self._tweak_font_css_family('mono')};")
        lines.append("}")
        return "\n".join(lines)
```

`extra-addons/tweak/models/__init__.py`:

```python
from . import res_company
```

- [ ] **Step 4: Run test to verify it passes**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: `TestTweakCompanyThemeFields` PASS (HttpCase tests not added yet).

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/res_company.py \
  extra-addons/tweak/models/__init__.py \
  extra-addons/tweak/tests/test_brand_token_paint.py \
  extra-addons/tweak/tests/__init__.py
git commit -m "$(cat <<'EOF'
feat(tweak): add Company Theme Brand Token fields

Persist light/dark Brand Tokens, density, radius, fonts, and binaries on res.company with Corporate Modern defaults.
EOF
)"
```

---

### Task 2: Paint company resolve + bootstrap CSS inject

**Files:**
- Create: `extra-addons/tweak/models/ir_http.py`
- Modify: `extra-addons/tweak/models/__init__.py`
- Create: `extra-addons/tweak/templates/webclient_bootstrap.xml`
- Modify: `extra-addons/tweak/__manifest__.py`
- Modify: `extra-addons/tweak/tests/test_brand_token_paint.py`
- Test: `extra-addons/tweak/tests/test_brand_token_paint.py`

**Interfaces:**
- Consumes: `ResCompany._tweak_root_css(scheme=...)`; request cookie `cids`; `user._get_company_ids()`; `IrHttp.color_scheme()` (still `"light"` until ticket 03)
- Produces: `IrHttp._tweak_resolve_paint_company()`, `IrHttp._tweak_brand_token_style()`, extended `webclient_rendering_context()` with `tweak_brand_token_style`; QWeb `<style id="tweak_brand_tokens">` before screen assets

- [ ] **Step 1: Write the failing tests**

Append to `extra-addons/tweak/tests/test_brand_token_paint.py`:

```python
@tagged("post_install", "-at_install")
class TestTweakPaintCompanyResolve(TransactionCase):
    def test_resolve_paint_company_from_cids_intersection(self):
        company_a = self.env["res.company"].create({"name": "A Paint"})
        company_b = self.env["res.company"].create({
            "name": "B Paint",
            "tweak_primary_light": "#ABCDEF",
        })
        user = new_test_user(
            self.env,
            "paint_user",
            password="paint",
            company_id=company_a.id,
            company_ids=[Command.set([company_a.id, company_b.id])],
        )
        IrHttp = self.env["ir.http"].with_user(user)
        # Simulate cookie ids via method kwargs helper (implementation accepts
        # optional cids_cookie for unit tests without a full HTTP request).
        paint = IrHttp._tweak_resolve_paint_company(
            user=user, cids_cookie=f"{company_b.id}-{company_a.id}"
        )
        self.assertEqual(paint, company_b)

    def test_resolve_falls_back_to_user_company_when_cids_invalid(self):
        company_a = self.env["res.company"].create({"name": "A Fallback"})
        company_other = self.env["res.company"].create({"name": "Other"})
        user = new_test_user(
            self.env,
            "paint_fallback",
            password="paint",
            company_id=company_a.id,
            company_ids=[Command.set([company_a.id])],
        )
        IrHttp = self.env["ir.http"]
        paint = IrHttp._tweak_resolve_paint_company(
            user=user, cids_cookie=str(company_other.id)
        )
        self.assertEqual(paint, company_a)


@tagged("post_install", "-at_install")
class TestTweakBrandTokenBootstrap(HttpCase):
    def test_webclient_bootstrap_contains_active_company_tokens(self):
        company = self.env.company
        company.write({"tweak_primary_light": "#123456"})
        self.authenticate("admin", "admin")
        self.opener.cookies.set("cids", str(company.id))
        response = self.url_open("/odoo")
        self.assertEqual(response.status_code, 200)
        html = response.text
        self.assertIn('id="tweak_brand_tokens"', html)
        self.assertIn("--tweak-primary-light: #123456;", html)
        self.assertIn("--tweak-primary: var(--tweak-primary-light);", html)

    def test_non_active_company_field_change_does_not_paint(self):
        company_a = self.env["res.company"].create({
            "name": "Active Paint Co",
            "tweak_primary_light": "#AAAAAA",
        })
        company_b = self.env["res.company"].create({
            "name": "Other Paint Co",
            "tweak_primary_light": "#BBBBBB",
        })
        user = new_test_user(
            self.env,
            "multi_paint",
            password="paint",
            company_id=company_a.id,
            company_ids=[Command.set([company_a.id, company_b.id])],
        )
        self.authenticate("multi_paint", "paint")
        self.opener.cookies.set("cids", str(company_a.id))
        response = self.url_open("/odoo")
        html = response.text
        self.assertIn("--tweak-primary-light: #AAAAAA;", html)
        self.assertNotIn("--tweak-primary-light: #BBBBBB;", html)
```

- [ ] **Step 2: Run tests to verify new ones fail**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — `ir.http` has no `_tweak_resolve_paint_company` / bootstrap lacks `tweak_brand_tokens`.

- [ ] **Step 3: Write minimal implementation**

`extra-addons/tweak/models/ir_http.py`:

```python
from odoo import models
from odoo.http import request


class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    def _tweak_resolve_paint_company(self, user=None, cids_cookie=None):
        """Paint company = first cids id ∩ allowed companies, else user.company_id."""
        user = user or self.env.user
        if cids_cookie is None and request:
            cids_cookie = request.httprequest.cookies.get("cids")
        allowed_ids = set(user._get_company_ids())
        if cids_cookie:
            for part in str(cids_cookie).replace(",", "-").split("-"):
                part = part.strip()
                if not part.isdigit():
                    continue
                cid = int(part)
                if cid in allowed_ids:
                    return self.env["res.company"].browse(cid).exists() or user.company_id
        return user.company_id

    def _tweak_brand_token_style(self):
        company = self._tweak_resolve_paint_company()
        if not company:
            return ""
        # Ticket 02: live aliases follow light pair. Ticket 03 binds color_scheme().
        scheme = "light"
        try:
            scheme = self.color_scheme() or "light"
        except Exception:
            scheme = "light"
        # Until ticket 03 enables dark, color_scheme() is always light — still call it
        # so the seam is ready.
        return company._tweak_root_css(scheme=scheme)

    def webclient_rendering_context(self):
        context = super().webclient_rendering_context()
        context["tweak_brand_token_style"] = self._tweak_brand_token_style()
        return context
```

Update `extra-addons/tweak/models/__init__.py`:

```python
from . import res_company
from . import ir_http
```

Create `extra-addons/tweak/templates/webclient_bootstrap.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <template id="tweak_webclient_bootstrap_brand_tokens" inherit_id="web.webclient_bootstrap">
        <xpath expr="//t[@t-set='head_web']" position="inside">
            <style t-if="tweak_brand_token_style" id="tweak_brand_tokens">
                <t t-out="tweak_brand_token_style"/>
            </style>
        </xpath>
    </template>
</odoo>
```

Update `extra-addons/tweak/__manifest__.py` `data` and keep existing assets:

```python
{
    "name": "Tweak",
    "summary": "Community backend theme — branding, shell, and Theme Settings",
    "description": """
        Clean-room Odoo Community backend theme (Tweak).
        Company Theme Brand Tokens + bootstrap CSS-var paint.
    """,
    "version": "19.0.1.1.0",
    "category": "Themes/Backend",
    "license": "LGPL-3",
    "depends": ["web"],
    "excludes": ["web_enterprise"],
    "data": [
        "templates/webclient_bootstrap.xml",
    ],
    "assets": {
        "web._assets_primary_variables": [
            (
                "before",
                "web/static/src/scss/primary_variables.scss",
                "tweak/static/src/scss/primary_variables.scss",
            ),
        ],
    },
    "installable": True,
    "application": False,
    "auto_install": False,
}
```

If the xpath does not place the style before screen CSS on your build, move the inject with:

```xml
<xpath expr="//t[@t-call-assets='web.assets_web'][@t-css='false']" position="before">
```

Keep `id="tweak_brand_tokens"` and the CSS content identical.

- [ ] **Step 4: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: paint resolve + bootstrap HttpCase tests PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/ir_http.py \
  extra-addons/tweak/models/__init__.py \
  extra-addons/tweak/templates/webclient_bootstrap.xml \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_brand_token_paint.py
git commit -m "$(cat <<'EOF'
feat(tweak): inject Brand Token CSS from paint company

Resolve active company from cids ∩ allowed and emit --tweak-* vars on webclient bootstrap.
EOF
)"
```

---

### Task 3: `session_info` Brand Token hexes for allowed companies

**Files:**
- Modify: `extra-addons/tweak/models/ir_http.py`
- Modify: `extra-addons/tweak/tests/test_brand_token_paint.py`
- Test: `extra-addons/tweak/tests/test_brand_token_paint.py`

**Interfaces:**
- Consumes: `ResCompany._tweak_brand_token_map()`; core `IrHttp.session_info()` `user_companies.allowed_companies`
- Produces: each `allowed_companies[id]` gains key `tweak_brand_tokens` with light+dark hex map

- [ ] **Step 1: Write the failing test**

Append to `TestTweakBrandTokenBootstrap` (or a sibling HttpCase class) in `test_brand_token_paint.py`:

```python
    def test_session_info_includes_brand_token_hexes(self):
        company = self.env.company
        company.write({
            "tweak_primary_light": "#101010",
            "tweak_primary_dark": "#F0F0F0",
        })
        self.authenticate("admin", "admin")
        payload = json.dumps({"jsonrpc": "2.0", "method": "call", "id": str(uuid4()), "params": {}})
        headers = {"Content-Type": "application/json"}
        response = self.url_open(
            "/web/session/get_session_info", data=payload, headers=headers
        )
        self.assertEqual(response.status_code, 200)
        result = response.json()["result"]
        allowed = result["user_companies"]["allowed_companies"]
        entry = allowed[str(company.id)]
        self.assertIn("tweak_brand_tokens", entry)
        self.assertEqual(entry["tweak_brand_tokens"]["primary"]["light"], "#101010")
        self.assertEqual(entry["tweak_brand_tokens"]["primary"]["dark"], "#F0F0F0")
        for key in (
            "primary", "brand", "destructive", "background",
            "surface", "foreground", "sidebar",
        ):
            self.assertIn("light", entry["tweak_brand_tokens"][key])
            self.assertIn("dark", entry["tweak_brand_tokens"][key])
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — `tweak_brand_tokens` missing from allowed company entry.

- [ ] **Step 3: Write minimal implementation**

Add to `extra-addons/tweak/models/ir_http.py` inside `IrHttp`:

```python
    def session_info(self):
        result = super().session_info()
        user_companies = result.get("user_companies")
        if not user_companies:
            return result
        allowed = user_companies.get("allowed_companies") or {}
        Company = self.env["res.company"].sudo()
        for cid, data in allowed.items():
            company = Company.browse(int(cid))
            if company.exists():
                data["tweak_brand_tokens"] = company._tweak_brand_token_map()
        return result
```

- [ ] **Step 4: Run test to verify it passes**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: `test_session_info_includes_brand_token_hexes` PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/ir_http.py \
  extra-addons/tweak/tests/test_brand_token_paint.py
git commit -m "$(cat <<'EOF'
feat(tweak): publish Brand Token hexes on session_info

Attach light+dark token maps to each allowed company for client consumers.
EOF
)"
```

---

### Task 4: Layer-2 `tokens.scss` helpers + no MuK replace regression

**Files:**
- Create: `extra-addons/tweak/static/src/scss/tokens.scss`
- Modify: `extra-addons/tweak/__manifest__.py`
- Modify: `extra-addons/tweak/tests/test_brand_token_paint.py`
- Test: `extra-addons/tweak/tests/test_brand_token_paint.py`

**Interfaces:**
- Consumes: runtime `--tweak-*` custom properties from bootstrap
- Produces: `web.assets_backend` registration of `tokens.scss` (helpers only; no `$o-*` writes)

- [ ] **Step 1: Write the failing test**

Append to `TestTweakCompanyThemeFields`:

```python
    def test_tokens_scss_registered_on_backend_assets(self):
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_backend", {})
        paths = [entry[0] for entry in asset_paths]
        self.assertIn(
            "/tweak/static/src/scss/tokens.scss",
            paths,
            "Expected layer-2 tokens.scss on web.assets_backend",
        )

    def test_still_no_muk_style_color_replace(self):
        replaces = self.env["ir.asset"].search(
            [
                ("directive", "=", "replace"),
                "|",
                ("path", "ilike", "tweak%"),
                ("target", "ilike", "tweak%"),
            ]
        )
        self.assertFalse(replaces)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: `test_tokens_scss_registered_on_backend_assets` FAIL.

- [ ] **Step 3: Write minimal implementation**

Create `extra-addons/tweak/static/src/scss/tokens.scss`:

```scss
///
/// Tweak layer-2 helpers — read runtime --tweak-* only.
/// Never assign Brand Token hex into $o-* here (ADR 0002).
///

@mixin tweak-surface {
  background-color: var(--tweak-surface);
  color: var(--tweak-foreground);
  border-radius: var(--tweak-radius);
}

@mixin tweak-page-background {
  background-color: var(--tweak-background);
  color: var(--tweak-foreground);
}

@mixin tweak-signal-accent {
  color: var(--tweak-primary);
}

// Smoke consumer so the vars are exercised in the backend bundle.
.o_web_client {
  --tweak-font-sans-applied: var(--tweak-font-sans);
}
```

Update assets in `__manifest__.py`:

```python
    "assets": {
        "web._assets_primary_variables": [
            (
                "before",
                "web/static/src/scss/primary_variables.scss",
                "tweak/static/src/scss/primary_variables.scss",
            ),
        ],
        "web.assets_backend": [
            "tweak/static/src/scss/tokens.scss",
        ],
    },
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: all ticket 02 tests PASS.

- [ ] **Step 5: Mark ticket 02 complete + commit**

In `.scratch/odoo-backend-theme/tickets/02-company-theme-brand-token-paint.md`:

- Set `**Status:** done`
- Check all acceptance criteria boxes
- Append under `## Comments`:

```markdown
- 2026-07-25: Implemented Company Theme fields + bootstrap/--tweak-* paint + session_info hexes per plan docs/superpowers/plans/2026-07-25-tweak-ticket-02-brand-token-paint.md.
```

```bash
git add extra-addons/tweak/static/src/scss/tokens.scss \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_brand_token_paint.py \
  .scratch/odoo-backend-theme/tickets/02-company-theme-brand-token-paint.md
git commit -m "$(cat <<'EOF'
feat(tweak): add layer-2 tokens.scss helpers

Register backend SCSS that consumes --tweak-* only; close ticket 02 paint contract.
EOF
)"
```

---

## Out of scope (do not do in this plan)

- Color scheme User Shell Pref / dark bundle / live alias dark bind (ticket 03)
- Theme Settings UI, resets, Font allowlist woff2 files, save/apply reload (ticket 04)
- Login branding (ticket 05)
- Home / Apps Sidebar / Preview / view polish (06–09)
- Copying files from `reference-only/muk_*`

## Self-review notes

- Ticket 02 acceptance criteria map to Tasks 1–4.
- Paint company uses `cids` ∩ allowed, not bare `env.company`.
- Live `--tweak-*` aliases present (light-bound until 03); pairs always emitted.
- No placeholders; hexes, field names, CSS ids, and commands are concrete.
- No MuK color `ir.asset` replace.
