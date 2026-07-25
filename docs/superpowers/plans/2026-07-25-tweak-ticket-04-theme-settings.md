# Tweak Ticket 04 — Theme Settings editor + resets + save/apply Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship Theme Settings under Settings → Backend Theme (Identity → Colors → Typography → Layout) with three resets, bundled Font allowlist woff2 files, a user-menu link, and Save/Reset full-reload only when Settings company equals the active paint company — with **no** User Shell Prefs on the form.

**Architecture:** Related fields on `res.config.settings` bridge to ticket 02 `res.company` Company Theme fields. Reset object methods restore Corporate Modern buckets. `execute()` (and reset actions) return `ir.actions.client` `reload` only when `company_id` == paint company from `cids`; otherwise persist-only. Fonts live under `static/fonts/<family>/` and are declared in `web.assets_backend`. User-menu item opens the settings action scoped to the Backend Theme app.

**Tech Stack:** Odoo 19 Community, `res.config.settings`, QWeb settings form, woff2 font assets, OWL `user_menuitems`, `TransactionCase`

## Global Constraints

- Technical module name: `tweak` → `extra-addons/tweak/`
- Apps display name: **Tweak**; summary: `Community backend theme — branding, shell, and Theme Settings`
- Depends on Community `web` only; `excludes`: `web_enterprise`; no MuK packages
- Clean-room: inspired by MuK asset *seams*, never copy MuK module code
- No MuK-style `ir.attachment` + `ir.asset` SCSS replace for Brand Tokens (ADR 0002)
- Product language: [CONTEXT.md](../../../CONTEXT.md); map: [2026-07-25-tweak-full-module-map-design.md](../specs/2026-07-25-tweak-full-module-map-design.md); ticket: [.scratch/odoo-backend-theme/tickets/04-theme-settings-editor-save-apply.md](../../../.scratch/odoo-backend-theme/tickets/04-theme-settings-editor-save-apply.md)
- Always pass `--addons-path=addons,extra-addons`
- Test DB pattern: `./odoo-bin -d tweak_test --addons-path=addons,extra-addons --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo -i/-u tweak --test-enable --stop-after-init --http-port=8070`
- Theme Settings edits **Company Theme** for the Settings company only — never Apps Sidebar mode or Color scheme
- Labels never say “database-global” or “system”
- No Theme Settings Preview widget in this ticket (ticket 08)
- Blocked by ticket 02

---

## File structure (ticket 04)

| Path | Responsibility |
|------|----------------|
| `extra-addons/tweak/models/res_config_settings.py` | Related Company Theme fields; resets; conditional reload `execute` |
| `extra-addons/tweak/views/res_config_settings_views.xml` | Theme Settings `<app>` sections + reset buttons |
| `extra-addons/tweak/static/fonts/<family>/` | 14-family Font allowlist woff2 + LICENSE |
| `extra-addons/tweak/static/src/scss/fonts.scss` | `@font-face` for allowlist |
| `extra-addons/tweak/static/src/webclient/theme_settings/theme_settings_menu.js` | User-menu → Theme Settings |
| `extra-addons/tweak/__manifest__.py` | Data + font/JS assets |
| `extra-addons/tweak/tests/test_theme_settings.py` | Resets + apply rule |

### Corporate Modern reset targets

Colors (all light+dark pairs): Primary `#6366F1`/`#818CF8`, Brand `#6366F1`/`#818CF8`, Destructive `#EF4444`/`#EF4444`, Background `#F8FAFC`/`#0F172A`, Surface `#FFFFFF`/`#1E293B`, Foreground `#1E293B`/`#E2E8F0`, Sidebar `#F3F4F6`/`#1E293B`.

Layout reset: fonts Inter / Merriweather / JetBrains Mono; Density `comfortable`; Corner radius `8`.

Images reset: clear `tweak_favicon` + `tweak_home_background` only; core `logo` untouched.

Density px: Compact 12 / Comfortable 16 / Spacious 20. Radius snaps: None 0 / Sharp 4 / Soft 8 / Rounded 12 (slider still 0–24).

---

### Task 1: `res.config.settings` bridge + Theme Settings form

**Files:**
- Create: `extra-addons/tweak/models/res_config_settings.py`
- Modify: `extra-addons/tweak/models/__init__.py`
- Create: `extra-addons/tweak/views/res_config_settings_views.xml`
- Modify: `extra-addons/tweak/__manifest__.py`
- Create: `extra-addons/tweak/tests/test_theme_settings.py`
- Modify: `extra-addons/tweak/tests/__init__.py`
- Test: `extra-addons/tweak/tests/test_theme_settings.py`

**Interfaces:**
- Consumes: Ticket 02 company fields; `base_setup` / `res.config.settings.company_id`
- Produces: Related settings fields; XML app `tweak_backend_theme` with sections Identity → Colors → Typography → Layout

- [ ] **Step 1: Write the failing test**

Create `extra-addons/tweak/tests/test_theme_settings.py`:

```python
from odoo.tests import TransactionCase, tagged, new_test_user
from odoo import Command


@tagged("post_install", "-at_install")
class TestTweakThemeSettingsForm(TransactionCase):
    def test_theme_settings_view_has_required_sections_and_no_shell_prefs(self):
        view = self.env.ref("tweak.res_config_settings_view_form")
        arch = view.arch_db
        self.assertIn("Backend Theme", arch)
        self.assertIn("Identity", arch)
        self.assertIn("Colors", arch)
        self.assertIn("Typography", arch)
        self.assertIn("Layout", arch)
        self.assertIn("tweak_primary_light", arch)
        self.assertIn("tweak_favicon", arch)
        self.assertIn("tweak_font_sans", arch)
        self.assertIn("tweak_density", arch)
        self.assertIn("tweak_corner_radius", arch)
        self.assertNotIn("tweak_color_scheme", arch)
        # Sidebar Brand Token row is allowed; Apps Sidebar *mode* User Shell Pref is not
        self.assertNotIn("tweak_apps_sidebar", arch)
        self.assertNotIn("Expanded", arch)
        self.assertNotIn("Collapsed", arch)
        self.assertNotIn("Hidden", arch)
        # Role labels present; forbidden wording absent
        self.assertIn("Navbar", arch)
        self.assertIn("Page background", arch)
        self.assertNotIn("database-global", arch.lower())
        self.assertNotIn("database global", arch.lower())

    def test_settings_related_writes_company_theme(self):
        company = self.env.company
        settings = self.env["res.config.settings"].create({
            "company_id": company.id,
            "tweak_primary_light": "#112233",
        })
        settings.execute()
        self.assertEqual(company.tweak_primary_light, "#112233")
```

Update `tests/__init__.py`:

```python
from . import test_scaffold
from . import test_brand_token_paint
from . import test_color_scheme
from . import test_theme_settings
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — settings model/view missing.

- [ ] **Step 3: Write minimal implementation**

`extra-addons/tweak/models/res_config_settings.py`:

```python
from odoo import api, fields, models
from odoo.http import request

CORPORATE_MODERN_COLORS = {
    "tweak_primary_light": "#6366F1",
    "tweak_primary_dark": "#818CF8",
    "tweak_brand_light": "#6366F1",
    "tweak_brand_dark": "#818CF8",
    "tweak_destructive_light": "#EF4444",
    "tweak_destructive_dark": "#EF4444",
    "tweak_background_light": "#F8FAFC",
    "tweak_background_dark": "#0F172A",
    "tweak_surface_light": "#FFFFFF",
    "tweak_surface_dark": "#1E293B",
    "tweak_foreground_light": "#1E293B",
    "tweak_foreground_dark": "#E2E8F0",
    "tweak_sidebar_light": "#F3F4F6",
    "tweak_sidebar_dark": "#1E293B",
}

CORPORATE_MODERN_LAYOUT = {
    "tweak_font_sans": "inter",
    "tweak_font_serif": "merriweather",
    "tweak_font_mono": "jetbrains_mono",
    "tweak_density": "comfortable",
    "tweak_corner_radius": 8,
}


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    tweak_primary_light = fields.Char(related="company_id.tweak_primary_light", readonly=False)
    tweak_primary_dark = fields.Char(related="company_id.tweak_primary_dark", readonly=False)
    tweak_brand_light = fields.Char(related="company_id.tweak_brand_light", readonly=False)
    tweak_brand_dark = fields.Char(related="company_id.tweak_brand_dark", readonly=False)
    tweak_destructive_light = fields.Char(related="company_id.tweak_destructive_light", readonly=False)
    tweak_destructive_dark = fields.Char(related="company_id.tweak_destructive_dark", readonly=False)
    tweak_background_light = fields.Char(related="company_id.tweak_background_light", readonly=False)
    tweak_background_dark = fields.Char(related="company_id.tweak_background_dark", readonly=False)
    tweak_surface_light = fields.Char(related="company_id.tweak_surface_light", readonly=False)
    tweak_surface_dark = fields.Char(related="company_id.tweak_surface_dark", readonly=False)
    tweak_foreground_light = fields.Char(related="company_id.tweak_foreground_light", readonly=False)
    tweak_foreground_dark = fields.Char(related="company_id.tweak_foreground_dark", readonly=False)
    tweak_sidebar_light = fields.Char(related="company_id.tweak_sidebar_light", readonly=False)
    tweak_sidebar_dark = fields.Char(related="company_id.tweak_sidebar_dark", readonly=False)

    tweak_density = fields.Selection(related="company_id.tweak_density", readonly=False)
    tweak_corner_radius = fields.Integer(related="company_id.tweak_corner_radius", readonly=False)
    tweak_font_sans = fields.Selection(related="company_id.tweak_font_sans", readonly=False)
    tweak_font_serif = fields.Selection(related="company_id.tweak_font_serif", readonly=False)
    tweak_font_mono = fields.Selection(related="company_id.tweak_font_mono", readonly=False)

    tweak_favicon = fields.Binary(related="company_id.tweak_favicon", readonly=False)
    tweak_home_background = fields.Binary(related="company_id.tweak_home_background", readonly=False)
    # Core logo (Identity) — related for editing, not a parallel Tweak field
    tweak_logo = fields.Binary(related="company_id.logo", readonly=False)

    def _tweak_paint_company(self):
        return self.env["ir.http"]._tweak_resolve_paint_company()

    def _tweak_reload_if_settings_company_active(self):
        self.ensure_one()
        paint = self._tweak_paint_company()
        if paint and self.company_id.id == paint.id:
            return {"type": "ir.actions.client", "tag": "reload"}
        return False

    def execute(self):
        action = super().execute()
        # Core always returns reload; suppress when editing a non-active company.
        if (
            isinstance(action, dict)
            and action.get("tag") == "reload"
            and self.company_id.id != self._tweak_paint_company().id
        ):
            return False
        return action
```

Update `models/__init__.py`:

```python
from . import res_company
from . import ir_http
from . import res_users
from . import res_config_settings
```

Create `extra-addons/tweak/views/res_config_settings_views.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="res_config_settings_view_form" model="ir.ui.view">
        <field name="name">res.config.settings.view.form.inherit.tweak</field>
        <field name="model">res.config.settings</field>
        <field name="inherit_id" ref="base.res_config_settings_view_form"/>
        <field name="arch" type="xml">
            <xpath expr="//form" position="inside">
                <app string="Backend Theme" name="tweak_backend_theme">
                    <block title="Identity" name="tweak_identity">
                        <setting string="Logo" help="Company logo used in the shell and login">
                            <field name="tweak_logo" widget="image" class="ml16" options="{'size': [90, 90]}"/>
                        </setting>
                        <setting string="Favicon" help="Browser tab icon for this company">
                            <field name="tweak_favicon" widget="image" class="ml16" options="{'size': [32, 32]}"/>
                        </setting>
                        <setting string="Home background" help="Optional image under the paper Brand Token veil on Home">
                            <field name="tweak_home_background" widget="image" class="ml16"/>
                        </setting>
                        <setting>
                            <button name="action_tweak_reset_images" type="object" string="Reset images" class="btn-secondary"/>
                        </setting>
                    </block>

                    <block title="Colors" name="tweak_colors">
                        <setting string="Primary" help="Signal accent / primary actions">
                            <div class="d-flex gap-3">
                                <div><label for="tweak_primary_light" string="Light"/><field name="tweak_primary_light" widget="color"/></div>
                                <div><label for="tweak_primary_dark" string="Dark"/><field name="tweak_primary_dark" widget="color"/></div>
                            </div>
                        </setting>
                        <setting string="Navbar" help="Brand chrome / navbar">
                            <div class="d-flex gap-3">
                                <div><label for="tweak_brand_light" string="Light"/><field name="tweak_brand_light" widget="color"/></div>
                                <div><label for="tweak_brand_dark" string="Dark"/><field name="tweak_brand_dark" widget="color"/></div>
                            </div>
                        </setting>
                        <setting string="Destructive">
                            <div class="d-flex gap-3">
                                <div><label for="tweak_destructive_light" string="Light"/><field name="tweak_destructive_light" widget="color"/></div>
                                <div><label for="tweak_destructive_dark" string="Dark"/><field name="tweak_destructive_dark" widget="color"/></div>
                            </div>
                        </setting>
                        <setting string="Page background">
                            <div class="d-flex gap-3">
                                <div><label for="tweak_background_light" string="Light"/><field name="tweak_background_light" widget="color"/></div>
                                <div><label for="tweak_background_dark" string="Dark"/><field name="tweak_background_dark" widget="color"/></div>
                            </div>
                        </setting>
                        <setting string="Surface">
                            <div class="d-flex gap-3">
                                <div><label for="tweak_surface_light" string="Light"/><field name="tweak_surface_light" widget="color"/></div>
                                <div><label for="tweak_surface_dark" string="Dark"/><field name="tweak_surface_dark" widget="color"/></div>
                            </div>
                        </setting>
                        <setting string="Text">
                            <div class="d-flex gap-3">
                                <div><label for="tweak_foreground_light" string="Light"/><field name="tweak_foreground_light" widget="color"/></div>
                                <div><label for="tweak_foreground_dark" string="Dark"/><field name="tweak_foreground_dark" widget="color"/></div>
                            </div>
                        </setting>
                        <setting string="Apps Sidebar">
                            <div class="d-flex gap-3">
                                <div><label for="tweak_sidebar_light" string="Light"/><field name="tweak_sidebar_light" widget="color"/></div>
                                <div><label for="tweak_sidebar_dark" string="Dark"/><field name="tweak_sidebar_dark" widget="color"/></div>
                            </div>
                        </setting>
                        <setting>
                            <button name="action_tweak_reset_colors" type="object" string="Reset colors" class="btn-secondary"/>
                        </setting>
                    </block>

                    <block title="Typography" name="tweak_typography">
                        <setting string="Sans" help="Font allowlist sans family">
                            <field name="tweak_font_sans"/>
                        </setting>
                        <setting string="Serif" help="Font allowlist serif family">
                            <field name="tweak_font_serif"/>
                        </setting>
                        <setting string="Mono" help="Font allowlist mono family">
                            <field name="tweak_font_mono"/>
                        </setting>
                    </block>

                    <block title="Layout" name="tweak_layout">
                        <setting string="Density" help="Compact 12 · Comfortable 16 · Spacious 20">
                            <field name="tweak_density" widget="radio" options="{'horizontal': true}"/>
                        </setting>
                        <setting string="Corner radius" help="0–24px; snaps None 0 · Sharp 4 · Soft 8 · Rounded 12">
                            <field name="tweak_corner_radius"/>
                        </setting>
                        <setting>
                            <button name="action_tweak_reset_layout" type="object" string="Reset layout" class="btn-secondary"/>
                        </setting>
                    </block>
                </app>
            </xpath>
        </field>
    </record>
</odoo>
```

Update manifest `data` to include the view (reset methods added in Task 2 — temporarily stub them in the same model file so the form loads):

Add stub methods now so XML buttons resolve:

```python
    def action_tweak_reset_colors(self):
        self.ensure_one()
        self.company_id.write(CORPORATE_MODERN_COLORS)
        return self._tweak_reload_if_settings_company_active()

    def action_tweak_reset_images(self):
        self.ensure_one()
        self.company_id.write({
            "tweak_favicon": False,
            "tweak_home_background": False,
        })
        return self._tweak_reload_if_settings_company_active()

    def action_tweak_reset_layout(self):
        self.ensure_one()
        self.company_id.write(CORPORATE_MODERN_LAYOUT)
        return self._tweak_reload_if_settings_company_active()
```

Manifest:

```python
    "data": [
        "templates/webclient_bootstrap.xml",
        "views/res_users_views.xml",
        "views/res_config_settings_views.xml",
    ],
```

If `base_setup` is required for `company_id` on settings, add `"base_setup"` to `depends` (Community settings company selector lives there). Prefer depending on `base_setup` when the inherit needs `company_id`:

```python
    "depends": ["web", "base_setup"],
```

`base_setup` depends on `web` — still no `web_enterprise`.

- [ ] **Step 4: Run test to verify it passes**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: form + related-write tests PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/res_config_settings.py \
  extra-addons/tweak/models/__init__.py \
  extra-addons/tweak/views/res_config_settings_views.xml \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_theme_settings.py \
  extra-addons/tweak/tests/__init__.py
git commit -m "$(cat <<'EOF'
feat(tweak): add Theme Settings Backend Theme form

Expose Company Theme Identity→Colors→Typography→Layout with related settings fields.
EOF
)"
```

---

### Task 2: Reset bucket tests (Logo untouched)

**Files:**
- Modify: `extra-addons/tweak/tests/test_theme_settings.py`
- Modify: `extra-addons/tweak/models/res_config_settings.py` (only if resets incomplete)
- Test: `extra-addons/tweak/tests/test_theme_settings.py`

**Interfaces:**
- Consumes: `action_tweak_reset_colors|images|layout`
- Produces: Proven reset buckets matching product inventory

- [ ] **Step 1: Write the failing tests**

```python
@tagged("post_install", "-at_install")
class TestTweakThemeSettingsResets(TransactionCase):
    def setUp(self):
        super().setUp()
        self.company = self.env.company
        self.company.write({
            "tweak_primary_light": "#000001",
            "tweak_primary_dark": "#000002",
            "tweak_font_sans": "roboto",
            "tweak_density": "spacious",
            "tweak_corner_radius": 20,
            "logo": b"LOGOBYTES",
            "tweak_favicon": b"FAVICON",
            "tweak_home_background": b"HOMEBG",
        })
        self.settings = self.env["res.config.settings"].create({
            "company_id": self.company.id,
        })

    def test_reset_colors_restores_corporate_modern_pairs(self):
        self.settings.action_tweak_reset_colors()
        self.assertEqual(self.company.tweak_primary_light, "#6366F1")
        self.assertEqual(self.company.tweak_primary_dark, "#818CF8")
        self.assertEqual(self.company.tweak_background_dark, "#0F172A")
        self.assertEqual(self.company.tweak_sidebar_light, "#F3F4F6")

    def test_reset_images_clears_favicon_and_home_bg_leaves_logo(self):
        self.settings.action_tweak_reset_images()
        self.assertFalse(self.company.tweak_favicon)
        self.assertFalse(self.company.tweak_home_background)
        self.assertTrue(self.company.logo)

    def test_reset_layout_restores_fonts_density_radius(self):
        self.settings.action_tweak_reset_layout()
        self.assertEqual(self.company.tweak_font_sans, "inter")
        self.assertEqual(self.company.tweak_font_serif, "merriweather")
        self.assertEqual(self.company.tweak_font_mono, "jetbrains_mono")
        self.assertEqual(self.company.tweak_density, "comfortable")
        self.assertEqual(self.company.tweak_corner_radius, 8)
```

- [ ] **Step 2: Run tests to verify they fail (or pass if stubs already correct)**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL only if reset methods were not implemented in Task 1; otherwise PASS. If FAIL, complete the three `action_tweak_reset_*` methods from Task 1 Step 3.

- [ ] **Step 3: Ensure implementation matches tests**

Confirm `action_tweak_reset_images` does **not** write `logo` / `tweak_logo`. Confirm `action_tweak_reset_colors` writes all 14 color fields from `CORPORATE_MODERN_COLORS`. Confirm `action_tweak_reset_layout` writes all five layout keys.

- [ ] **Step 4: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: reset tests PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/res_config_settings.py \
  extra-addons/tweak/tests/test_theme_settings.py
git commit -m "$(cat <<'EOF'
test(tweak): lock Theme Settings reset buckets

Assert Reset colors/images/layout scopes and that Reset images leaves Logo.
EOF
)"
```

---

### Task 3: Save/apply reload vs persist-only rule

**Files:**
- Modify: `extra-addons/tweak/models/res_config_settings.py`
- Modify: `extra-addons/tweak/tests/test_theme_settings.py`
- Test: `extra-addons/tweak/tests/test_theme_settings.py`

**Interfaces:**
- Consumes: `_tweak_resolve_paint_company()`; `execute()`; reset actions
- Produces: Reload client action iff Settings `company_id` == paint company; else `False` / no reload after successful persist

- [ ] **Step 1: Write the failing tests**

```python
@tagged("post_install", "-at_install")
class TestTweakThemeSettingsApplyRule(TransactionCase):
    def test_execute_reloads_when_settings_company_is_active(self):
        company = self.env.company
        settings = self.env["res.config.settings"].create({
            "company_id": company.id,
            "tweak_primary_light": "#ABCDEF",
        })
        # Force paint company == settings company via helper monkeypatch-style call
        action = settings.execute()
        self.assertTrue(
            isinstance(action, dict) and action.get("tag") == "reload",
            "Save must full-reload when Settings company is the paint company",
        )
        self.assertEqual(company.tweak_primary_light, "#ABCDEF")

    def test_execute_persist_only_when_settings_company_not_active(self):
        company_a = self.env.company
        company_b = self.env["res.company"].create({
            "name": "Other Settings Co",
            "tweak_primary_light": "#010101",
        })
        # User allowed both; paint resolves to A when cids=A
        user = self.env.user
        user.write({"company_ids": [Command.link(company_b.id)]})
        settings = self.env["res.config.settings"].create({
            "company_id": company_b.id,
            "tweak_primary_light": "#020202",
        })
        # Simulate paint company A
        IrHttp = self.env["ir.http"]
        original = IrHttp._tweak_resolve_paint_company

        def _paint_a(self_http, user=None, cids_cookie=None):
            return company_a

        IrHttp._tweak_resolve_paint_company = _paint_a.__get__(IrHttp, type(IrHttp))
        try:
            action = settings.execute()
        finally:
            IrHttp._tweak_resolve_paint_company = original
        self.assertFalse(
            action,
            "Save must persist-only (no reload) when Settings company != active",
        )
        self.assertEqual(company_b.tweak_primary_light, "#020202")
        self.assertNotEqual(company_a.tweak_primary_light, "#020202")

    def test_reset_colors_follow_same_apply_rule(self):
        company_a = self.env.company
        company_b = self.env["res.company"].create({"name": "Reset Other"})
        settings = self.env["res.config.settings"].create({"company_id": company_b.id})
        IrHttp = self.env["ir.http"]
        original = IrHttp._tweak_resolve_paint_company

        def _paint_a(self_http, user=None, cids_cookie=None):
            return company_a

        IrHttp._tweak_resolve_paint_company = _paint_a.__get__(IrHttp, type(IrHttp))
        try:
            action = settings.action_tweak_reset_colors()
        finally:
            IrHttp._tweak_resolve_paint_company = original
        self.assertFalse(action)
        self.assertEqual(company_b.tweak_primary_light, "#6366F1")
```

- [ ] **Step 2: Run tests to verify behavior**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL if `execute()` still always reloads for non-active company; otherwise PASS.

- [ ] **Step 3: Fix `execute` / reload helper if needed**

Ensure `execute` suppression and reset return values match Task 1 helpers. Do not soft-apply CSS to the live session.

- [ ] **Step 4: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: apply-rule tests PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/res_config_settings.py \
  extra-addons/tweak/tests/test_theme_settings.py
git commit -m "$(cat <<'EOF'
feat(tweak): reload Theme Settings only for active company

Persist-only when editing a non-active Settings company; resets share the rule.
EOF
)"
```

---

### Task 4: Font allowlist woff2 + `@font-face`

**Files:**
- Create: `extra-addons/tweak/static/fonts/<family>/*.woff2` + `LICENSE`
- Create: `extra-addons/tweak/static/src/scss/fonts.scss`
- Modify: `extra-addons/tweak/__manifest__.py`
- Modify: `extra-addons/tweak/tests/test_theme_settings.py`
- Test: `extra-addons/tweak/tests/test_theme_settings.py`

**Interfaces:**
- Consumes: Font allowlist from issue 10 (14 families)
- Produces: Offline woff2 under module; `fonts.scss` registered on `web.assets_backend`; no CDN

- [ ] **Step 1: Write the failing test**

```python
    def test_font_allowlist_files_exist(self):
        import os
        from odoo.modules.module import get_module_path
        root = get_module_path("tweak")
        families = [
            "inter", "roboto", "open_sans", "source_sans_3", "ibm_plex_sans",
            "lato", "nunito_sans", "merriweather", "lora", "source_serif_4",
            "jetbrains_mono", "fira_code", "source_code_pro", "ibm_plex_mono",
        ]
        for family in families:
            folder = os.path.join(root, "static", "fonts", family)
            self.assertTrue(os.path.isdir(folder), f"Missing font folder {family}")
            files = os.listdir(folder)
            self.assertTrue(any(f.endswith(".woff2") for f in files), f"No woff2 in {family}")
            self.assertTrue(
                any(f.upper().startswith("LICENSE") or f.upper().endswith("LICENSE") or "OFL" in f.upper() or "LICENSE" in f.upper() for f in files)
                or any(f.lower() in ("license.txt", "license.md", "ofl.txt", "apache-2.0.txt") for f in files),
                f"Missing license file in {family}",
            )

    def test_fonts_scss_registered(self):
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_backend", {})
        paths = [entry[0] for entry in asset_paths]
        self.assertIn("/tweak/static/src/scss/fonts.scss", paths)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — font folders missing.

- [ ] **Step 3: Vendor fonts + SCSS**

Create directories and download latin woff2 + licenses from fontsource (jsDelivr). Run from repo root:

```bash
FONTS_ROOT=extra-addons/tweak/static/fonts
mkdir -p \
  "$FONTS_ROOT/inter" "$FONTS_ROOT/roboto" "$FONTS_ROOT/open_sans" \
  "$FONTS_ROOT/source_sans_3" "$FONTS_ROOT/ibm_plex_sans" "$FONTS_ROOT/lato" \
  "$FONTS_ROOT/nunito_sans" "$FONTS_ROOT/merriweather" "$FONTS_ROOT/lora" \
  "$FONTS_ROOT/source_serif_4" "$FONTS_ROOT/jetbrains_mono" "$FONTS_ROOT/fira_code" \
  "$FONTS_ROOT/source_code_pro" "$FONTS_ROOT/ibm_plex_mono"

# Helper: fetch one latin-400 woff2 + OFL from fontsource packages on jsDelivr
fetch_font () {
  local key="$1" pkg="$2" license_url="$3"
  curl -fsSL "https://cdn.jsdelivr.net/fontsource/fonts/${pkg}@5.0.0/latin-400-normal.woff2" \
    -o "$FONTS_ROOT/${key}/${key}-latin-400-normal.woff2"
  curl -fsSL "$license_url" -o "$FONTS_ROOT/${key}/LICENSE.txt"
}

fetch_font inter inter "https://cdn.jsdelivr.net/npm/@fontsource/inter@5.0.0/LICENSE"
fetch_font roboto roboto "https://cdn.jsdelivr.net/npm/@fontsource/roboto@5.0.0/LICENSE"
fetch_font open_sans open-sans "https://cdn.jsdelivr.net/npm/@fontsource/open-sans@5.0.0/LICENSE"
fetch_font source_sans_3 source-sans-3 "https://cdn.jsdelivr.net/npm/@fontsource/source-sans-3@5.0.0/LICENSE"
fetch_font ibm_plex_sans ibm-plex-sans "https://cdn.jsdelivr.net/npm/@fontsource/ibm-plex-sans@5.0.0/LICENSE"
fetch_font lato lato "https://cdn.jsdelivr.net/npm/@fontsource/lato@5.0.0/LICENSE"
fetch_font nunito_sans nunito-sans "https://cdn.jsdelivr.net/npm/@fontsource/nunito-sans@5.0.0/LICENSE"
fetch_font merriweather merriweather "https://cdn.jsdelivr.net/npm/@fontsource/merriweather@5.0.0/LICENSE"
fetch_font lora lora "https://cdn.jsdelivr.net/npm/@fontsource/lora@5.0.0/LICENSE"
fetch_font source_serif_4 source-serif-4 "https://cdn.jsdelivr.net/npm/@fontsource/source-serif-4@5.0.0/LICENSE"
fetch_font jetbrains_mono jetbrains-mono "https://cdn.jsdelivr.net/npm/@fontsource/jetbrains-mono@5.0.0/LICENSE"
fetch_font fira_code fira-code "https://cdn.jsdelivr.net/npm/@fontsource/fira-code@5.0.0/LICENSE"
fetch_font source_code_pro source-code-pro "https://cdn.jsdelivr.net/npm/@fontsource/source-code-pro@5.0.0/LICENSE"
fetch_font ibm_plex_mono ibm-plex-mono "https://cdn.jsdelivr.net/npm/@fontsource/ibm-plex-mono@5.0.0/LICENSE"
```

If a package version path 404s, bump `@5.0.0` to the latest 5.x still on jsDelivr — keep **one latin-400 woff2 + LICENSE.txt per family**. Prefer SIL OFL / Apache-2.0 upstream text as shipped by fontsource.

Create `extra-addons/tweak/static/src/scss/fonts.scss`:

```scss
@font-face {
  font-family: "Inter";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/inter/inter-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Roboto";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/roboto/roboto-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Open Sans";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/open_sans/open_sans-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Source Sans 3";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/source_sans_3/source_sans_3-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "IBM Plex Sans";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/ibm_plex_sans/ibm_plex_sans-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Lato";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/lato/lato-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Nunito Sans";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/nunito_sans/nunito_sans-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Merriweather";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/merriweather/merriweather-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Lora";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/lora/lora-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Source Serif 4";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/source_serif_4/source_serif_4-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "JetBrains Mono";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/jetbrains_mono/jetbrains_mono-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Fira Code";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/fira_code/fira_code-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "Source Code Pro";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/source_code_pro/source_code_pro-latin-400-normal.woff2") format("woff2");
}
@font-face {
  font-family: "IBM Plex Mono";
  font-style: normal;
  font-weight: 400;
  font-display: swap;
  src: url("/tweak/static/fonts/ibm_plex_mono/ibm_plex_mono-latin-400-normal.woff2") format("woff2");
}
```

Register in manifest `web.assets_backend`:

```python
            "tweak/static/src/scss/fonts.scss",
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: font file + SCSS registration tests PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/static/fonts \
  extra-addons/tweak/static/src/scss/fonts.scss \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_theme_settings.py
git commit -m "$(cat <<'EOF'
feat(tweak): vendor Font allowlist woff2 assets

Bundle 14 offline families with licenses and @font-face registration.
EOF
)"
```

---

### Task 5: User-menu link to Theme Settings + close ticket

**Files:**
- Create: `extra-addons/tweak/static/src/webclient/theme_settings/theme_settings_menu.js`
- Modify: `extra-addons/tweak/__manifest__.py`
- Modify: `.scratch/odoo-backend-theme/tickets/04-theme-settings-editor-save-apply.md`
- Test: manual smoke + existing suite

**Interfaces:**
- Consumes: settings action `base_setup.action_general_configuration` (or `base.action_*`); app name `tweak_backend_theme`
- Produces: `user_menuitems` entry `tweak_theme_settings` opening Settings on Backend Theme (separate from Color scheme toggle)

- [ ] **Step 1: Write the failing structural test**

```python
    def test_theme_settings_menu_asset_registered(self):
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_backend", {})
        paths = [entry[0] for entry in asset_paths]
        self.assertIn(
            "/tweak/static/src/webclient/theme_settings/theme_settings_menu.js",
            paths,
        )
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — JS missing from bundle.

- [ ] **Step 3: Write minimal implementation**

Create `extra-addons/tweak/static/src/webclient/theme_settings/theme_settings_menu.js`:

```javascript
/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";

function tweakThemeSettingsItem(env) {
    return {
        type: "item",
        id: "tweak_theme_settings",
        description: _t("Theme Settings"),
        sequence: 45,
        callback: () => {
            // Opens General Settings; admin selects the Backend Theme app tab.
            // Separate from the Color scheme user-menu toggle (ticket 03).
            env.services.action.doAction("base_setup.action_general_configuration");
        },
    };
}

registry.category("user_menuitems").add("tweak_theme_settings", tweakThemeSettingsItem);
```

Register the JS in `web.assets_backend` next to the color-scheme menu item.

- [ ] **Step 4: Run full suite + mark ticket done**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: all Theme Settings tests PASS.

Update ticket 04 status to `done`, check acceptance boxes, comment pointing at this plan.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/static/src/webclient/theme_settings/theme_settings_menu.js \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_theme_settings.py \
  .scratch/odoo-backend-theme/tickets/04-theme-settings-editor-save-apply.md
git commit -m "$(cat <<'EOF'
feat(tweak): user-menu link into Theme Settings

Close ticket 04 — Backend Theme editor, resets, fonts, and apply rule.
EOF
)"
```

---

## Out of scope (do not do in this plan)

- Theme Settings Preview OWL widget / sticky rail (ticket 08)
- Color scheme or Apps Sidebar mode on Theme Settings (forbidden)
- Soft-apply drafts to live session
- Login branding (ticket 05)

## Self-review notes

- Ticket 04 acceptance maps to Tasks 1–5.
- No User Shell Prefs on the form (asserted).
- Save/Reset reload iff Settings company == active.
- Font allowlist concrete fetch commands + `@font-face` paths.
- No TBD / “similar to task N”.
