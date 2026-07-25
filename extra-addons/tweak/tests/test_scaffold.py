from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestTweakScaffold(TransactionCase):
    def test_module_is_installed(self):
        module = self.env["ir.module.module"].search([("name", "=", "tweak")], limit=1)
        self.assertTrue(module, "tweak module record missing — is extra-addons on addons_path?")
        self.assertEqual(module.state, "installed")
        self.assertEqual(module.shortdesc, "Tweak")

    def test_primary_variables_asset_is_registered(self):
        # Manifest assets are not persisted as ir.asset rows in Odoo 19;
        # resolve the live bundle path list instead (paths use a leading /).
        asset_paths = self.env["ir.asset"]._get_asset_paths(
            "web._assets_primary_variables", {}
        )
        paths = [entry[0] for entry in asset_paths]
        tweak_path = "/tweak/static/src/scss/primary_variables.scss"
        stock_path = "/web/static/src/scss/primary_variables.scss"
        self.assertIn(
            tweak_path,
            paths,
            "Expected tweak primary_variables.scss on web._assets_primary_variables",
        )
        self.assertIn(stock_path, paths)
        self.assertLess(
            paths.index(tweak_path),
            paths.index(stock_path),
            "Tweak primary_variables must load before stock primary_variables",
        )

    def test_no_muk_style_color_replace_attachments(self):
        """Ticket 01 must not introduce MuK-style color SCSS replaces.

        Also covers the automated half of “uninstall leaves no broken Tweak asset
        hooks”: Tweak never registers replace-directive ir.asset rows. Full
        uninstall cleanup cannot be asserted in TransactionCase — Odoo 19 raises
        RuntimeError (“Module operations inside tests are not transactional”)
        from button_immediate_uninstall. Manual check: Apps → Tweak → Uninstall,
        then confirm no tweak/% ir.asset leftovers and that
        web._assets_primary_variables no longer lists
        /tweak/static/src/scss/primary_variables.scss.
        """
        replaces = self.env["ir.asset"].search(
            [
                ("directive", "=", "replace"),
                "|",
                ("path", "ilike", "tweak%"),
                ("target", "ilike", "tweak%"),
            ]
        )
        self.assertFalse(
            replaces,
            "Tweak must not use ir.asset replace for Brand Token colors",
        )
