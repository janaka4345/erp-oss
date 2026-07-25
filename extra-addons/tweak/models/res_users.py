from odoo import fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    tweak_color_scheme = fields.Selection(
        [
            ("light", "Light"),
            ("dark", "Dark"),
        ],
        string="Color scheme",
        default="light",
        required=True,
    )

    tweak_apps_sidebar_mode = fields.Selection(
        selection=[
            ("expanded", "Expanded"),
            ("collapsed", "Collapsed"),
            ("hidden", "Hidden"),
        ],
        string="Apps Sidebar",
        default="expanded",
        required=True,
    )

    @property
    def SELF_READABLE_FIELDS(self):
        return super().SELF_READABLE_FIELDS + [
            "tweak_color_scheme",
            "tweak_apps_sidebar_mode",
        ]

    @property
    def SELF_WRITEABLE_FIELDS(self):
        return super().SELF_WRITEABLE_FIELDS + [
            "tweak_color_scheme",
            "tweak_apps_sidebar_mode",
        ]

    def action_tweak_set_color_scheme(self, scheme):
        """Write Color scheme User Shell Pref and request full webclient reload."""
        self.ensure_one()
        if scheme not in ("light", "dark"):
            scheme = "light"
        self.sudo().write({"tweak_color_scheme": scheme})
        return {
            "type": "ir.actions.client",
            "tag": "reload",
            "params": {
                "tweak_color_scheme": scheme,
            },
        }
