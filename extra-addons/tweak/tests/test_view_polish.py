import os

from odoo.modules.module import get_module_path
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestTweakViewPolish(TransactionCase):
    def test_curated_view_scss_registered(self):
        # Manifest assets are not persisted as ir.asset rows in Odoo 19;
        # resolve the live bundle path list instead (paths use a leading /).
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_backend", {})
        paths = [entry[0] for entry in asset_paths]
        self.assertIn(
            "/tweak/static/src/views/tweak_views.scss",
            paths,
            "Expected tweak_views.scss on web.assets_backend",
        )

    def test_no_deep_chart_view_scss_leaves(self):
        """Ticket 09 must not add deep calendar/graph/pivot/gantt restyles."""
        module_path = get_module_path("tweak")
        views_dir = os.path.join(module_path, "static", "src", "views")
        forbidden_substrings = ("calendar", "graph", "pivot", "gantt")
        if not os.path.isdir(views_dir):
            self.fail("static/src/views must exist for curated Soft SaaS continuity")
        offenders = []
        for root, _dirs, files in os.walk(views_dir):
            for name in files:
                lower = name.lower()
                if any(s in lower for s in forbidden_substrings):
                    offenders.append(os.path.join(root, name))
        self.assertFalse(
            offenders,
            f"Do not add deep chart view SCSS leaves in v1: {offenders}",
        )
