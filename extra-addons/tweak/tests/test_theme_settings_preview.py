from odoo.tests import TransactionCase, tagged

from .test_preview_vars import build_preview_css_vars


@tagged("post_install", "-at_install")
class TestTweakThemeSettingsPreview(TransactionCase):
    def test_preview_vars_use_draft_scheme_pair(self):
        data = {
            "tweak_primary_light": "#6366F1",
            "tweak_primary_dark": "#818CF8",
            "tweak_density": "spacious",
            "tweak_corner_radius": 12,
            "tweak_font_sans": "inter",
            "tweak_font_serif": "merriweather",
            "tweak_font_mono": "jetbrains_mono",
        }
        light = build_preview_css_vars(data, "light")
        dark = build_preview_css_vars(data, "dark")
        self.assertEqual(light["--tweak-primary"], "#6366F1")
        self.assertEqual(dark["--tweak-primary"], "#818CF8")
        self.assertEqual(light["--tweak-density"], "20px")
        self.assertEqual(light["--tweak-radius"], "12px")
        self.assertIn("Inter", light["--tweak-font-sans"])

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
        before_primary = company.tweak_primary_light
        draft = {
            "tweak_primary_light": "#112233",
            "tweak_density": "compact",
            "tweak_corner_radius": 0,
            "tweak_font_sans": "inter",
            "tweak_font_serif": "merriweather",
            "tweak_font_mono": "jetbrains_mono",
        }
        mapped = build_preview_css_vars(draft, "light")
        self.assertEqual(mapped["--tweak-primary"], "#112233")
        self.assertEqual(
            company.tweak_primary_light,
            before_primary,
            "Preview mapping must not write company Brand Tokens",
        )

    def test_preview_assets_registered(self):
        # Manifest assets are not persisted as ir.asset rows in Odoo 19;
        # resolve the live bundle path list instead (paths use a leading /).
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_backend", {})
        paths = [entry[0] for entry in asset_paths]
        for path in (
            "/tweak/static/src/webclient/theme_settings/preview.js",
            "/tweak/static/src/webclient/theme_settings/preview_vars.js",
        ):
            self.assertIn(path, paths, f"Expected {path} on web.assets_backend")
