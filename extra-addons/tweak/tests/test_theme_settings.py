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


@tagged("post_install", "-at_install")
class TestTweakThemeSettingsResets(TransactionCase):
    def setUp(self):
        super().setUp()
        self.company = self.env.company
        png = b"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"
        self.company.write({
            "tweak_primary_light": "#000001",
            "tweak_primary_dark": "#000002",
            "tweak_brand_light": "#000003",
            "tweak_brand_dark": "#000004",
            "tweak_destructive_light": "#000005",
            "tweak_destructive_dark": "#000006",
            "tweak_background_light": "#000007",
            "tweak_background_dark": "#000008",
            "tweak_surface_light": "#000009",
            "tweak_surface_dark": "#00000A",
            "tweak_foreground_light": "#00000B",
            "tweak_foreground_dark": "#00000C",
            "tweak_sidebar_light": "#00000D",
            "tweak_sidebar_dark": "#00000E",
            "tweak_font_sans": "roboto",
            "tweak_font_serif": "lora",
            "tweak_font_mono": "fira_code",
            "tweak_density": "spacious",
            "tweak_corner_radius": 20,
            "logo": png,
            "tweak_favicon": png,
            "tweak_home_background": png,
        })
        self.settings = self.env["res.config.settings"].create({
            "company_id": self.company.id,
        })

    def test_reset_colors_restores_corporate_modern_pairs(self):
        self.settings.action_tweak_reset_colors()
        self.assertEqual(self.company.tweak_primary_light, "#6366F1")
        self.assertEqual(self.company.tweak_primary_dark, "#818CF8")
        self.assertEqual(self.company.tweak_brand_light, "#6366F1")
        self.assertEqual(self.company.tweak_brand_dark, "#818CF8")
        self.assertEqual(self.company.tweak_destructive_light, "#EF4444")
        self.assertEqual(self.company.tweak_destructive_dark, "#EF4444")
        self.assertEqual(self.company.tweak_background_light, "#F8FAFC")
        self.assertEqual(self.company.tweak_background_dark, "#0F172A")
        self.assertEqual(self.company.tweak_surface_light, "#FFFFFF")
        self.assertEqual(self.company.tweak_surface_dark, "#1E293B")
        self.assertEqual(self.company.tweak_foreground_light, "#1E293B")
        self.assertEqual(self.company.tweak_foreground_dark, "#E2E8F0")
        self.assertEqual(self.company.tweak_sidebar_light, "#F3F4F6")
        self.assertEqual(self.company.tweak_sidebar_dark, "#1E293B")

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


@tagged("post_install", "-at_install")
class TestTweakThemeSettingsApplyRule(TransactionCase):
    def test_execute_reloads_when_settings_company_is_active(self):
        company = self.env.company
        settings = self.env["res.config.settings"].create({
            "company_id": company.id,
            "tweak_primary_light": "#ABCDEF",
        })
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
        user = self.env.user
        user.write({"company_ids": [Command.link(company_b.id)]})
        settings = self.env["res.config.settings"].create({
            "company_id": company_b.id,
            "tweak_primary_light": "#020202",
        })
        # Force paint company == A (recordset patch does not stick across env lookups)
        IrHttpModel = type(self.env["ir.http"])
        original = IrHttpModel._tweak_resolve_paint_company

        def _paint_a(self_http, user=None, cids_cookie=None):
            return company_a

        IrHttpModel._tweak_resolve_paint_company = _paint_a
        try:
            action = settings.execute()
        finally:
            IrHttpModel._tweak_resolve_paint_company = original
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
        IrHttpModel = type(self.env["ir.http"])
        original = IrHttpModel._tweak_resolve_paint_company

        def _paint_a(self_http, user=None, cids_cookie=None):
            return company_a

        IrHttpModel._tweak_resolve_paint_company = _paint_a
        try:
            action = settings.action_tweak_reset_colors()
        finally:
            IrHttpModel._tweak_resolve_paint_company = original
        self.assertFalse(action)
        self.assertEqual(company_b.tweak_primary_light, "#6366F1")


@tagged("post_install", "-at_install")
class TestTweakFontAllowlist(TransactionCase):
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

    def test_theme_settings_menu_asset_registered(self):
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_backend", {})
        paths = [entry[0] for entry in asset_paths]
        self.assertIn(
            "/tweak/static/src/webclient/theme_settings/theme_settings_menu.js",
            paths,
        )
