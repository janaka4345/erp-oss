from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestTweakScaffold(TransactionCase):
    def test_module_is_installed(self):
        module = self.env["ir.module.module"].search([("name", "=", "tweak")], limit=1)
        self.assertTrue(module, "tweak module record missing — is extra-addons on addons_path?")
        self.assertEqual(module.state, "installed")
        self.assertEqual(module.shortdesc, "Tweak")
