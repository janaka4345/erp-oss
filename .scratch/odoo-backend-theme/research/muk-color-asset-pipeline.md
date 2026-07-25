# MuK color and branding asset pipeline (Odoo 19)

Research for [01-muk-color-asset-pipeline](../issues/01-muk-color-asset-pipeline.md).  
Primary sources: `reference-only/muk_web_colors`, `reference-only/muk_web_theme`, related `muk_web_appsbar`; Odoo core hooks under `odoo/addons/base` and `addons/web` (plus the first-party pattern MuK mirrors in `addons/website`).

## Verdict

MuK does **not** store Brand Tokens on `res.company` or `ir.config_parameter`. Dynamic colors live as **customized SCSS files** in `ir.attachment`, swapped into bundles via `ir.asset` `replace` directives at `/_custom/<bundle><original_url>`. Light brand/context colors target `web._assets_primary_variables`; dark counterparts target `web.assets_web_dark`. Binary branding (favicon, Home background, appsbar logo) **is** company-scoped. Reset = delete the custom attachment + `ir.asset` and (usually) client reload. A clean-room Backend Theme can mirror the **asset-replace apply path** and company binary fields, but should **not** treat MuK’s global SCSS-as-source-of-truth as the Company Theme model.

## Architecture (how it fits together)

```text
Theme Settings (res.config.settings transient fields)
        │ get_values / set_values
        ▼
muk_web_colors.color_assets_editor  (AbstractModel)
        │ read/replace $mk_* vars in SCSS text
        ▼
ir.attachment  url=/_custom/<bundle>/<module>/.../colors_*.scss
ir.asset       path=same, target=original url, directive=replace
        │
        ▼
Asset bundle compile (web._assets_primary_variables | web.assets_web_dark)
        │
        ▼
Compiled CSS (requires assets cache clear; UI reload for users)

Separately:
res.company.favicon / background_image / appbar_image
  → layout x_icon, /web/image, session_info has_* flags
```

## 1. Modules and roles

| Module | Role in colors/assets |
|--------|------------------------|
| `muk_web_colors` | Default SCSS brand/context vars; abstract editor; Settings light/dark pickers; uninstall reset |
| `muk_web_theme` | Shell/theme SCSS vars; reuses editor; company favicon + Home background; Settings UI consolidation; seeds images on install |
| `muk_web_appsbar` | Company `appbar_image`; primary-variable defaults + dark override file; related Settings field |

`muk_web_theme` depends on `muk_web_colors` and consumes `muk_web_colors.color_assets_editor` for theme shell colors (`__manifest__.py` depends; `res_config_settings.py` calls).

## 2. Default SCSS assets (static source)

### Brand / context (light + dark)

Manifest registration (`muk_web_colors/__manifest__.py`):

- `web._assets_primary_variables`: prepend `colors.scss`, and place `colors_light.scss` **before** it.
- `web.assets_web_dark`: place `colors_dark.scss` **after** `colors.scss`.

Light file defines `$mk_color_brand`, `$mk_color_primary`, success/info/warning/danger, then maps them onto Odoo primaries (`$o-brand-odoo`, `$o-brand-primary`, `$o-success`, …) — see `colors_light.scss` / `colors_dark.scss`. Sass treats `_` and `-` as equivalent, so `$mk_color_brand` and `$mk-color-brand` are the same variable.

`colors.scss` in this module is effectively a marker/empty hook file (`// Color Assets`).

### Theme shell colors

`muk_web_theme` injects `colors.scss` (+ `variables.scss`) into `web._assets_primary_variables` after core `primary_variables.scss`. Shell vars: `$mk_color_appsmenu_text`, `$mk_color_appbar_text`, `$mk_color_appbar_active`, `$mk_color_appbar_background`.

There is **no** dark-specific customized theme-colors SCSS in `muk_web_theme`. Dark appsbar defaults come from `muk_web_appsbar`’s static `variables.dark.scss` on `web.assets_web_dark`, not from the dynamic editor.

## 3. Persistence model: `color_assets_editor`

File: `reference-only/muk_web_colors/models/color_assets_editor.py`  
Abstract model `_name = 'muk_web_colors.color_assets_editor'`.

This is a thin reimplementation of Odoo Website’s `website.assets` (`addons/website/models/assets.py`): same `/_custom/{bundle}{url}` shape, same `ir.attachment` + `ir.asset` `replace` pair, same reset-by-unlink.

### Custom URL

```python
return f'/_custom/{bundle}{url}'
# e.g. /_custom/web._assets_primary_variables/muk_web_colors/static/src/scss/colors_light.scss
```

Core `ir.asset._get_paths` treats non-wildcard `/_custom/...` paths as attachment-backed (not filesystem) assets — see comment example in `odoo/addons/base/models/ir_asset.py` around the `/_custom/` case. Bundle compilation resolves content via `ir.attachment` (`assetsbundle.py` `stat()` → `_get_serve_attachment`).

### Save path (`_save_color_asset`)

1. If attachment for `custom_url` exists → `write({'datas': ...})` and `registry.clear_cache('assets')`.
2. Else create:
   - `ir.attachment`: `type=binary`, `mimetype=text/scss`, `url=custom_url`, base64 SCSS body.
   - `ir.asset`: `path=custom_url`, `target=original url`, `directive='replace'`, bundle/sequence copied from an existing asset for the target path when found, else `ir.asset._get_related_bundle(url, bundle)`.

Creating `ir.asset` also clears the assets ORM cache (`ir_asset.py` `create`/`write`/`unlink`).

### Read / write variables

- Read: prefer customized attachment bytes; else `file_open` the module static file.
- Parse: regex `\$mk_{variable}\:?\s(.*?);` (expects names like `color_brand` → `$mk_color_brand`).
- Replace: regex on bare `color_brand: …;` substring (so `$mk_color_brand: #…;` keeps the `$mk_` prefix). Fragile vs a structured SCSS map/hook (Website’s `make_scss_customization` is more deliberate).

Covered by `muk_web_colors/tests/test_color_assets_editor.py` (create attachment+asset, read back, reset removes both).

### Reset

`reset_color_asset(url, bundle)` unlinks the custom attachment and matching `ir.asset`. Fallback is the on-disk module SCSS again.

## 4. Settings surface (transient, not stored fields)

### `muk_web_colors` → `res.config.settings`

File: `models/res_config_settings.py`.

- Transient Char fields: `color_*_light` and `color_*_dark` for brand/primary/success/info/warning/danger.
- Bundle/URL constants:
  - Light: `/muk_web_colors/.../colors_light.scss` + `web._assets_primary_variables`
  - Dark: `/muk_web_colors/.../colors_dark.scss` + `web.assets_web_dark`
- `get_values`: hydrate from editor.
- `set_values`: if any field differs from asset, call `replace_color_variables_values`.
- Reset buttons: `_reset_*` then `ir.actions.client` `tag: reload`.

**Source of truth for colors = customized SCSS attachment**, not company rows.

### `muk_web_theme` extension

File: `muk_web_theme/models/res_config_settings.py`.

- Additional transient theme color fields → same editor against `/muk_web_theme/.../colors.scss` + `web._assets_primary_variables`.
- Related binaries: `theme_favicon` → `company_id.favicon`, `theme_background_image` → `company_id.background_image`.
- `action_reset_theme_color_assets` resets **light + dark + theme** assets, then reloads.

UI (`views/res_config_settings.xml`): hides the standalone MuK Colors “Branding” block and rebuilds a “Backend Theme” block. Notably it exposes **light** brand/context colors and theme shell colors — **not** the dark pickers from `muk_web_colors` — even though reset still clears dark assets.

## 5. Light vs dark bundles (and Community reality)

Odoo web client loads CSS as (`addons/web/views/webclient_templates.xml`):

- `color_scheme == 'dark'` → `web.assets_web_dark`
- else → `web.assets_web`

`web.assets_web_dark` includes `web.assets_web` then dark SCSS (`addons/web/__manifest__.py`). Community `web`’s `ir.http.color_scheme()` returns `"light"` always (`addons/web/models/ir_http.py`).

MuK’s own docs state dark color options are for **Odoo Enterprise** (`muk_web_colors/doc/index.rst`: “also available for the dark mode on Odoo Enterprise”). So on pure Community, the dark SCSS customization path is largely **latent** unless something else enables `color_scheme=dark`.

## 6. Company-scoped binary branding (not SCSS)

| Asset | Model field | Apply |
|-------|-------------|--------|
| Favicon | `res.company.favicon` | `muk_web_theme/templates/web_layout.xml` sets `x_icon` to `/web/image/res.company/%s/favicon` |
| Home / apps-menu background | `res.company.background_image` | `session_info` adds `has_background_image` per allowed company (`ir_http.py`); `AppsMenu` uses `/web/image` or module default PNG |
| Appsbar logo | `res.company.appbar_image` (`muk_web_appsbar`) | Same session-flag + `/web/image` pattern |

Install seed (`muk_web_theme` `_setup_module`): writes default favicon + background onto `base.main_company` only.

Hardcoded chrome: `muk_web_colors` replaces `<meta name="theme-color">` with `#242733` (not driven by Brand Tokens).

## 7. Uninstall / lifecycle

- `muk_web_colors` uninstall hook: reset light + dark color assets.
- `muk_web_theme` uninstall hook: reset theme color asset only (not company binaries).
- Saving colors does **not** return a reload action; reset buttons do. After Save, users need a refresh for recompiled CSS (map fog: live apply vs hard refresh).

## 8. Mirror vs avoid (clean-room Backend Theme)

### Mirror (patterns worth keeping)

1. **Apply path**: customized SCSS via `ir.attachment` + `ir.asset` `directive=replace` at `/_custom/<bundle><url>` — this is the supported Odoo hook (same as Website).
2. **Split light primary variables vs dark bundle** if/when dark mode is in product scope.
3. **Settings as editor UI**: transient fields that read/write the apply layer; dedicated reset that removes overrides and reloads.
4. **Uninstall cleanup** of custom assets so leftovers don’t outlive the module.
5. **Company Binary fields** + `session_info` boolean flags + `/web/image` for Home background / favicon / logo — matches **Company Theme** language and multi-company switching for *images*.
6. **Override Odoo SCSS primaries** (`$o-brand-*`, semantic colors) from a small curated token set rather than restyling every widget.

### Avoid / adapt (do not copy blindly)

1. **SCSS attachment as sole source of truth for Brand Tokens** — MuK colors are **database-global**, not company-scoped. Product language (`CONTEXT.md`: Company Theme / Brand Tokens) wants company ownership; map already flags multi-company token switching. Prefer storing tokens on `res.company` (or equivalent) and *generating* apply artifacts, or another company-aware apply path — don’t mirror MuK’s global-only persistence.
2. **Fragile regex mutation** of `$mk_*` lines — prefer explicit maps/hooks or generated CSS variables files.
3. **Assuming Enterprise dark mode** — Community core keeps `color_scheme` light; don’t ship dark token UX that never loads unless dark enablement is designed.
4. **Theme UI that drops dark editors while still resetting dark assets** — confusing product surface.
5. **Hardcoded `theme-color` meta** disconnected from tokens.
6. **Forking / vendoring MuK modules or the website.assets copy** — ADR-0001 clean-room monolith; inspire, don’t paste.
7. **Multi-module split** (`muk_web_colors` + `muk_web_theme` + appsbar) for one product — monolith packaging per ADR.

## 9. Fog / open questions for parent session

- **Company-scoped Brand Tokens vs global `ir.asset` replace**: asset bundles are not naturally per-company; need an explicit design (CSS variables in layout per company, multi-attachment strategy, or “active company only / require refresh on company switch”).
- **Community light/dark**: how Theme Settings light/dark maps onto `color_scheme` / `web.assets_web_dark` without Enterprise.
- **Live apply vs reload**: MuK Save does not auto-reload; Reset does. Product UX still open on the map.
- **Independent reset buckets**: MuK theme reset collapses light+dark+theme; colors module can reset light/dark separately; binaries are not reset by those actions.

## Key citations

| Claim | Where |
|-------|--------|
| Custom URL + attachment/asset replace | `muk_web_colors/models/color_assets_editor.py` (`_get_custom_colors_url`, `_save_color_asset`, `reset_color_asset`) |
| First-party same pattern | `addons/website/models/assets.py` (`_make_custom_asset_url`, `save_asset`, `reset_asset`) |
| Light/dark bundles + URLs | `muk_web_colors/models/res_config_settings.py` (`COLOR_ASSET_*`, `COLOR_BUNDLE_*`) |
| Manifest asset placement | `muk_web_colors/__manifest__.py` `assets` |
| Theme reuses editor | `muk_web_theme/models/res_config_settings.py` |
| Company binaries | `muk_web_theme/models/res_company.py`; appsbar `appbar_image` |
| Session flag for background | `muk_web_theme/models/ir_http.py` |
| Favicon layout hook | `muk_web_theme/templates/web_layout.xml` |
| Community `color_scheme` → light | `addons/web/models/ir_http.py` `color_scheme` |
| Dark CSS gate | `addons/web/views/webclient_templates.xml` |
| Dark colors aimed at Enterprise | `muk_web_colors/doc/index.rst` |
| Tests for create/read/reset | `muk_web_colors/tests/test_color_assets_editor.py` |
