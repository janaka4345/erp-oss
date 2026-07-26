/** @odoo-module **/

const DENSITY_PX = {
    compact: "12px",
    comfortable: "16px",
    spacious: "20px",
};

/** Mirror of TWEAK_FONT_CSS in res_company.py — keep in sync. */
const TWEAK_FONT_CSS = {
    inter: '"Inter", sans-serif',
    roboto: '"Roboto", sans-serif',
    open_sans: '"Open Sans", sans-serif',
    source_sans_3: '"Source Sans 3", sans-serif',
    ibm_plex_sans: '"IBM Plex Sans", sans-serif',
    lato: '"Lato", sans-serif',
    nunito_sans: '"Nunito Sans", sans-serif',
    merriweather: '"Merriweather", serif',
    lora: '"Lora", serif',
    source_serif_4: '"Source Serif 4", serif',
    jetbrains_mono: '"JetBrains Mono", monospace',
    fira_code: '"Fira Code", monospace',
    source_code_pro: '"Source Code Pro", monospace',
    ibm_plex_mono: '"IBM Plex Mono", monospace',
};

const TOKEN_FIELDS = [
    "primary",
    "brand",
    "destructive",
    "background",
    "surface",
    "foreground",
    "sidebar",
];

export function buildPreviewCssVars(data, scheme) {
    const suffix = scheme === "dark" ? "dark" : "light";
    const out = {};
    for (const token of TOKEN_FIELDS) {
        const key = `tweak_${token}_${suffix}`;
        out[`--tweak-${token}`] = data?.[key] || "";
    }
    const density = data?.tweak_density || "comfortable";
    out["--tweak-density"] = DENSITY_PX[density] || "16px";
    let radius = data?.tweak_corner_radius;
    if (radius === null || radius === undefined || radius === false) {
        radius = 8;
    }
    radius = Math.max(0, Math.min(24, Number(radius)));
    out["--tweak-radius"] = `${radius}px`;
    out["--tweak-font-sans"] =
        TWEAK_FONT_CSS[data?.tweak_font_sans || "inter"] || TWEAK_FONT_CSS.inter;
    out["--tweak-font-serif"] =
        TWEAK_FONT_CSS[data?.tweak_font_serif || "merriweather"] ||
        TWEAK_FONT_CSS.merriweather;
    out["--tweak-font-mono"] =
        TWEAK_FONT_CSS[data?.tweak_font_mono || "jetbrains_mono"] ||
        TWEAK_FONT_CSS.jetbrains_mono;
    return out;
}

export function cssVarsToStyle(vars) {
    return Object.entries(vars)
        .map(([k, v]) => `${k}: ${v};`)
        .join(" ");
}
