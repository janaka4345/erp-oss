# Font allowlist

Type: grilling
Status: resolved
Blocked by:

## Question

Beyond Inter and JetBrains Mono as defaults, which font families are on the v1 bundled allowlist (including optional serif), and what licensing/file layout do we require under the module’s static assets?

## Answer

v1 ships a **14-family Font allowlist** under `extra-addons/tweak/static/fonts/<family>/` (woff2 only; variable fonts preferred, else ~400/500/600/700 for sans and 500 for mono). Each family folder includes its upstream license file. Licenses: **SIL OFL 1.1**, or **Apache-2.0** where that is upstream (e.g. Roboto). No runtime CDN (already out of scope).

| Role | Families |
|------|----------|
| Sans | Inter *(default)*, Roboto, Open Sans, Source Sans 3, IBM Plex Sans, Lato, Nunito Sans |
| Serif | Merriweather, Lora, Source Serif 4 |
| Mono | JetBrains Mono *(default)*, Fira Code, Source Code Pro, IBM Plex Mono |

Theme Settings font pickers choose from this allowlist only; defaults remain Inter (sans) and JetBrains Mono (mono).
