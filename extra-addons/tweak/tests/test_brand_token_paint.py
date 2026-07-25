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
