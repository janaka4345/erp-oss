import base64
import json
from uuid import uuid4

from odoo.tests import HttpCase, tagged

# 1x1 PNG
_PNG = base64.b64encode(
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01"
    b"\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0c"
    b"IDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00"
    b"\x00IEND\xaeB`\x82"
)


@tagged("post_install", "-at_install")
class TestTweakHomeOperator(HttpCase):
    def test_session_info_home_background_flag(self):
        # Brief used TransactionCase + session_info(); Odoo 19 needs a bound
        # HTTP request — hit get_session_info like Apps Sidebar / brand-token coverage.
        company = self.env.company
        company.tweak_home_background = _PNG
        self.authenticate("admin", "admin")
        payload = json.dumps(
            {"jsonrpc": "2.0", "method": "call", "id": str(uuid4()), "params": {}}
        )
        headers = {"Content-Type": "application/json"}
        response = self.url_open(
            "/web/session/get_session_info", data=payload, headers=headers
        )
        self.assertEqual(response.status_code, 200)
        info = response.json()["result"]
        allowed = info["user_companies"]["allowed_companies"][str(company.id)]
        self.assertTrue(allowed.get("has_tweak_home_background"))

    def test_home_assets_registered(self):
        # Manifest assets are not persisted as ir.asset rows in Odoo 19;
        # resolve the live bundle path list instead (paths use a leading /).
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_backend", {})
        paths = [entry[0] for entry in asset_paths]
        for path in (
            "/tweak/static/src/webclient/home/home_apps_menu.js",
            "/tweak/static/src/webclient/home/navbar.js",
        ):
            self.assertIn(path, paths, f"Expected {path} on web.assets_backend")

    def test_no_homemenu_config_model(self):
        self.assertNotIn(
            "tweak.homemenu.config",
            self.env,
            "v1 Home order is menu-service only — no homemenu_config",
        )
