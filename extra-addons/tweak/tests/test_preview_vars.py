"""Mirror of static preview_vars.js — keep in sync when the JS map changes."""

from odoo.addons.tweak.models.res_company import TWEAK_FONT_CSS

DENSITY_PX = {
    "compact": "12px",
    "comfortable": "16px",
    "spacious": "20px",
}

TOKEN_FIELDS = (
    "primary",
    "brand",
    "destructive",
    "background",
    "surface",
    "foreground",
    "sidebar",
)


def build_preview_css_vars(data: dict, scheme: str) -> dict[str, str]:
    suffix = "dark" if scheme == "dark" else "light"
    out = {}
    for token in TOKEN_FIELDS:
        key = f"tweak_{token}_{suffix}"
        out[f"--tweak-{token}"] = data.get(key) or ""
    density = data.get("tweak_density") or "comfortable"
    out["--tweak-density"] = DENSITY_PX.get(density, "16px")
    radius = data.get("tweak_corner_radius")
    if radius is None or radius is False:
        radius = 8
    radius = max(0, min(24, int(radius)))
    out["--tweak-radius"] = f"{radius}px"
    out["--tweak-font-sans"] = TWEAK_FONT_CSS.get(
        data.get("tweak_font_sans") or "inter", TWEAK_FONT_CSS["inter"]
    )
    out["--tweak-font-serif"] = TWEAK_FONT_CSS.get(
        data.get("tweak_font_serif") or "merriweather", TWEAK_FONT_CSS["merriweather"]
    )
    out["--tweak-font-mono"] = TWEAK_FONT_CSS.get(
        data.get("tweak_font_mono") or "jetbrains_mono", TWEAK_FONT_CSS["jetbrains_mono"]
    )
    return out
