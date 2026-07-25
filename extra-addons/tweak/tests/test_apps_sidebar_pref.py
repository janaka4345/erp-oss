import json
from uuid import uuid4

from odoo.tests import HttpCase, tagged, new_test_user


@tagged("post_install", "-at_install")
class TestTweakAppsSidebarPref(HttpCase):
    def test_default_apps_sidebar_mode_is_expanded(self):
        user = self.env["res.users"].create(
            {
                "name": "Sidebar Pref User",
                "login": "tweak_sidebar_pref@example.com",
                "password": "tweak_sidebar_pref",
            }
        )
        self.assertEqual(user.tweak_apps_sidebar_mode, "expanded")

    def test_user_can_persist_collapsed_and_hidden(self):
        user = self.env.user
        user.tweak_apps_sidebar_mode = "collapsed"
        self.assertEqual(user.tweak_apps_sidebar_mode, "collapsed")
        user.tweak_apps_sidebar_mode = "hidden"
        self.assertEqual(user.tweak_apps_sidebar_mode, "hidden")
        user.tweak_apps_sidebar_mode = "expanded"
        self.assertEqual(user.tweak_apps_sidebar_mode, "expanded")

    def test_non_admin_can_write_own_apps_sidebar_mode(self):
        """Preferences self-edit must work without sudo (SELF_* fields)."""
        user = new_test_user(
            self.env,
            "sidebar_self_write",
            password="sidebar",
            groups="base.group_user",
        )
        self.assertIn("tweak_apps_sidebar_mode", user.SELF_WRITEABLE_FIELDS)
        self.assertIn("tweak_apps_sidebar_mode", user.SELF_READABLE_FIELDS)
        user.with_user(user).write({"tweak_apps_sidebar_mode": "collapsed"})
        self.assertEqual(user.tweak_apps_sidebar_mode, "collapsed")
        user.with_user(user).write({"tweak_apps_sidebar_mode": "hidden"})
        self.assertEqual(user.tweak_apps_sidebar_mode, "hidden")
        user.with_user(user).write({"tweak_apps_sidebar_mode": "expanded"})
        self.assertEqual(user.tweak_apps_sidebar_mode, "expanded")

    def test_session_info_exposes_apps_sidebar_mode(self):
        # Brief used TransactionCase + session_info(); Odoo 19 needs a bound
        # HTTP request — hit get_session_info like brand-token coverage.
        admin = self.env.ref("base.user_admin")
        admin.tweak_apps_sidebar_mode = "collapsed"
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
        self.assertEqual(info.get("tweak_apps_sidebar_mode"), "collapsed")

    def test_no_company_wide_sidebar_default_field(self):
        """Apps Sidebar mode is User Shell Pref only — not Company Theme."""
        Company = self.env["res.company"]
        self.assertFalse(
            hasattr(Company, "tweak_apps_sidebar_mode"),
            "Do not add company-wide Apps Sidebar mode",
        )

    def test_apps_sidebar_assets_registered(self):
        # Manifest assets are not persisted as ir.asset rows in Odoo 19;
        # resolve the live bundle path list instead (paths use a leading /).
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_backend", {})
        paths = [entry[0] for entry in asset_paths]
        for path in (
            "/tweak/static/src/webclient/apps_sidebar/apps_sidebar.js",
            "/tweak/static/src/webclient/apps_sidebar/webclient.js",
        ):
            self.assertIn(path, paths, f"Expected {path} on web.assets_backend")

    def test_apps_sidebar_js_reattaches_shell_on_ui_resize(self):
        """Source lock: md cross re-applies shell classes via ui.bus resize.

        Full DOM assert needs a JS tour/QUnit; this guards the wiring so
        setup/_persistMode alone cannot regress the isSmall shell refresh.
        """
        from odoo.modules.module import get_module_path
        import os

        js_path = os.path.join(
            get_module_path("tweak"),
            "static/src/webclient/apps_sidebar/apps_sidebar.js",
        )
        with open(js_path, encoding="utf-8") as handle:
            source = handle.read()
        self.assertIn('useBus(this.ui.bus, "resize"', source)
        self.assertIn("this._applyShellClasses()", source)
        self.assertIn("wasSmall", source)
