# Theme Settings Preview embed seam (Odoo 19 Community)

Research for [18-theme-settings-preview-embed-seam](../issues/18-theme-settings-preview-embed-seam.md).  
Primary sources: `addons/web/` (settings form view, form widgets, relational model), `odoo/addons/base/` + `addons/base_setup/` (`res.config.settings` views/actions), MuK under `reference-only/` for **settings field layout only** (no preview).  
Product locks: embedded mock preview (not live session paint); sticky right rail / narrow collapse; draft-faithful binding; CSS custom properties on an **isolated preview root**; Home | In-app scenes + preview-only Light|Dark; Community 19; no MuK fork; post-save shell apply stays ticket 16.

## Verdict

Mount Theme Settings Preview as a **stock form `view_widgets` OWL widget** inside Tweak’s Theme Settings `<app>` on `res.config.settings` (view inherit + `js_class="base_settings"`). The widget receives the same reactive **`props.record`** as every other settings field/widget, so draft values are `props.record.data[…]` — update on field change, debounce CSS-var apply for hex typing via `useDebounced`. Layout sticky right rail with **CSS inside the Theme Settings app block** (stock settings has left tabs + scroll pane only — **no** built-in right rail). Do **not** use a client action, do **not** rewrite `web.webclient_bootstrap` for drafts, and do **not** fork MuK (MuK has **no** live preview).

## Call chain (settings + draft record)

```text
act_window res.config.settings (view_mode=form, often context.module=<app key>)
  → form view js_class="base_settings"
       registry "views" → settingsFormView
  → SettingsFormController (useState(useModel) → reactive record)
       Layout + Save/Discard (execute/cancel)
       SettingsFormRenderer
         SettingsFormCompiler → SettingsPage
           left: .settings_tab (app list)
           right: .settings scroll
             SettingsApp (visible when selectedTab matches or search)
               blocks / settings / fields / <widget/>
```

Sources: [`odoo/addons/base/views/res_config_settings_views.xml`](../../../odoo/addons/base/views/res_config_settings_views.xml) (`js_class="base_settings"`); [`addons/web/static/src/webclient/settings_form_view/settings_form_view.js`](../../../addons/web/static/src/webclient/settings_form_view/settings_form_view.js); [`settings_form_controller.js`](../../../addons/web/static/src/webclient/settings_form_view/settings_form_controller.js); [`settings_form_compiler.js`](../../../addons/web/static/src/webclient/settings_form_view/settings_form_compiler.js); [`settings_page.xml`](../../../addons/web/static/src/webclient/settings_form_view/settings/settings_page.xml); [`form_controller.js`](../../../addons/web/static/src/views/form/form_controller.js) (`useState(useModel(...))`); [`form_controller.xml`](../../../addons/web/static/src/views/form/form_controller.xml) (`record="model.root"`).

## Seam map

| Seam | What it is | Fit for Theme Settings Preview |
| --- | --- | --- |
| `view_widgets` OWL widget (`<widget name="…"/>`) | Arch tag → `Widget` → registry `view_widgets`; **`props.record`** always passed | **Primary binding + mount:** preview component reads draft Brand Tokens / layout from `record.data`; optional `fieldDependencies` if any preview field is not in the arch |
| Settings view inherit (`app` / `block` / `setting`) | XML inherit of `base.res_config_settings_view_form` / `base_setup` form; compiler turns `app`→`SettingsApp`, `block`→`SettingsBlock` | **Primary placement:** put widget inside Tweak’s Backend Theme `<app>` so it only mounts when that tab (or search) shows it |
| Sticky CSS in Theme Settings app | `.settings` is the scroll container; app content can be flex/grid with `position: sticky; top: 0; align-self: start` | **Primary layout:** right rail beside field blocks on wide screens; stack/collapse above fields (near Save in CP) on narrow — no core side-panel API |
| `fieldDependencies` on widget registry entry | `extractFieldsFromArchInfo` merges widget deps into `activeFields` | Use if preview needs fields not present as `<field>` nodes; otherwise arch fields already load |
| Patch `SettingsPage` / `SettingsFormCompiler` | Add a third flex child beside `.settings` | **Fallback only** if sticky-in-app cannot deliver full-height rail beside the whole settings pane |
| Patch / replace `base_settings` view (`Controller`/`Renderer`) | Custom `settingsFormView` clone | Overkill for an embedded mock; reserve for product-wide settings chrome changes |
| Client action (`registry.category("actions")`) | Standalone OWL action | **Out** — loses stock Save/`execute`, dirty dialog, and draft record unless you re-embed `FormView` |
| `web.webclient_bootstrap` / session Brand Tokens | Live session paint ([15](../issues/15-backend-brand-token-css-injection.md)) | **Out for drafts** — preview sets `--tweak-*` on an **isolated preview root** only |
| MuK theme settings XML | Color/logo fields under Backend Theme blocks | **Reference only** — field layout pattern; **no preview widget** |

## 1. Stock settings layout (no right rail)

Community settings UI is a **two-column** flex inside `.o_setting_container`: left **app tabs** (`.settings_tab`), right **scrollable settings** (`.settings`). The left tab strip sits in a `position-sticky top-0` wrapper; content scrolls independently.

Sources: [`settings_page.xml`](../../../addons/web/static/src/webclient/settings_form_view/settings/settings_page.xml); [`settings_form_view.scss`](../../../addons/web/static/src/webclient/settings_form_view/settings_form_view.scss) (`.o_setting_container { display: flex; … }`, `.settings { flex: 1 1 100%; overflow: auto; }`).

There is **no** stock side-panel / aside slot on `base_settings` analogous to mail’s XXL chatter aside on normal forms ([`addons/mail/static/src/chatter/web/form_renderer.js`](../../../addons/mail/static/src/chatter/web/form_renderer.js) patches `FormRenderer` for `SIDE_CHATTER` — that path does **not** apply to settings’ `SettingsPage` shell).

Deep-link into an app tab via action `context.module` (string must match `<app name="…">`): `SettingsFormController.initialApp` → `SettingsPage` `initialTab`. Pattern: [`addons/base_setup/views/res_config_settings_views.xml`](../../../addons/base_setup/views/res_config_settings_views.xml) (`action_general_configuration` → `'module': 'general_settings'`); also `account` / `stock` / etc.

## 2. Recommended mount: form `view_widgets` widget

### 2.1 How widgets attach

1. Arch: `<widget name="tweak_theme_preview"/>` (name = registry key).
2. `FormArchParser` records `widgetNodes`; `ViewCompiler.compileWidget` emits OWL `<Widget record="__comp__.props.record" …/>`.
3. `Widget.widgetProps` always passes `{ record, readonly, …extractProps }` (`standardWidgetProps`).

Sources: [`form_arch_parser.js`](../../../addons/web/static/src/views/form/form_arch_parser.js); [`view_compiler.js`](../../../addons/web/static/src/views/view_compiler.js) (`compileWidget`); [`widget.js`](../../../addons/web/static/src/views/widgets/widget.js); [`standard_widget_props.js`](../../../addons/web/static/src/views/widgets/standard_widget_props.js).

Stock settings examples (same seam Tweak should use):

- `res_config_edition`, `res_config_invite_users`, `res_config_dev_tool` under [`addons/web/static/src/webclient/settings_form_view/widgets/`](../../../addons/web/static/src/webclient/settings_form_view/widgets/)
- Wired in [`base_setup` settings XML](../../../addons/base_setup/views/res_config_settings_views.xml) (`<widget name='res_config_invite_users'/>`, etc.)

### 2.2 Draft field values

`FormController` keeps the relational model under OWL `useState`, and the renderer gets `record="model.root"`. Field widgets update via `record.update(…)`; `record.data` is the merged values+changes map.

Sources: [`form_controller.js`](../../../addons/web/static/src/views/form/form_controller.js) (`this.model = useState(useModel(...))`); [`record.js`](../../../addons/web/static/src/model/relational_model/record.js) (`this.data = { ...this._values, ...this._changes }`); color field reads `props.record.data[name]` ([`color_field.js`](../../../addons/web/static/src/views/fields/color/color_field.js)).

Settings uses a specialized `SettingModel` / `SettingRecord` (header-field dirty rules, `resId` always false on next config) but **still** goes through the same `record.update` / `record.data` path ([`settings_form_view.js`](../../../addons/web/static/src/webclient/settings_form_view/settings_form_view.js)).

**Preview widget pattern:**

```js
// registry.category("view_widgets").add("tweak_theme_preview", { component, fieldDependencies? })
// In component: read props.record.data.<token_fields>; write CSS vars on preview root only
```

If every Brand Token / layout field is already a `<field>` in the Theme Settings arch, **`fieldDependencies` is optional**. If the preview needs a field not shown in the UI, declare it on the widget entry — `extractFieldsFromArchInfo` walks `widgetNodes` and calls `addFieldDependencies` ([`relational_model/utils.js`](../../../addons/web/static/src/model/relational_model/utils.js)). Reference: `week_days` widget ([`week_days.js`](../../../addons/web/static/src/views/widgets/week_days/week_days.js)).

### 2.3 Debounced hex apply

Core hook: `useDebounced` / `debounce` in [`addons/web/static/src/core/utils/timing.js`](../../../addons/web/static/src/core/utils/timing.js). Debounce **applying** custom properties (or miniature re-layout) for char/hex typing; color picker `change` events can update immediately. Do not debounce away reactivity of `record.data` itself.

### 2.4 Isolated preview root (not live shell)

Product: set the same spirit of `--tweak-*` custom properties on a **scoped element** inside the widget (e.g. `.o_tweak_theme_preview_root { --tweak-primary: … }`), then render Home | In-app miniature markup that consumes those vars. Preview-only Light|Dark and scene toggles are **local OWL state** on the widget — not `IrHttp.color_scheme()`, not User Shell Pref, and not session bootstrap paint ([15](../issues/15-backend-brand-token-css-injection.md)).

## 3. Layout: sticky right rail without a settings side-panel API

**Preferred (minimal core surface):**

1. Theme Settings `<app>` content uses a wide-screen flex/grid: fields column + preview widget column.
2. Preview column: `position: sticky; top: 0; align-self: flex-start` (sticky relative to `.settings` overflow).
3. Narrow: stack preview above or below fields (or collapse behind a disclosure); Save/Discard stay in the settings control panel ([`web.FormView.Buttons`](../../../addons/web/static/src/views/form/form_controller.xml) via [`SettingsFormView`](../../../addons/web/static/src/webclient/settings_form_view/settings_form_view.xml) `control-panel-create-button` slot).

Generic arch `<div>` nodes compile through `compileGenericNode` ([`view_compiler.js`](../../../addons/web/static/src/views/view_compiler.js)), so a wrapper div around blocks + widget is valid.

**Fallback (heavier):** `patch(SettingsPage.prototype)` + `t-inherit` of `web.SettingsPage` to add a third column, gated on `selectedTab === 'tweak'` (or product app key), passing `record` down from `SettingsFormRenderer`. Same binding story; more global settings chrome risk.

**Avoid:** replacing `base_settings` wholesale; opening a separate client action for “preview while editing.”

## 4. Seam options ranked

| Option | Draft binding | Sticky right rail | Settings Save/dirty | Recommendation |
| --- | --- | --- | --- | --- |
| `view_widgets` + Theme Settings XML + sticky CSS | Native `props.record` | Via CSS in app | Native | **Choose** |
| Patch `SettingsPage` / compiler for true third column | Pass `record` from renderer | Best full-height sibling | Native | Fallback if CSS sticky insufficient |
| Custom `base_settings` js_class fork | Full control | Full control | Reimplement risk | Avoid for v1 |
| Client action | Only if embedding FormView | Custom layout | Reimplement | Out |
| Live bootstrap / session CSS from drafts | N/A (wrong target) | N/A | Conflicts with product | Out |

## 5. MuK comparison (structural only)

MuK adds Backend Theme / Branding **fields** on `res.config.settings` via view inherit (`block` / `setting` / `widget="color"` / image fields). Examples:

- [`reference-only/muk_web_theme/views/res_config_settings.xml`](../../../reference-only/muk_web_theme/views/res_config_settings.xml)
- [`reference-only/muk_web_colors/views/res_config_settings.xml`](../../../reference-only/muk_web_colors/views/res_config_settings.xml)

Repo search under `reference-only/` finds **no** theme-settings preview widget, live mock, or right-rail preview component (only unrelated chatter attachment preview selectors). Tweak should mirror MuK’s **settings field placement** pattern (inherit + `app`/`block`/`setting`), not a MuK preview architecture — there isn’t one.

## 6. Implementation sketch (plan only)

1. Register `tweak_theme_preview` in `view_widgets` (assets on `web.assets_web`).
2. Inherit `res.config.settings` form: `<app name="tweak" string="Backend Theme" …>` with Identity→Colors→Typography→Layout fields ([05](../issues/05-theme-settings-field-inventory.md)) and `<widget name="tweak_theme_preview"/>` in a sticky rail column.
3. Optional `ir.actions.act_window` with `context: {'module': 'tweak', …}` for Settings → Backend Theme entry.
4. Widget: local scene + Light|Dark state; map `record.data` → CSS vars on preview root; `useDebounced` for hex typing; miniature Home / Soft SaaS markup.
5. Do not touch `web.webclient_bootstrap` for draft preview; keep live Brand Token paint on the post-save / bootstrap path ([15](../issues/15-backend-brand-token-css-injection.md), [16](../issues/16-theme-settings-save-apply.md)).

## Open points (not this ticket)

- Exact narrow-breakpoint UX vs ticket [17](../issues/17-theme-settings-live-preview-ux.md) (collapsible chrome).
- Whether sticky-in-app fails on some scroll/search modes → then SettingsPage patch.
- Binary fields (logo / favicon / Home background) in miniature preview (data URLs from `record.data`).
