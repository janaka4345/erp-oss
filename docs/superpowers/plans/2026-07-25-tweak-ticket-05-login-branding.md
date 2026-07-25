# Tweak Ticket 05 — Light-touch login branding Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** On the next full login page load, show the company logo route, company Favicon via `web.layout` `x_icon`, and login-scoped CSS variables for Primary/Background Brand Tokens — without replacing stock login markup or touching the backend `$o-*` pipeline.

**Architecture:** Inherit `web.login_layout` to emit a tiny `<style id="tweak_login_brand">` from `request.env.company` light Brand Tokens (login is always light-touch; no Color scheme on the public login page). Inherit `web.layout` to set `x_icon` from `/web/image/res.company/<id>/tweak_favicon` when the Binary is set. Keep the existing `/web/binary/company_logo` `<img>`. Assert with `HttpCase` on `/web/login` HTML.

**Tech Stack:** Odoo 19 Community QWeb (`web.login_layout`, `web.layout`), company Binary fields from ticket 02, `HttpCase`

## Global Constraints

- Technical module name: `tweak` → `extra-addons/tweak/`
- Apps display name: **Tweak**; summary: `Community backend theme — branding, shell, and Theme Settings`
- Depends on Community `web` only; `excludes`: `web_enterprise`; no MuK packages
- Clean-room: inspired by MuK asset *seams*, never copy MuK module code
- No MuK-style `ir.attachment` + `ir.asset` SCSS replace for Brand Tokens (ADR 0002)
- Product language: [CONTEXT.md](../../../CONTEXT.md); map: [2026-07-25-tweak-full-module-map-design.md](../specs/2026-07-25-tweak-full-module-map-design.md); ticket: [.scratch/odoo-backend-theme/tickets/05-login-branding.md](../../../.scratch/odoo-backend-theme/tickets/05-login-branding.md)
- Always pass `--addons-path=addons,extra-addons`
- Test DB pattern: `./odoo-bin -d tweak_test --addons-path=addons,extra-addons --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo -i/-u tweak --test-enable --stop-after-init --http-port=8070`
- Login branding applies on the **next full login page load** only (no soft-apply / cross-tab push)
- Frontend Bootstrap `$primary` ≠ backend `$o-brand-primary` — login colors must use login-scoped CSS vars, not `_assets_primary_variables` alone
- Blocked by ticket 02 (Company Theme fields including Favicon Binary + Brand Tokens)
- Website module coexistence is best-effort; do not fight `website.login_layout` in v1

---

## File structure (ticket 05)

| Path | Responsibility |
|------|----------------|
| `extra-addons/tweak/templates/login_layout.xml` | Login-scoped CSS vars + favicon `x_icon` inherit |
| `extra-addons/tweak/static/src/login/login_brand.scss` | Optional scoped rules mapping vars onto `.bg-100` / `.btn-primary` |
| `extra-addons/tweak/__manifest__.py` | Register template + frontend SCSS |
| `extra-addons/tweak/tests/test_login_branding.py` | HttpCase on `/web/login` HTML |

### Login CSS variable contract

```css
.o_tweak_login {
  --tweak-login-primary: #6366F1;
  --tweak-login-background: #F8FAFC;
}
.o_tweak_login.bg-100,
.o_tweak_login .bg-100 {
  background-color: var(--tweak-login-background) !important;
}
.o_tweak_login .btn-primary {
  background-color: var(--tweak-login-primary);
  border-color: var(--tweak-login-primary);
}
```

Values come from the public/default company `tweak_primary_light` and `tweak_background_light`.

---

### Task 1: Login-scoped Brand Token CSS on `web.login_layout`

**Files:**
- Create: `extra-addons/tweak/templates/login_layout.xml`
- Create: `extra-addons/tweak/static/src/login/login_brand.scss`
- Modify: `extra-addons/tweak/__manifest__.py`
- Create: `extra-addons/tweak/tests/test_login_branding.py`
- Modify: `extra-addons/tweak/tests/__init__.py`
- Test: `extra-addons/tweak/tests/test_login_branding.py`

**Interfaces:**
- Consumes: Ticket 02 `res.company.tweak_primary_light`, `tweak_background_light`; stock `web.login_layout` / company logo `<img>`
- Produces: `<style id="tweak_login_brand">` + body class `o_tweak_login`; stock card/form markup preserved

- [ ] **Step 1: Write the failing test**

Create `extra-addons/tweak/tests/test_login_branding.py`:

```python
import base64

from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestTweakLoginBranding(HttpCase):
    def test_login_page_contains_logo_route_and_login_css_vars(self):
        company = self.env.company
        company.write({
            "tweak_primary_light": "#AABBCC",
            "tweak_background_light": "#DDEEFF",
        })
        response = self.url_open("/web/login")
        self.assertEqual(response.status_code, 200)
        html = response.text
        self.assertIn("/web/binary/company_logo", html)
        self.assertIn('id="tweak_login_brand"', html)
        self.assertIn("--tweak-login-primary: #AABBCC;", html)
        self.assertIn("--tweak-login-background: #DDEEFF;", html)
        self.assertIn("o_tweak_login", html)
        # Stock login form preserved (light-touch)
        self.assertIn("oe_login_form", html)
        self.assertIn('name="login"', html)
```

Update `extra-addons/tweak/tests/__init__.py` to import `test_login_branding`.

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — `tweak_login_brand` style missing from login HTML.

- [ ] **Step 3: Write minimal implementation**

Create `extra-addons/tweak/templates/login_layout.xml`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <template id="tweak_login_layout_brand" inherit_id="web.login_layout">
        <xpath expr="//t[@t-set='body_classname']" position="attributes">
            <attribute name="t-value">'bg-100 o_tweak_login'</attribute>
        </xpath>
        <xpath expr="//t[@t-call='web.frontend_layout']" position="inside">
            <t t-set="head">
                <t t-out="head or None"/>
                <t t-set="tweak_login_company" t-value="request.env.company"/>
                <style id="tweak_login_brand">
:root, .o_tweak_login {
  --tweak-login-primary: <t t-esc="tweak_login_company.tweak_primary_light or '#6366F1'"/>;
  --tweak-login-background: <t t-esc="tweak_login_company.tweak_background_light or '#F8FAFC'"/>;
}
                </style>
            </t>
        </xpath>
    </template>
</odoo>
```

If setting `head` inside `frontend_layout` call is fragile on this build, prefer inheriting `web.frontend_layout` only when used from login, or inject the `<style>` as the first child of the login container:

```xml
    <template id="tweak_login_layout_brand" inherit_id="web.login_layout">
        <xpath expr="//div[contains(@class,'container')]" position="before">
            <t t-set="tweak_login_company" t-value="request.env.company"/>
            <style id="tweak_login_brand">
:root, body {
  --tweak-login-primary: <t t-esc="tweak_login_company.tweak_primary_light or '#6366F1'"/>;
  --tweak-login-background: <t t-esc="tweak_login_company.tweak_background_light or '#F8FAFC'"/>;
}
            </style>
        </xpath>
        <xpath expr="//t[@t-set='body_classname']" position="attributes">
            <attribute name="t-value">'bg-100 o_tweak_login'</attribute>
        </xpath>
    </template>
```

Create `extra-addons/tweak/static/src/login/login_brand.scss`:

```scss
.o_tweak_login {
  background-color: var(--tweak-login-background) !important;

  .o_database_list.bg-100,
  .card.bg-100 {
    background-color: var(--tweak-login-background) !important;
  }

  .oe_login_form .btn-primary {
    background-color: var(--tweak-login-primary);
    border-color: var(--tweak-login-primary);
  }
}
```

Update `__manifest__.py`:

```python
    "data": [
        "templates/webclient_bootstrap.xml",
        "templates/login_layout.xml",
        "views/res_users_views.xml",
        "views/res_config_settings_views.xml",
    ],
    "assets": {
        # ... existing backend / primary / dark assets ...
        "web.assets_frontend": [
            "tweak/static/src/login/login_brand.scss",
        ],
    },
```

Keep all previously registered assets from tickets 01–04; only add the frontend entry and login template path.

- [ ] **Step 4: Run test to verify it passes**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: `test_login_page_contains_logo_route_and_login_css_vars` PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/templates/login_layout.xml \
  extra-addons/tweak/static/src/login/login_brand.scss \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_login_branding.py \
  extra-addons/tweak/tests/__init__.py
git commit -m "$(cat <<'EOF'
feat(tweak): inject login-scoped Brand Token CSS vars

Keep stock login markup; paint primary/background from company light tokens.
EOF
)"
```

---

### Task 2: Favicon via `web.layout` `x_icon`

**Files:**
- Modify: `extra-addons/tweak/templates/login_layout.xml`
- Modify: `extra-addons/tweak/tests/test_login_branding.py`
- Test: `extra-addons/tweak/tests/test_login_branding.py`

**Interfaces:**
- Consumes: `res.company.tweak_favicon` Binary; core `web.layout` `x_icon`
- Produces: shortcut icon href `/web/image/res.company/<id>/tweak_favicon` when Binary set and `x_icon` unset

- [ ] **Step 1: Write the failing test**

Append to `TestTweakLoginBranding`:

```python
    def test_login_favicon_uses_company_binary_when_set(self):
        company = self.env.company
        # Minimal PNG 1x1
        png = base64.b64encode(
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
            b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        company.write({"tweak_favicon": png})
        response = self.url_open("/web/login")
        self.assertEqual(response.status_code, 200)
        html = response.text
        self.assertIn(
            f"/web/image/res.company/{company.id}/tweak_favicon",
            html,
        )
        self.assertIn('rel="shortcut icon"', html)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL — favicon still stock `/web/static/img/favicon.ico`.

- [ ] **Step 3: Write minimal implementation**

Add to `extra-addons/tweak/templates/login_layout.xml`:

```xml
    <template id="tweak_web_layout_favicon" inherit_id="web.layout">
        <xpath expr="//link[@rel='shortcut icon']" position="attributes">
            <attribute name="t-att-href">
                x_icon or (
                    '/web/image/res.company/%s/tweak_favicon' % request.env.company.id
                    if request.env.company.tweak_favicon else '/web/static/img/favicon.ico'
                )
            </attribute>
        </xpath>
    </template>
```

QWeb attribute expressions can be awkward. Prefer the MuK-shaped `t-set` pattern:

```xml
    <template id="tweak_web_layout_favicon" inherit_id="web.layout">
        <xpath expr="//head" position="inside">
            <t t-if="not x_icon and request.env.company and request.env.company.tweak_favicon">
                <t t-set="x_icon" t-value="'/web/image/res.company/%s/tweak_favicon' % request.env.company.id"/>
            </t>
        </xpath>
    </template>
```

Because `x_icon` is read on the existing `<link>` earlier in the same head, set it **before** the link. Use:

```xml
    <template id="tweak_web_layout_favicon" inherit_id="web.layout">
        <xpath expr="//link[@rel='shortcut icon']" position="before">
            <t t-if="not x_icon and request.env.company.sudo().tweak_favicon">
                <t t-set="x_icon" t-value="'/web/image/res.company/%s/tweak_favicon' % request.env.company.id"/>
            </t>
        </xpath>
    </template>
```

Preserve `x_icon or …` so website (or others) still win when they set `x_icon` earlier.

- [ ] **Step 4: Run test to verify it passes**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: favicon test PASS. Also re-check logo/CSS-var test still PASS.

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/templates/login_layout.xml \
  extra-addons/tweak/tests/test_login_branding.py
git commit -m "$(cat <<'EOF'
feat(tweak): wire company Favicon into web.layout x_icon

Login and other layout pages pick up tweak_favicon when set.
EOF
)"
```

---

### Task 3: Confirm next-load-only apply + close ticket 05

**Files:**
- Modify: `extra-addons/tweak/tests/test_login_branding.py`
- Modify: `.scratch/odoo-backend-theme/tickets/05-login-branding.md`

**Interfaces:**
- Consumes: ORM write of Brand Tokens / favicon; HttpCase second fetch of `/web/login`
- Produces: Proof that updated values appear on a subsequent full login GET (the only apply path)

- [ ] **Step 1: Write the failing test**

```python
    def test_login_branding_updates_on_next_full_load(self):
        company = self.env.company
        company.write({
            "tweak_primary_light": "#111111",
            "tweak_background_light": "#222222",
        })
        first = self.url_open("/web/login").text
        self.assertIn("--tweak-login-primary: #111111;", first)
        company.write({
            "tweak_primary_light": "#333333",
            "tweak_background_light": "#444444",
        })
        second = self.url_open("/web/login").text
        self.assertIn("--tweak-login-primary: #333333;", second)
        self.assertIn("--tweak-login-background: #444444;", second)
        self.assertNotIn("--tweak-login-primary: #111111;", second)
```

- [ ] **Step 2: Run test to verify it fails or passes**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: PASS with Task 1 inject reading company fields at render time. If FAIL due to template caching of literals, switch the style block to call a Python helper:

```python
# on res.company
def _tweak_login_brand_css(self):
    self.ensure_one()
    primary = self.tweak_primary_light or "#6366F1"
    background = self.tweak_background_light or "#F8FAFC"
    return (
        f":root, body {{ --tweak-login-primary: {primary}; "
        f"--tweak-login-background: {background}; }}"
    )
```

and in QWeb: `<t t-out="request.env.company._tweak_login_brand_css()"/>`.

- [ ] **Step 3: Implement helper if needed**

Add `_tweak_login_brand_css` to `extra-addons/tweak/models/res_company.py` and simplify the login template to:

```xml
<style id="tweak_login_brand">
    <t t-out="request.env.company._tweak_login_brand_css()"/>
</style>
```

- [ ] **Step 4: Run full suite + mark ticket done**

```bash
dropdb -h 127.0.0.1 -U odoo tweak_test || true
createdb -h 127.0.0.1 -U odoo tweak_test
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -i tweak --test-enable --stop-after-init --http-port=8070
```

Expected: all login branding tests PASS.

In `.scratch/odoo-backend-theme/tickets/05-login-branding.md`:

- Set `**Status:** done`
- Check all acceptance criteria boxes
- Append under `## Comments`:

```markdown
- 2026-07-25: Implemented light-touch login branding per plan docs/superpowers/plans/2026-07-25-tweak-ticket-05-login-branding.md.
```

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak/templates/login_layout.xml \
  extra-addons/tweak/models/res_company.py \
  extra-addons/tweak/tests/test_login_branding.py \
  .scratch/odoo-backend-theme/tickets/05-login-branding.md
git commit -m "$(cat <<'EOF'
test(tweak): assert login branding on next full load

Close ticket 05 — logo route, favicon x_icon, and login-scoped CSS vars.
EOF
)"
```

---

## Out of scope (do not do in this plan)

- Custom login layout / marketing landing
- Login as a Theme Settings Preview scene
- Soft-apply login branding without reload
- Backend shell / Home / Apps Sidebar changes
- Depending on `website` or fighting `website.login_layout`

## Self-review notes

- Ticket 05 acceptance maps to Tasks 1–3.
- Logo uses core binary route (no parallel field).
- Favicon uses company Binary + `web.layout` `x_icon`.
- Login colors are login-scoped CSS vars, separate from backend `$o-*`.
- Stock markup preserved; HttpCase asserts observable HTML.
- No TBD / placeholders.
