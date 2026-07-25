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

    def test_null_token_fields_fall_back_to_corporate_modern(self):
        """Pre-existing companies keep NULL Char columns after -i/-u; paint must not use black/white."""
        company = self.env["res.company"].create({"name": "Null Token Co"})
        company.write({
            "tweak_primary_light": False,
            "tweak_primary_dark": False,
            "tweak_brand_light": False,
            "tweak_brand_dark": False,
            "tweak_destructive_light": False,
            "tweak_destructive_dark": False,
            "tweak_background_light": False,
            "tweak_background_dark": False,
            "tweak_surface_light": False,
            "tweak_surface_dark": False,
            "tweak_foreground_light": False,
            "tweak_foreground_dark": False,
            "tweak_sidebar_light": False,
            "tweak_sidebar_dark": False,
        })
        token_map = company._tweak_brand_token_map()
        self.assertEqual(token_map["primary"]["light"], "#6366F1")
        self.assertEqual(token_map["primary"]["dark"], "#818CF8")
        self.assertEqual(token_map["brand"]["light"], "#6366F1")
        self.assertEqual(token_map["surface"]["light"], "#FFFFFF")
        css = company._tweak_root_css(scheme="light")
        self.assertIn("--tweak-primary-light: #6366F1;", css)
        self.assertIn("--tweak-primary-dark: #818CF8;", css)
        self.assertNotIn("--tweak-primary-light: #000000;", css)
        self.assertNotIn("--tweak-primary-dark: #FFFFFF;", css)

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

    def test_tokens_scss_registered_on_backend_assets(self):
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_backend", {})
        paths = [entry[0] for entry in asset_paths]
        self.assertIn(
            "/tweak/static/src/scss/tokens.scss",
            paths,
            "Expected layer-2 tokens.scss on web.assets_backend",
        )

    def test_still_no_muk_style_color_replace(self):
        replaces = self.env["ir.asset"].search(
            [
                ("directive", "=", "replace"),
                "|",
                ("path", "ilike", "tweak%"),
                ("target", "ilike", "tweak%"),
            ]
        )
        self.assertFalse(replaces)


@tagged("post_install", "-at_install")
class TestTweakPaintCompanyResolve(TransactionCase):
    def test_resolve_paint_company_from_cids_intersection(self):
        company_a = self.env["res.company"].create({"name": "A Paint"})
        company_b = self.env["res.company"].create({
            "name": "B Paint",
            "tweak_primary_light": "#ABCDEF",
        })
        user = new_test_user(
            self.env,
            "paint_user",
            password="paint",
            company_id=company_a.id,
            company_ids=[Command.set([company_a.id, company_b.id])],
        )
        IrHttp = self.env["ir.http"].with_user(user)
        # Simulate cookie ids via method kwargs helper (implementation accepts
        # optional cids_cookie for unit tests without a full HTTP request).
        paint = IrHttp._tweak_resolve_paint_company(
            user=user, cids_cookie=f"{company_b.id}-{company_a.id}"
        )
        self.assertEqual(paint, company_b)

    def test_resolve_falls_back_to_user_company_when_cids_invalid(self):
        company_a = self.env["res.company"].create({"name": "A Fallback"})
        company_other = self.env["res.company"].create({"name": "Other"})
        user = new_test_user(
            self.env,
            "paint_fallback",
            password="paint",
            company_id=company_a.id,
            company_ids=[Command.set([company_a.id])],
        )
        IrHttp = self.env["ir.http"]
        paint = IrHttp._tweak_resolve_paint_company(
            user=user, cids_cookie=str(company_other.id)
        )
        self.assertEqual(paint, company_a)


@tagged("post_install", "-at_install")
class TestTweakBrandTokenBootstrap(HttpCase):
    def test_webclient_bootstrap_contains_active_company_tokens(self):
        company = self.env.company
        company.write({"tweak_primary_light": "#123456"})
        self.authenticate("admin", "admin")
        self.opener.cookies.set("cids", str(company.id))
        response = self.url_open("/odoo")
        self.assertEqual(response.status_code, 200)
        html = response.text
        self.assertIn('id="tweak_brand_tokens"', html)
        self.assertIn("--tweak-primary-light: #123456;", html)
        self.assertIn("--tweak-primary: var(--tweak-primary-light);", html)

    def test_non_active_company_field_change_does_not_paint(self):
        company_a = self.env["res.company"].create({
            "name": "Active Paint Co",
            "tweak_primary_light": "#AAAAAA",
        })
        company_b = self.env["res.company"].create({
            "name": "Other Paint Co",
            "tweak_primary_light": "#BBBBBB",
        })
        user = new_test_user(
            self.env,
            "multi_paint",
            password="paint",
            company_id=company_a.id,
            company_ids=[Command.set([company_a.id, company_b.id])],
        )
        self.authenticate("multi_paint", "paint")
        self.opener.cookies.set("cids", str(company_a.id))
        response = self.url_open("/odoo")
        html = response.text
        self.assertIn("--tweak-primary-light: #AAAAAA;", html)
        self.assertNotIn("--tweak-primary-light: #BBBBBB;", html)

    def test_session_info_includes_brand_token_hexes(self):
        company = self.env.company
        company.write({
            "tweak_primary_light": "#101010",
            "tweak_primary_dark": "#F0F0F0",
        })
        self.authenticate("admin", "admin")
        payload = json.dumps({"jsonrpc": "2.0", "method": "call", "id": str(uuid4()), "params": {}})
        headers = {"Content-Type": "application/json"}
        response = self.url_open(
            "/web/session/get_session_info", data=payload, headers=headers
        )
        self.assertEqual(response.status_code, 200)
        result = response.json()["result"]
        allowed = result["user_companies"]["allowed_companies"]
        entry = allowed[str(company.id)]
        self.assertIn("tweak_brand_tokens", entry)
        self.assertEqual(entry["tweak_brand_tokens"]["primary"]["light"], "#101010")
        self.assertEqual(entry["tweak_brand_tokens"]["primary"]["dark"], "#F0F0F0")
        for key in (
            "primary", "brand", "destructive", "background",
            "surface", "foreground", "sidebar",
        ):
            self.assertIn("light", entry["tweak_brand_tokens"][key])
            self.assertIn("dark", entry["tweak_brand_tokens"][key])
