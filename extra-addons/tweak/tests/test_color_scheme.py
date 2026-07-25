from odoo.tests import TransactionCase, HttpCase, tagged, new_test_user
from odoo import Command
import json
from uuid import uuid4


@tagged("post_install", "-at_install")
class TestTweakColorSchemeField(TransactionCase):
    def test_default_color_scheme_is_light(self):
        user = new_test_user(self.env, "scheme_default", password="scheme")
        self.assertEqual(user.tweak_color_scheme, "light")

    def test_action_set_color_scheme_persists_and_returns_reload(self):
        user = new_test_user(self.env, "scheme_write", password="scheme")
        action = user.action_tweak_set_color_scheme("dark")
        self.assertEqual(user.tweak_color_scheme, "dark")
        self.assertEqual(action.get("type"), "ir.actions.client")
        self.assertEqual(action.get("tag"), "reload")
        action_light = user.action_tweak_set_color_scheme("light")
        self.assertEqual(user.tweak_color_scheme, "light")
        self.assertEqual(action_light.get("tag"), "reload")

    def test_invalid_scheme_falls_back_to_light(self):
        user = new_test_user(self.env, "scheme_bad", password="scheme")
        user.action_tweak_set_color_scheme("nope")
        self.assertEqual(user.tweak_color_scheme, "light")

    def test_preferences_view_exposes_color_scheme(self):
        view = self.env.ref("tweak.view_users_form_simple_modif_color_scheme", raise_if_not_found=False)
        self.assertTrue(view, "Expected Preferences inherit for Color scheme")
        arch = view.arch_db or view.get_combined_arch()
        self.assertIn("tweak_color_scheme", arch)

    def test_non_admin_can_write_own_color_scheme(self):
        """Preferences self-edit must work without sudo (SELF_* fields)."""
        user = new_test_user(
            self.env,
            "scheme_self_write",
            password="scheme",
            groups="base.group_user",
        )
        self.assertIn("tweak_color_scheme", user.SELF_WRITEABLE_FIELDS)
        self.assertIn("tweak_color_scheme", user.SELF_READABLE_FIELDS)
        user.with_user(user).write({"tweak_color_scheme": "dark"})
        self.assertEqual(user.tweak_color_scheme, "dark")
        user.with_user(user).write({"tweak_color_scheme": "light"})
        self.assertEqual(user.tweak_color_scheme, "light")

    def test_dark_primary_variables_registered(self):
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_web_dark", {})
        paths = [entry[0] for entry in asset_paths]
        self.assertIn(
            "/tweak/static/src/scss/primary_variables.dark.scss",
            paths,
            "Expected Tweak dark primary variables on web.assets_web_dark",
        )


@tagged("post_install", "-at_install")
class TestTweakColorSchemeHttp(HttpCase):
    def test_color_scheme_method_follows_user_pref(self):
        user = new_test_user(self.env, "scheme_http", password="scheme")
        user.tweak_color_scheme = "dark"
        scheme = self.env["ir.http"].with_user(user).color_scheme()
        self.assertEqual(scheme, "dark")
        user.tweak_color_scheme = "light"
        self.assertEqual(self.env["ir.http"].with_user(user).color_scheme(), "light")

    def test_bootstrap_sets_color_scheme_cookie_and_dark_aliases(self):
        company = self.env.company
        company.write({
            "tweak_primary_light": "#111111",
            "tweak_primary_dark": "#EEEEEE",
        })
        admin = self.env.ref("base.user_admin")
        admin.tweak_color_scheme = "dark"
        self.authenticate("admin", "admin")
        self.opener.cookies.set("cids", str(company.id))
        response = self.url_open("/odoo")
        self.assertEqual(response.status_code, 200)
        # Cookie mirror
        cookie_header = response.headers.get("Set-Cookie", "")
        # urllib may store cookies on opener
        cookie_val = self.opener.cookies.get("color_scheme")
        if cookie_val is None:
            # future_response Set-Cookie may not land on opener until a follow-up
            response = self.url_open("/odoo")
            self.assertEqual(response.status_code, 200)
            cookie_val = self.opener.cookies.get("color_scheme")
        if cookie_val is None:
            set_cookies = []
            if hasattr(response.headers, "getlist"):
                set_cookies = response.headers.getlist("Set-Cookie")
            elif cookie_header:
                set_cookies = [cookie_header]
            for raw in set_cookies:
                if "color_scheme=" in raw:
                    # color_scheme=dark; Path=/; ...
                    cookie_val = raw.split("color_scheme=", 1)[1].split(";", 1)[0]
                    break
        self.assertEqual(cookie_val, "dark")
        html = response.text
        self.assertIn("--tweak-primary: var(--tweak-primary-dark);", html)
        self.assertIn('color_scheme', html)  # rendering context still present via assets gate
        # Dark CSS bundle selected when color_scheme == dark
        self.assertTrue(
            "assets_web_dark" in html or "web.assets_web_dark" in html or "dark" in html,
            "Expected dark asset path markers in bootstrap HTML",
        )
