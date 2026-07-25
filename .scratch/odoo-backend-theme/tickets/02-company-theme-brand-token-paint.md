# 02 — Company Theme fields + Brand Token paint contract

**What to build:** Each company stores Company Theme values (Brand Tokens × Light|Dark, Density, Corner radius, Font allowlist choices, Favicon, Home background). The live webclient paints CSS custom properties from the **active** company (`cids`), and `session_info` carries light+dark hexes for allowed companies. Theme Settings is not required yet — fields and paint must be verifiable via ORM / HTTP.

**Blocked by:** 01 — Installable Tweak scaffold + Corporate Modern defaults

**Status:** ready-for-agent

- [ ] Company fields exist for Brand Tokens Primary, Brand, Destructive, Background, Surface, Foreground, Sidebar — each Light and Dark as `#RRGGBB`, plus Density, Corner radius, Sans/Serif/Mono choices, Favicon Binary, Home background Binary (Logo remains core company logo)
- [ ] Defaults match Corporate Modern / Soft 8 / Comfortable / Inter·Merriweather·JetBrains Mono
- [ ] Early bootstrap injects CSS custom properties for the paint company resolved from `cids` ∩ allowed companies (fallback user default) — not bare `env.company` alone
- [ ] Live `--tweak-*` aliases are present for Tweak-owned surfaces (scheme binding can follow ticket 03)
- [ ] `session_info.user_companies.allowed_companies` includes light+dark Brand Token hexes
- [ ] No MuK-style `ir.attachment` + `ir.asset` SCSS replace for Brand Tokens
- [ ] Tests lock the Brand Token paint contract: active-company vars in bootstrap HTML; session_info hexes; changing a non-active company’s fields does not change the active paint until that company is active

## Parent

[spec.md](../spec.md)

## Comments
