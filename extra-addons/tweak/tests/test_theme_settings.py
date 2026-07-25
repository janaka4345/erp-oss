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
