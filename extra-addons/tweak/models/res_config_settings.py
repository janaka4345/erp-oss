from odoo import api, fields, models
from odoo.http import request

CORPORATE_MODERN_COLORS = {
    "tweak_primary_light": "#6366F1",
    "tweak_primary_dark": "#818CF8",
    "tweak_brand_light": "#6366F1",
    "tweak_brand_dark": "#818CF8",
    "tweak_destructive_light": "#EF4444",
    "tweak_destructive_dark": "#EF4444",
    "tweak_background_light": "#F8FAFC",
    "tweak_background_dark": "#0F172A",
    "tweak_surface_light": "#FFFFFF",
    "tweak_surface_dark": "#1E293B",
    "tweak_foreground_light": "#1E293B",
    "tweak_foreground_dark": "#E2E8F0",
    "tweak_sidebar_light": "#F3F4F6",
    "tweak_sidebar_dark": "#1E293B",
}

CORPORATE_MODERN_LAYOUT = {
    "tweak_font_sans": "inter",
    "tweak_font_serif": "merriweather",
    "tweak_font_mono": "jetbrains_mono",
    "tweak_density": "comfortable",
    "tweak_corner_radius": 8,
}


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    tweak_primary_light = fields.Char(related="company_id.tweak_primary_light", readonly=False)
    tweak_primary_dark = fields.Char(related="company_id.tweak_primary_dark", readonly=False)
    tweak_brand_light = fields.Char(related="company_id.tweak_brand_light", readonly=False)
    tweak_brand_dark = fields.Char(related="company_id.tweak_brand_dark", readonly=False)
    tweak_destructive_light = fields.Char(related="company_id.tweak_destructive_light", readonly=False)
    tweak_destructive_dark = fields.Char(related="company_id.tweak_destructive_dark", readonly=False)
    tweak_background_light = fields.Char(related="company_id.tweak_background_light", readonly=False)
    tweak_background_dark = fields.Char(related="company_id.tweak_background_dark", readonly=False)
    tweak_surface_light = fields.Char(related="company_id.tweak_surface_light", readonly=False)
    tweak_surface_dark = fields.Char(related="company_id.tweak_surface_dark", readonly=False)
    tweak_foreground_light = fields.Char(related="company_id.tweak_foreground_light", readonly=False)
    tweak_foreground_dark = fields.Char(related="company_id.tweak_foreground_dark", readonly=False)
    tweak_sidebar_light = fields.Char(related="company_id.tweak_sidebar_light", readonly=False)
    tweak_sidebar_dark = fields.Char(related="company_id.tweak_sidebar_dark", readonly=False)

    tweak_density = fields.Selection(related="company_id.tweak_density", readonly=False)
    tweak_corner_radius = fields.Integer(related="company_id.tweak_corner_radius", readonly=False)
    tweak_font_sans = fields.Selection(related="company_id.tweak_font_sans", readonly=False)
    tweak_font_serif = fields.Selection(related="company_id.tweak_font_serif", readonly=False)
    tweak_font_mono = fields.Selection(related="company_id.tweak_font_mono", readonly=False)

    tweak_favicon = fields.Binary(related="company_id.tweak_favicon", readonly=False)
    tweak_home_background = fields.Binary(related="company_id.tweak_home_background", readonly=False)
    # Core logo (Identity) — related for editing, not a parallel Tweak field
    tweak_logo = fields.Binary(related="company_id.logo", readonly=False)

    def _tweak_paint_company(self):
        return self.env["ir.http"]._tweak_resolve_paint_company()

    def _tweak_reload_if_settings_company_active(self):
        self.ensure_one()
        paint = self._tweak_paint_company()
        if paint and self.company_id.id == paint.id:
            return {"type": "ir.actions.client", "tag": "reload"}
        return False

    def execute(self):
        action = super().execute()
        # Core always returns reload; suppress when editing a non-active company.
        if (
            isinstance(action, dict)
            and action.get("tag") == "reload"
            and self.company_id.id != self._tweak_paint_company().id
        ):
            return False
        return action

    def action_tweak_reset_colors(self):
        self.ensure_one()
        self.company_id.write(CORPORATE_MODERN_COLORS)
        return self._tweak_reload_if_settings_company_active()

    def action_tweak_reset_images(self):
        self.ensure_one()
        self.company_id.write({
            "tweak_favicon": False,
            "tweak_home_background": False,
        })
        return self._tweak_reload_if_settings_company_active()

    def action_tweak_reset_layout(self):
        self.ensure_one()
        self.company_id.write(CORPORATE_MODERN_LAYOUT)
        return self._tweak_reload_if_settings_company_active()
