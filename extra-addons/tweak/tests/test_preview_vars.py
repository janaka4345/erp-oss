"""Mirror of static preview_vars.js — keep in sync when the JS map changes."""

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
        key = f"tweak_color_{token}_{suffix}"
        out[f"--tweak-{token}"] = data.get(key) or ""
    density = data.get("tweak_density") or "comfortable"
    out["--tweak-density"] = DENSITY_PX.get(density, "16px")
    radius = data.get("tweak_corner_radius")
    if radius is None or radius is False:
        radius = 8
    out["--tweak-radius"] = f"{int(radius)}px"
    out["--tweak-font-sans"] = data.get("tweak_font_sans") or "Inter"
    out["--tweak-font-serif"] = data.get("tweak_font_serif") or "Merriweather"
    out["--tweak-font-mono"] = data.get("tweak_font_mono") or "JetBrains Mono"
    return out
