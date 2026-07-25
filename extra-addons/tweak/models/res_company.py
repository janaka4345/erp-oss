from odoo import api, fields, models

TWEAK_BRAND_TOKEN_KEYS = (
    "primary",
    "brand",
    "destructive",
    "background",
    "surface",
    "foreground",
    "sidebar",
)

TWEAK_DENSITY_PX = {
    "compact": 12,
    "comfortable": 16,
    "spacious": 20,
}

TWEAK_FONT_CSS = {
    "inter": '"Inter", sans-serif',
    "roboto": '"Roboto", sans-serif',
    "open_sans": '"Open Sans", sans-serif',
    "source_sans_3": '"Source Sans 3", sans-serif',
    "ibm_plex_sans": '"IBM Plex Sans", sans-serif',
    "lato": '"Lato", sans-serif',
    "nunito_sans": '"Nunito Sans", sans-serif',
    "merriweather": '"Merriweather", serif',
    "lora": '"Lora", serif',
    "source_serif_4": '"Source Serif 4", serif',
    "jetbrains_mono": '"JetBrains Mono", monospace',
    "fira_code": '"Fira Code", monospace',
    "source_code_pro": '"Source Code Pro", monospace',
    "ibm_plex_mono": '"IBM Plex Mono", monospace',
}

TWEAK_FONT_SANS_SELECTION = [
    ("inter", "Inter"),
    ("roboto", "Roboto"),
    ("open_sans", "Open Sans"),
    ("source_sans_3", "Source Sans 3"),
    ("ibm_plex_sans", "IBM Plex Sans"),
    ("lato", "Lato"),
    ("nunito_sans", "Nunito Sans"),
]

TWEAK_FONT_SERIF_SELECTION = [
    ("merriweather", "Merriweather"),
    ("lora", "Lora"),
    ("source_serif_4", "Source Serif 4"),
]

TWEAK_FONT_MONO_SELECTION = [
    ("jetbrains_mono", "JetBrains Mono"),
    ("fira_code", "Fira Code"),
    ("source_code_pro", "Source Code Pro"),
    ("ibm_plex_mono", "IBM Plex Mono"),
]


class ResCompany(models.Model):
    _inherit = "res.company"

    tweak_primary_light = fields.Char(default="#6366F1")
    tweak_primary_dark = fields.Char(default="#818CF8")
    tweak_brand_light = fields.Char(default="#6366F1")
    tweak_brand_dark = fields.Char(default="#818CF8")
    tweak_destructive_light = fields.Char(default="#EF4444")
    tweak_destructive_dark = fields.Char(default="#EF4444")
    tweak_background_light = fields.Char(default="#F8FAFC")
    tweak_background_dark = fields.Char(default="#0F172A")
    tweak_surface_light = fields.Char(default="#FFFFFF")
    tweak_surface_dark = fields.Char(default="#1E293B")
    tweak_foreground_light = fields.Char(default="#1E293B")
    tweak_foreground_dark = fields.Char(default="#E2E8F0")
    tweak_sidebar_light = fields.Char(default="#F3F4F6")
    tweak_sidebar_dark = fields.Char(default="#1E293B")

    tweak_density = fields.Selection(
        [
            ("compact", "Compact"),
            ("comfortable", "Comfortable"),
            ("spacious", "Spacious"),
        ],
        default="comfortable",
        required=True,
    )
    tweak_corner_radius = fields.Integer(default=8)

    tweak_font_sans = fields.Selection(
        TWEAK_FONT_SANS_SELECTION, default="inter", required=True
    )
    tweak_font_serif = fields.Selection(
        TWEAK_FONT_SERIF_SELECTION, default="merriweather", required=True
    )
    tweak_font_mono = fields.Selection(
        TWEAK_FONT_MONO_SELECTION, default="jetbrains_mono", required=True
    )

    tweak_favicon = fields.Binary(attachment=True)
    tweak_home_background = fields.Binary(attachment=True)

    def _tweak_density_px(self):
        self.ensure_one()
        return TWEAK_DENSITY_PX.get(self.tweak_density, 16)

    def _tweak_font_css_family(self, role):
        self.ensure_one()
        key = {
            "sans": self.tweak_font_sans,
            "serif": self.tweak_font_serif,
            "mono": self.tweak_font_mono,
        }[role]
        return TWEAK_FONT_CSS.get(key, TWEAK_FONT_CSS["inter" if role == "sans" else "merriweather" if role == "serif" else "jetbrains_mono"])

    def _tweak_brand_token_map(self):
        self.ensure_one()
        return {
            key: {
                "light": getattr(self, f"tweak_{key}_light") or "#000000",
                "dark": getattr(self, f"tweak_{key}_dark") or "#FFFFFF",
            }
            for key in TWEAK_BRAND_TOKEN_KEYS
        }

    def _tweak_root_css(self, scheme="light"):
        """Build :root CSS for Brand Tokens. scheme is light|dark (ticket 03 binds dark)."""
        self.ensure_one()
        scheme = "dark" if scheme == "dark" else "light"
        lines = [":root {"]
        for key in TWEAK_BRAND_TOKEN_KEYS:
            light = getattr(self, f"tweak_{key}_light") or "#000000"
            dark = getattr(self, f"tweak_{key}_dark") or "#FFFFFF"
            lines.append(f"  --tweak-{key}-light: {light};")
            lines.append(f"  --tweak-{key}-dark: {dark};")
        for key in TWEAK_BRAND_TOKEN_KEYS:
            suffix = "dark" if scheme == "dark" else "light"
            lines.append(f"  --tweak-{key}: var(--tweak-{key}-{suffix});")
        lines.append(f"  --tweak-density: {self._tweak_density_px()}px;")
        radius = max(0, min(24, int(self.tweak_corner_radius or 0)))
        lines.append(f"  --tweak-radius: {radius}px;")
        lines.append(f"  --tweak-font-sans: {self._tweak_font_css_family('sans')};")
        lines.append(f"  --tweak-font-serif: {self._tweak_font_css_family('serif')};")
        lines.append(f"  --tweak-font-mono: {self._tweak_font_css_family('mono')};")
        lines.append("}")
        return "\n".join(lines)
