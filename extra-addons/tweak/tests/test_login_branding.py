import base64
import contextlib
from unittest.mock import Mock

import odoo.http
from odoo.tests import HttpCase, tagged


@contextlib.contextmanager
def _push_mock_request(env):
    """Minimal request stack push so QWeb can evaluate `request` in web.layout."""
    request = Mock(
        env=env,
        db=env.registry.db_name,
        csrf_token=lambda *a, **k: "csrf",
        session=Mock(debug=""),
    )
    odoo.http._request_stack.push(request)
    try:
        yield request
    finally:
        odoo.http._request_stack.pop()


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

    def test_login_brand_scss_registered_on_frontend_assets(self):
        # Manifest assets are not persisted as ir.asset rows in Odoo 19;
        # resolve the live bundle path list instead (paths use a leading /).
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_frontend", {})
        paths = [entry[0] for entry in asset_paths]
        self.assertIn(
            "/tweak/static/src/login/login_brand.scss",
            paths,
            "Expected login_brand.scss on web.assets_frontend",
        )

    def test_login_favicon_uses_company_binary_when_set(self):
        company = self.env.company
        # Minimal PNG 1x1
        png = base64.b64encode(
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
            b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        company.write({"tweak_favicon": png})
        response = self.url_open("/web/login")
        self.assertEqual(response.status_code, 200)
        html = response.text
        favicon_url = f"/web/image/res.company/{company.id}/tweak_favicon"
        self.assertIn(favicon_url, html)
        self.assertIn('rel="shortcut icon"', html)

        favicon_response = self.url_open(favicon_url)
        self.assertEqual(favicon_response.status_code, 200)
        content_type = favicon_response.headers.get("Content-Type", "")
        self.assertTrue(
            content_type.startswith("image/") or favicon_response.content.startswith(b"\x89PNG"),
            f"Expected image response, got Content-Type={content_type!r} "
            f"body_prefix={favicon_response.content[:8]!r}",
        )

    def test_preset_x_icon_preserved_when_tweak_favicon_set(self):
        company = self.env.company
        png = base64.b64encode(
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
            b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        company.write({"tweak_favicon": png})
        preset = "/custom/preset-favicon.ico"
        with _push_mock_request(self.env):
            html = self.env["ir.qweb"]._render(
                "web.layout",
                {
                    "x_icon": preset,
                    "title": "t",
                    "head": "",
                },
            )
        html = str(html)
        self.assertIn(preset, html)
        self.assertNotIn(
            f"/web/image/res.company/{company.id}/tweak_favicon",
            html,
        )

    def test_login_branding_updates_on_next_full_load(self):
        company = self.env.company
        company.write({
            "tweak_primary_light": "#111111",
            "tweak_background_light": "#222222",
        })
        first = self.url_open("/web/login").text
        self.assertIn("--tweak-login-primary: #111111;", first)
        company.write({
            "tweak_primary_light": "#333333",
            "tweak_background_light": "#444444",
        })
        second = self.url_open("/web/login").text
        self.assertIn("--tweak-login-primary: #333333;", second)
        self.assertIn("--tweak-login-background: #444444;", second)
        self.assertNotIn("--tweak-login-primary: #111111;", second)
