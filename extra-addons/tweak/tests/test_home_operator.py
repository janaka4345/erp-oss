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

    def test_mobile_sidebar_mounts_operator_console(self):
        """isSmall AppsMenu.Sidebar inherit must mount HomeAppsMenuContent (not class-only)."""
        import os

        from odoo.modules.module import get_module_path

        path = os.path.join(
            get_module_path("tweak"),
            "static/src/webclient/home/navbar.xml",
        )
        self.assertTrue(os.path.isfile(path), "navbar.xml missing from tweak home assets")
        with open(path, encoding="utf-8") as handle:
            xml = handle.read()
        self.assertIn(
            't-inherit="web.NavBar.AppsMenu.Sidebar"',
            xml,
            "Mobile seam must inherit web.NavBar.AppsMenu.Sidebar",
        )
        sidebar = xml.split('t-inherit="web.NavBar.AppsMenu.Sidebar"', 1)[1]
        self.assertIn(
            "HomeAppsMenuContent",
            sidebar,
            "Sidebar inherit must mount HomeAppsMenuContent",
        )
        self.assertIn("o_tweak_home_mobile", sidebar)
        self.assertIn(
            'onClose.bind="_closeAppMenuSidebar"',
            sidebar,
            "Mobile console must wire onClose to NavBar._closeAppMenuSidebar",
        )
        self.assertNotIn(
            "o_tweak_home_mobile_apps",
            xml,
            "Dead class-only mobile hook must not remain",
        )

    def test_mobile_explicit_close_control(self):
        """Brand-bar × must call onClose so mobile is not swipe/select-only."""
        import os

        from odoo.modules.module import get_module_path

        base = get_module_path("tweak")
        xml_path = os.path.join(
            base, "static/src/webclient/home/home_apps_menu.xml"
        )
        js_path = os.path.join(
            base, "static/src/webclient/home/home_apps_menu.js"
        )
        with open(xml_path, encoding="utf-8") as handle:
            xml = handle.read()
        with open(js_path, encoding="utf-8") as handle:
            js = handle.read()
        self.assertIn(
            "o_tweak_home_close",
            xml,
            "Content template must expose Brand-bar close control",
        )
        self.assertIn(
            't-if="props.onClose"',
            xml,
            "Close control is mobile-only (onClose prop from Sidebar)",
        )
        self.assertIn(
            't-on-click.stop="onCloseClick"',
            xml,
            "Close button must invoke onCloseClick",
        )
        self.assertIn(
            "onCloseClick()",
            js,
            "HomeAppsMenuContent must define onCloseClick → props.onClose",
        )
        self.assertIn(
            'ev.key === "Escape"',
            js,
            "Mobile Content must dismiss on Escape via onClose",
        )

    def test_mobile_systray_does_not_cover_home_close(self):
        """Below md, systray must not sit above Brand-bar × (desktop elevation stays)."""
        import os

        from odoo.modules.module import get_module_path

        path = os.path.join(
            get_module_path("tweak"),
            "static/src/webclient/home/home.scss",
        )
        with open(path, encoding="utf-8") as handle:
            scss = handle.read()
        self.assertIn(
            "media-breakpoint-down(md)",
            scss,
            "Home SCSS must special-case isSmall / below-md systray stacking",
        )
        # Desktop elevation retained
        self.assertIn(
            "body.o_tweak_home_open .o_main_navbar .o_menu_systray",
            scss,
        )
        self.assertIn("z-index: 2100", scss)
        # Mobile undoes elevation so × remains reachable
        mobile_block = scss.split("media-breakpoint-down(md)", 1)[1]
        self.assertIn(
            "z-index: auto",
            mobile_block,
            "Below md, systray z-index must reset so console/× wins",
        )

    def test_home_operator_console_desktop_tour(self):
        """Prototype-A desktop checklist (plan Step 7) via browser tour."""
        self.start_tour(
            "/odoo",
            "tweak_home_operator_console_desktop",
            login="admin",
            timeout=120,
        )


@tagged("post_install", "-at_install")
class TestTweakHomeOperatorMobile(HttpCase):
    """isSmall viewport — Operator console on AppsMenu.Sidebar + uncovered ×."""

    browser_size = "390x844"
    touch_enabled = True

    def test_home_operator_console_mobile_tour(self):
        self.start_tour(
            "/odoo",
            "tweak_home_operator_console_mobile",
            login="admin",
            timeout=120,
        )
