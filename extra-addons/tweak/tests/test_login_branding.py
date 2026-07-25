import base64

from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestTweakLoginBranding(HttpCase):
    def test_login_page_contains_logo_route_and_login_css_vars(self):
        company = self.env.company
        company.write({
            "tweak_primary_light": "#AABBCC",
            "tweak_background_light": "#DDEEFF",
        })
        response = self.url_open("/web/login")
        self.assertEqual(response.status_code, 200)
        html = response.text
        self.assertIn("/web/binary/company_logo", html)
        self.assertIn('id="tweak_login_brand"', html)
        self.assertIn("--tweak-login-primary: #AABBCC;", html)
        self.assertIn("--tweak-login-background: #DDEEFF;", html)
        self.assertIn("o_tweak_login", html)
        # Stock login form preserved (light-touch)
        self.assertIn("oe_login_form", html)
        self.assertIn('name="login"', html)
