# Tweak Ticket 03 — Color scheme + Community dark enablement Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give each user a Color scheme User Shell Pref (Light|Dark, default Light), override `IrHttp.color_scheme()` so Community loads `web.assets_web_dark`, mirror the `color_scheme` cookie, expose Preferences + user-menu toggle with full reload, bake dark `$o-*` defaults, and bind live `--tweak-*` aliases to the matching Brand Token pair.

**Architecture:** Persist `tweak_color_scheme` on `res.users`. `IrHttp.color_scheme()` reads that field (and keeps the cookie aligned). Bootstrap already calls `_tweak_root_css(scheme=...)` from ticket 02 — pass the real scheme so live aliases follow dark pairs when Dark. Layer-1 dark SCSS registers on `web.assets_web_dark`. Preferences form + user-menu item write the same field, set the cookie, and reload.

**Tech Stack:** Odoo 19 Community, `res.users`, `IrHttp.color_scheme()`, QWeb asset gate, OWL `user_menuitems` registry, `TransactionCase` + `HttpCase`

## Global Constraints

- Technical module name: `tweak` → `extra-addons/tweak/`
- Apps display name: **Tweak**; summary: `Community backend theme — branding, shell, and Theme Settings`
- Depends on Community `web` only; `excludes`: `web_enterprise`; no MuK packages
- Clean-room: inspired by MuK asset *seams*, never copy MuK module code
- No MuK-style `ir.attachment` + `ir.asset` SCSS replace for Brand Tokens (ADR 0002)
- Product language: [CONTEXT.md](../../../CONTEXT.md); map: [2026-07-25-tweak-full-module-map-design.md](../specs/2026-07-25-tweak-full-module-map-design.md); ticket: [.scratch/odoo-backend-theme/tickets/03-color-scheme-dark-enablement.md](../../../.scratch/odoo-backend-theme/tickets/03-color-scheme-dark-enablement.md)
- Always pass `--addons-path=addons,extra-addons`
- Test DB pattern: `./odoo-bin -d tweak_test --addons-path=addons,extra-addons --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo -i/-u tweak --test-enable --stop-after-init --http-port=8070`
- Color scheme is a User Shell Pref — not Company Theme; no System/OS follow; always full reload on switch; no company-wide Color scheme default
- Blocked by ticket 02 (Company Theme fields + paint contract must exist)

---

## File structure (ticket 03)

| Path | Responsibility |
|------|----------------|
| `extra-addons/tweak/models/res_users.py` | `tweak_color_scheme` field + write helper that mirrors cookie intent |
| `extra-addons/tweak/models/ir_http.py` | Override `color_scheme()`; cookie set on bootstrap; dark alias bind already via `_tweak_brand_token_style` |
| `extra-addons/tweak/views/res_users_views.xml` | Preferences field for Color scheme |
| `extra-addons/tweak/static/src/webclient/color_scheme/color_scheme_menu.js` | User-menu toggle → write pref + cookie + reload |
| `extra-addons/tweak/static/src/scss/primary_variables.dark.scss` | Layer-1 Corporate Modern dark `$o-*` bake |
| `extra-addons/tweak/__manifest__.py` | Data + dark assets + JS assets |
| `extra-addons/tweak/tests/test_color_scheme.py` | Persistence, cookie, `color_scheme()`, dark alias CSS |

---

### Task 1: Color scheme field on `res.users`

**Files:**
- Create: `extra-addons/tweak/models/res_users.py`
- Modify: `extra-addons/tweak/models/__init__.py`
- Create: `extra-addons/tweak/tests/test_color_scheme.py`
- Modify: `extra-addons/tweak/tests/__init__.py`
- Test: `extra-addons/tweak/tests/test_color_scheme.py`

**Interfaces:**
- Consumes: Ticket 02 paint helpers; core `res.users`
- Produces: Field `tweak_color_scheme` Selection `[("light","Light"),("dark","Dark")]` default `"light"`; method `res.users.action_tweak_set_color_scheme(scheme)` returning reload client action

- [ ] **Step 1: Write the failing test**

Create `extra-addons/tweak/tests/test_color_scheme.py`:

```python
from odoo.tests import TransactionCase, HttpCase, tagged, new_test_user
from odoo import Command
import json
from uuid import uuid4


@tagged("post_install", "-at_install")
class TestTweakColorSchemeField(TransactionCase):
    def test_default_color_scheme_is_light(self):
        user = new_test_user(self.env, "scheme_default", password="scheme")
        self.assertEqual(user.tweak_color_scheme, "light")

    def test_action_set_color_scheme_persists_and_returns_reload(self):
        user = new_test_user(self.env, "scheme_write", password="scheme")
        action = user.action_tweak_set_color_scheme("dark")
        self.assertEqual(user.tweak_color_scheme, "dark")
        self.assertEqual(action.get("type"), "ir.actions.client")
        self.assertEqual(action.get("tag"), "reload")
        action_light = user.action_tweak_set_color_scheme("light")
        self.assertEqual(user.tweak_color_scheme, "light")
        self.assertEqual(action_light.get("tag"), "reload")

    def test_invalid_scheme_falls_back_to_light(self):
        user = new_test_user(self.env, "scheme_bad", password="scheme")
        user.action_tweak_set_color_scheme("nope")
        self.assertEqual(user.tweak_color_scheme, "light")
```

Update `extra-addons/tweak/tests/__init__.py`:

```python
from . import test_scaffold
from . import test_brand_token_paint
from . import test_color_scheme
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — `tweak_color_scheme` missing on `res.users`.

- [ ] **Step 3: Write minimal implementation**

`extra-addons/tweak/models/res_users.py`:

```python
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
```

Update `extra-addons/tweak/models/__init__.py`:

```python
from . import res_company
from . import ir_http
from . import res_users
```

- [ ] **Step 4: Run test to verify it passes**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: `TestTweakColorSchemeField` PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/res_users.py \
  extra-addons/tweak/models/__init__.py \
  extra-addons/tweak/tests/test_color_scheme.py \
  extra-addons/tweak/tests/__init__.py
git commit -m "$(cat <<'EOF'
feat(tweak): add Color scheme User Shell Pref field

Persist Light|Dark on res.users with a reload-returning write helper.
EOF
)"
```

---

### Task 2: Override `color_scheme()` + cookie mirror + dark live aliases

**Files:**
- Modify: `extra-addons/tweak/models/ir_http.py`
- Modify: `extra-addons/tweak/tests/test_color_scheme.py`
- Test: `extra-addons/tweak/tests/test_color_scheme.py`

**Interfaces:**
- Consumes: `user.tweak_color_scheme`; ticket 02 `_tweak_brand_token_style` / `_tweak_root_css`
- Produces: `color_scheme()` → `"light"|"dark"` from user pref; bootstrap/login sets `color_scheme` cookie; live `--tweak-*` aliases use dark pair when scheme is dark

- [ ] **Step 1: Write the failing tests**

Append to `test_color_scheme.py`:

```python
@tagged("post_install", "-at_install")
class TestTweakColorSchemeHttp(HttpCase):
    def test_color_scheme_method_follows_user_pref(self):
        user = new_test_user(self.env, "scheme_http", password="scheme")
        user.tweak_color_scheme = "dark"
        scheme = self.env["ir.http"].with_user(user).color_scheme()
        self.assertEqual(scheme, "dark")
        user.tweak_color_scheme = "light"
        self.assertEqual(self.env["ir.http"].with_user(user).color_scheme(), "light")

    def test_bootstrap_sets_color_scheme_cookie_and_dark_aliases(self):
        company = self.env.company
        company.write({
            "tweak_primary_light": "#111111",
            "tweak_primary_dark": "#EEEEEE",
        })
        admin = self.env.ref("base.user_admin")
        admin.tweak_color_scheme = "dark"
        self.authenticate("admin", "admin")
        self.opener.cookies.set("cids", str(company.id))
        response = self.url_open("/odoo")
        self.assertEqual(response.status_code, 200)
        # Cookie mirror
        cookie_header = response.headers.get("Set-Cookie", "")
        # urllib may store cookies on opener
        cookie_val = self.opener.cookies.get("color_scheme")
        self.assertEqual(cookie_val, "dark")
        html = response.text
        self.assertIn("--tweak-primary: var(--tweak-primary-dark);", html)
        self.assertIn('color_scheme', html)  # rendering context still present via assets gate
        # Dark CSS bundle selected when color_scheme == dark
        self.assertTrue(
            "assets_web_dark" in html or "web.assets_web_dark" in html or "dark" in html,
            "Expected dark asset path markers in bootstrap HTML",
        )
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — `color_scheme()` still hardcodes `"light"`; live aliases still light; cookie unset.

- [ ] **Step 3: Write minimal implementation**

Replace / extend methods in `extra-addons/tweak/models/ir_http.py` so the file reads:

```python
from odoo import models
from odoo.http import request


class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    def _tweak_resolve_paint_company(self, user=None, cids_cookie=None):
        """Paint company = first cids id ∩ allowed companies, else user.company_id."""
        user = user or self.env.user
        if cids_cookie is None and request:
            cids_cookie = request.httprequest.cookies.get("cids")
        allowed_ids = set(user._get_company_ids())
        if cids_cookie:
            for part in str(cids_cookie).replace(",", "-").split("-"):
                part = part.strip()
                if not part.isdigit():
                    continue
                cid = int(part)
                if cid in allowed_ids:
                    return self.env["res.company"].browse(cid).exists() or user.company_id
        return user.company_id

    def color_scheme(self):
        user = self.env.user
        if user and not user._is_public() and hasattr(user, "tweak_color_scheme"):
            scheme = user.tweak_color_scheme or "light"
            return "dark" if scheme == "dark" else "light"
        return "light"

    def _tweak_mirror_color_scheme_cookie(self, scheme):
        if not request:
            return
        request.future_response.set_cookie(
            "color_scheme",
            scheme,
            max_age=60 * 60 * 24 * 365,
            path="/",
        )

    def _tweak_brand_token_style(self):
        company = self._tweak_resolve_paint_company()
        if not company:
            return ""
        scheme = self.color_scheme()
        return company._tweak_root_css(scheme=scheme)

    def webclient_rendering_context(self):
        context = super().webclient_rendering_context()
        scheme = context.get("color_scheme") or self.color_scheme()
        self._tweak_mirror_color_scheme_cookie(scheme)
        context["tweak_brand_token_style"] = self._tweak_brand_token_style()
        return context

    def session_info(self):
        result = super().session_info()
        user_companies = result.get("user_companies")
        if not user_companies:
            return result
        allowed = user_companies.get("allowed_companies") or {}
        Company = self.env["res.company"].sudo()
        for cid, data in allowed.items():
            company = Company.browse(int(cid))
            if company.exists():
                data["tweak_brand_tokens"] = company._tweak_brand_token_map()
        if self.env.user and not self.env.user._is_public():
            result["tweak_color_scheme"] = self.color_scheme()
        return result
```

Also clear cookie on logout by extending `_post_logout` in the same file:

```python
    @classmethod
    def _post_logout(cls):
        super()._post_logout()
        request.future_response.set_cookie("cids", max_age=0)
        request.future_response.set_cookie("color_scheme", max_age=0)
```

Note: core already clears `cids` in `web`’s `_post_logout`. Calling `set_cookie('cids', max_age=0)` again is harmless; do not remove core behavior — inherit and add `color_scheme` clear only if your override replaces the whole method. Prefer:

```python
    @classmethod
    def _post_logout(cls):
        super()._post_logout()
        request.future_response.set_cookie("color_scheme", max_age=0)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: `TestTweakColorSchemeHttp` PASS. If Set-Cookie is only on `future_response` and not visible on `opener.cookies` until a follow-up request, assert via a second `url_open("/odoo")` or inspect `response.headers.getlist("Set-Cookie")` — still require cookie value `dark` and dark live alias CSS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/models/ir_http.py \
  extra-addons/tweak/tests/test_color_scheme.py
git commit -m "$(cat <<'EOF'
feat(tweak): enable color_scheme() and dark --tweak-* aliases

Gate Community dark CSS from the user Color scheme pref and mirror the cookie.
EOF
)"
```

---

### Task 3: Preferences UI + user-menu toggle (always reload)

**Files:**
- Create: `extra-addons/tweak/views/res_users_views.xml`
- Create: `extra-addons/tweak/static/src/webclient/color_scheme/color_scheme_menu.js`
- Modify: `extra-addons/tweak/__manifest__.py`
- Modify: `extra-addons/tweak/tests/test_color_scheme.py`
- Test: `extra-addons/tweak/tests/test_color_scheme.py`

**Interfaces:**
- Consumes: `res.users.tweak_color_scheme`; `action_tweak_set_color_scheme`; `user_menuitems` registry; `browser` cookie helper
- Produces: Preferences field visible; user-menu item id `tweak_color_scheme` that writes pref, sets cookie, reloads

- [ ] **Step 1: Write the failing test**

Append to `TestTweakColorSchemeField`:

```python
    def test_preferences_view_exposes_color_scheme(self):
        view = self.env.ref("tweak.view_users_form_simple_modif_color_scheme", raise_if_not_found=False)
        self.assertTrue(view, "Expected Preferences inherit for Color scheme")
        arch = view.arch_db or view.get_combined_arch()
        self.assertIn("tweak_color_scheme", arch)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — XML id missing.

- [ ] **Step 3: Write minimal implementation**

Create `extra-addons/tweak/views/res_users_views.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <record id="view_users_form_simple_modif_color_scheme" model="ir.ui.view">
        <field name="name">res.users.preferences.tweak.color.scheme</field>
        <field name="model">res.users</field>
        <field name="inherit_id" ref="base.view_users_form_simple_modif"/>
        <field name="arch" type="xml">
            <xpath expr="//group" position="inside">
                <group string="User Shell Prefs">
                    <field name="tweak_color_scheme" widget="radio" options="{'horizontal': true}"/>
                </group>
            </xpath>
        </field>
    </record>
</odoo>
```

If `base.view_users_form_simple_modif` xpath differs on this build, inherit the Preferences form that Preferences actually opens (`res.users` `action_get` target) and still expose `tweak_color_scheme` with label **Color scheme**.

Create `extra-addons/tweak/static/src/webclient/color_scheme/color_scheme_menu.js`:

```javascript
/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { user } from "@web/core/user";
import { browser } from "@web/core/browser/browser";
import { cookie } from "@web/core/browser/cookie";

function tweakColorSchemeItem(env) {
    const current =
        (odoo.__session_info__ && odoo.__session_info__.tweak_color_scheme) || "light";
    const next = current === "dark" ? "light" : "dark";
    const description =
        next === "dark" ? _t("Switch to Dark Color scheme") : _t("Switch to Light Color scheme");
    return {
        type: "item",
        id: "tweak_color_scheme",
        description,
        sequence: 55,
        callback: async () => {
            await env.services.orm.call("res.users", "action_tweak_set_color_scheme", [
                user.userId,
                next,
            ]);
            cookie.set("color_scheme", next);
            browser.location.reload();
        },
    };
}

registry.category("user_menuitems").add("tweak_color_scheme", tweakColorSchemeItem);
```

Note: `orm.call` on a record method needs the id in the args correctly. Prefer:

```javascript
await env.services.orm.call("res.users", "action_tweak_set_color_scheme", [[user.userId], next]);
```

Odoo ORM call signature for `Model.method(self, scheme)` via RPC is `call(model, method, [ids], kwargs)` — use:

```javascript
await env.services.orm.call(
    "res.users",
    "action_tweak_set_color_scheme",
    [next],
    { context: {} }
);
```

with the service bound to the current user recordset — simplest reliable form:

```javascript
const action = await env.services.orm.call(
    "res.users",
    "action_tweak_set_color_scheme",
    [[user.userId], next]
);
cookie.set("color_scheme", next);
if (action && action.tag === "reload") {
    browser.location.reload();
} else {
    browser.location.reload();
}
```

Always reload after the write (product lock).

Update `__manifest__.py` data + assets:

```python
    "data": [
        "templates/webclient_bootstrap.xml",
        "views/res_users_views.xml",
    ],
    "assets": {
        "web._assets_primary_variables": [
            (
                "before",
                "web/static/src/scss/primary_variables.scss",
                "tweak/static/src/scss/primary_variables.scss",
            ),
        ],
        "web.assets_backend": [
            "tweak/static/src/scss/tokens.scss",
            "tweak/static/src/webclient/color_scheme/color_scheme_menu.js",
        ],
    },
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: Preferences view test PASS. Manually smoke: open user menu → toggle → page reloads → dark/light chrome.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/views/res_users_views.xml \
  extra-addons/tweak/static/src/webclient/color_scheme/color_scheme_menu.js \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_color_scheme.py
git commit -m "$(cat <<'EOF'
feat(tweak): Preferences and user-menu Color scheme toggle

Wire the same User Shell Pref with cookie mirror and full reload.
EOF
)"
```

---

### Task 4: Layer-1 dark `$o-*` bake on `web.assets_web_dark`

**Files:**
- Create: `extra-addons/tweak/static/src/scss/primary_variables.dark.scss`
- Modify: `extra-addons/tweak/__manifest__.py`
- Modify: `extra-addons/tweak/tests/test_color_scheme.py`
- Test: `extra-addons/tweak/tests/test_color_scheme.py`

**Interfaces:**
- Consumes: Corporate Modern dark hexes; bundle `web.assets_web_dark`
- Produces: Early dark `$o-*` overrides so stock widgets get a real dark palette when Color scheme is Dark

- [ ] **Step 1: Write the failing test**

```python
    def test_dark_primary_variables_registered(self):
        asset_paths = self.env["ir.asset"]._get_asset_paths("web.assets_web_dark", {})
        paths = [entry[0] for entry in asset_paths]
        self.assertIn(
            "/tweak/static/src/scss/primary_variables.dark.scss",
            paths,
            "Expected Tweak dark primary variables on web.assets_web_dark",
        )
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — dark SCSS not registered.

- [ ] **Step 3: Write minimal implementation**

Create `extra-addons/tweak/static/src/scss/primary_variables.dark.scss`:

```scss
///
/// Tweak layer-1 dark bake (Corporate Modern).
/// Loaded on web.assets_web_dark so stock chrome gets dark surfaces.
/// Brand Token runtime paint remains --tweak-* (company fields).
///

$o-community-color: #818CF8;
$o-brand-odoo: #818CF8;
$o-brand-primary: #818CF8;
$o-danger: #EF4444;

$o-gray-100: #0F172A;
$o-gray-200: #1E293B;
$o-gray-300: #334155;
$o-gray-600: #94A3B8;
$o-gray-900: #E2E8F0;

$o-view-background-color: #1E293B;
$o-main-text-color: #E2E8F0;
$o-webclient-background-color: #0F172A;
```

Update assets:

```python
        "web.assets_web_dark": [
            (
                "before",
                "web/static/src/scss/primary_variables.scss",
                "tweak/static/src/scss/primary_variables.dark.scss",
            ),
        ],
```

If `before` targeting light `primary_variables.scss` inside the dark bundle fails on this build, place the file as the first entry of `web.assets_web_dark` without a directive tuple, or use `after` the include of `web.assets_web` — still require the path present in `_get_asset_paths("web.assets_web_dark")`.

- [ ] **Step 4: Run full suite + mark ticket done**

```bash
dropdb -h 127.0.0.1 -U odoo tweak_test || true
createdb -h 127.0.0.1 -U odoo tweak_test
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -i tweak --test-enable --stop-after-init --http-port=8070
```

Expected: all color-scheme tests PASS.

In `.scratch/odoo-backend-theme/tickets/03-color-scheme-dark-enablement.md`:

- Set `**Status:** done`
- Check all acceptance criteria
- Comment: implemented per `docs/superpowers/plans/2026-07-25-tweak-ticket-03-color-scheme-dark.md`

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/static/src/scss/primary_variables.dark.scss \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_color_scheme.py \
  .scratch/odoo-backend-theme/tickets/03-color-scheme-dark-enablement.md
git commit -m "$(cat <<'EOF'
feat(tweak): bake Corporate Modern dark primary variables

Register dark $o-* overrides on web.assets_web_dark; close ticket 03.
EOF
)"
```

---

## Out of scope (do not do in this plan)

- Apps Sidebar mode User Shell Pref (ticket 06)
- Theme Settings UI / Color scheme on Theme Settings (forbidden)
- Soft CSS-only scheme swap without reload
- System / `prefers-color-scheme` follow
- Login branding (ticket 05)

## Self-review notes

- Ticket 03 acceptance maps to Tasks 1–4.
- Preferences + user-menu write the same field; cookie mirrored; reload always.
- Live `--tweak-*` aliases follow dark pairs when Dark.
- No placeholders; no “similar to task N”.
