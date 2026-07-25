# Tweak Ticket 01 — Scaffold + Corporate Modern defaults Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship an installable clean-room Odoo 19 Community module `tweak` that bakes Corporate Modern light `$o-*` defaults into `web._assets_primary_variables`, with hybrid top-level package seams for later tickets.

**Architecture:** One monolith under `extra-addons/tweak/`. Ticket 01 only registers layer-1 light SCSS (before stock `primary_variables.scss`) and empty Odoo top-level packages. No company Brand Tokens, dark bundle, shell JS, or Theme Settings yet — those are tickets 02+.

**Tech Stack:** Odoo 19 Community, Python module packaging, libsass `$o-*` overrides, `TransactionCase` (`post_install`)

## Global Constraints

- Technical module name: `tweak` → `extra-addons/tweak/`
- Apps display name: **Tweak**; summary: `Community backend theme — branding, shell, and Theme Settings`
- Depends on Community `web` only; `excludes`: `web_enterprise`; no MuK packages
- Clean-room: inspired by MuK asset *seams*, never copy MuK module code
- No MuK-style `ir.attachment` + `ir.asset` SCSS replace for colors
- Hybrid scaffold: create top-level `models/`, `views/`, `templates/`, `tests/`, `static/src/scss/`, `static/src/webclient/` — do **not** create feature leaves (`home/`, `apps_sidebar/`, `fonts/`, dark SCSS, model modules)
- Product language: [CONTEXT.md](../../../CONTEXT.md); map: [2026-07-25-tweak-full-module-map-design.md](../specs/2026-07-25-tweak-full-module-map-design.md); ticket: [.scratch/odoo-backend-theme/tickets/01-tweak-scaffold-corporate-modern.md](../../../.scratch/odoo-backend-theme/tickets/01-tweak-scaffold-corporate-modern.md)
- Always pass `--addons-path=addons,extra-addons` (stock `startup_readme.md` examples omit `extra-addons` — do not copy that omission)

---

## File structure (ticket 01)

| Path | Responsibility |
|------|----------------|
| `extra-addons/tweak/__manifest__.py` | Module metadata + light primary-variables asset registration |
| `extra-addons/tweak/__init__.py` | Import `models` package (empty for now) |
| `extra-addons/tweak/models/__init__.py` | Empty models package (parking spot) |
| `extra-addons/tweak/views/.gitkeep` | Parking spot for XML views |
| `extra-addons/tweak/templates/.gitkeep` | Parking spot for QWeb |
| `extra-addons/tweak/static/description/index.html` | Minimal Apps listing blurb |
| `extra-addons/tweak/static/src/scss/primary_variables.scss` | Layer-1 Corporate Modern light `$o-*` bake |
| `extra-addons/tweak/static/src/webclient/.gitkeep` | Parking spot for later shell JS/SCSS |
| `extra-addons/tweak/tests/__init__.py` | Test package |
| `extra-addons/tweak/tests/test_scaffold.py` | Install + asset registration + no color-replace attachments |

---

### Task 1: Installable module skeleton (no SCSS yet)

**Files:**
- Create: `extra-addons/tweak/__manifest__.py`
- Create: `extra-addons/tweak/__init__.py`
- Create: `extra-addons/tweak/models/__init__.py`
- Create: `extra-addons/tweak/views/.gitkeep`
- Create: `extra-addons/tweak/templates/.gitkeep`
- Create: `extra-addons/tweak/static/description/index.html`
- Create: `extra-addons/tweak/static/src/webclient/.gitkeep`
- Create: `extra-addons/tweak/tests/__init__.py`
- Create: `extra-addons/tweak/tests/test_scaffold.py`
- Test: `extra-addons/tweak/tests/test_scaffold.py`

**Interfaces:**
- Consumes: Odoo module install / `ir.module.module`
- Produces: installable module technical name `tweak` with Apps name **Tweak** (no asset overrides yet)

- [ ] **Step 1: Write the failing test**

Create `extra-addons/tweak/tests/test_scaffold.py`:

```python
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestTweakScaffold(TransactionCase):
    def test_module_is_installed(self):
        module = self.env["ir.module.module"].search([("name", "=", "tweak")], limit=1)
        self.assertTrue(module, "tweak module record missing — is extra-addons on addons_path?")
        self.assertEqual(module.state, "installed")
        self.assertEqual(module.shortdesc, "Tweak")
```

Create `extra-addons/tweak/tests/__init__.py`:

```python
from . import test_scaffold
```

- [ ] **Step 2: Run test to verify it fails**

Run (Postgres from `docker compose up -d` if needed; use a disposable DB name):

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -i tweak --test-enable --stop-after-init --http-port=8070
```

Expected: FAIL or install error — module `tweak` not found / incomplete (no manifest yet), or test cannot load.

- [ ] **Step 3: Write minimal implementation**

`extra-addons/tweak/__manifest__.py`:

```python
{
    "name": "Tweak",
    "summary": "Community backend theme — branding, shell, and Theme Settings",
    "description": """
        Clean-room Odoo Community backend theme (Tweak).
        Ticket 01: installable scaffold + Corporate Modern light defaults.
    """,
    "version": "19.0.1.0.0",
    "category": "Themes/Backend",
    "license": "LGPL-3",
    "depends": ["web"],
    "excludes": ["web_enterprise"],
    "data": [],
    "assets": {},
    "installable": True,
    "application": False,
    "auto_install": False,
}
```

`extra-addons/tweak/__init__.py`:

```python
from . import models
```

`extra-addons/tweak/models/__init__.py`:

```python
# Company Theme / User Shell Pref models land in later tickets.
```

`extra-addons/tweak/static/description/index.html`:

```html
<section>
  <h2>Tweak</h2>
  <p>Community backend theme — branding, shell, and Theme Settings.</p>
</section>
```

Create empty parking files:

```bash
mkdir -p extra-addons/tweak/views extra-addons/tweak/templates \
  extra-addons/tweak/static/src/webclient
touch extra-addons/tweak/views/.gitkeep \
  extra-addons/tweak/templates/.gitkeep \
  extra-addons/tweak/static/src/webclient/.gitkeep
```

- [ ] **Step 4: Run test to verify it passes**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -i tweak --test-enable --stop-after-init --http-port=8070
```

Expected: install succeeds; `test_module_is_installed` PASS. (Drop/recreate `tweak_test` if a prior failed install left the DB dirty.)

- [ ] **Step 5: Commit**

```bash
git add extra-addons/tweak
git commit -m "$(cat <<'EOF'
feat(tweak): add installable module skeleton

Scaffold extra-addons/tweak with Apps metadata and empty package seams for later tickets.
EOF
)"
```

---

### Task 2: Corporate Modern light `$o-*` bake + asset registration tests

**Files:**
- Create: `extra-addons/tweak/static/src/scss/primary_variables.scss`
- Modify: `extra-addons/tweak/__manifest__.py`
- Modify: `extra-addons/tweak/tests/test_scaffold.py`
- Test: `extra-addons/tweak/tests/test_scaffold.py`

**Interfaces:**
- Consumes: Odoo bundle `web._assets_primary_variables`; stock `web/static/src/scss/primary_variables.scss` (`!default` vars)
- Produces: Manifest asset directive inserting Tweak SCSS **before** stock primary variables; Corporate Modern light hex baked into `$o-community-color`, `$o-brand-odoo`, `$o-brand-primary`, `$o-danger`, grays / view / text as below

**Corporate Modern light hex (from theme-guide research — bake only, not Brand Token fields):**

| Role | Hex | `$o-*` |
|------|-----|--------|
| Brand / Primary (Signal) | `#6366F1` | `$o-community-color`, `$o-brand-odoo`, `$o-brand-primary` |
| Destructive | `#EF4444` | `$o-danger` |
| Background (paper) | `#F8FAFC` | `$o-gray-100` (feeds `$o-webclient-background-color` in secondary) |
| Surface | `#FFFFFF` | `$o-view-background-color` |
| Foreground (ink) | `#1E293B` | `$o-gray-900` (feeds `$o-main-text-color`) |
| Border / muted ladder | `#D1D5DB`, `#E5E7EB`, `#6B7280` | `$o-gray-300`, `$o-gray-200`, `$o-gray-600` |

Do **not** add dark SCSS or `web.assets_web_dark` in this task.

- [ ] **Step 1: Write the failing tests**

Append to `TestTweakScaffold` in `extra-addons/tweak/tests/test_scaffold.py`:

```python
    def test_primary_variables_asset_is_registered(self):
        assets = self.env["ir.asset"].search(
            [
                ("path", "=", "tweak/static/src/scss/primary_variables.scss"),
                ("bundle", "=", "web._assets_primary_variables"),
            ]
        )
        self.assertTrue(
            assets,
            "Expected tweak primary_variables.scss on web._assets_primary_variables",
        )

    def test_no_muk_style_color_replace_attachments(self):
        """Ticket 01 must not introduce MuK-style color SCSS replaces."""
        replaces = self.env["ir.asset"].search(
            [
                ("directive", "=", "replace"),
                "|",
                ("path", "ilike", "tweak%"),
                ("target", "ilike", "tweak%"),
            ]
        )
        self.assertFalse(
            replaces,
            "Tweak must not use ir.asset replace for Brand Token colors",
        )
```

- [ ] **Step 2: Run tests to verify new ones fail**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: `test_module_is_installed` PASS; `test_primary_variables_asset_is_registered` FAIL (no asset yet).

- [ ] **Step 3: Write minimal SCSS + manifest assets**

Create `extra-addons/tweak/static/src/scss/primary_variables.scss`:

```scss
///
/// Tweak layer-1 light bake (Corporate Modern).
/// Loaded BEFORE web/static/src/scss/primary_variables.scss so stock
/// `!default` assignments keep these values.
/// Brand Token runtime CSS vars are ticket 02 — do not add them here.
///

// Brand / Primary (Signal)
$o-community-color: #6366F1;
$o-brand-odoo: #6366F1;
$o-brand-primary: #6366F1;

// Destructive
$o-danger: #EF4444;

// Gray ladder → paper background via secondary $o-webclient-background-color
$o-gray-100: #F8FAFC;
$o-gray-200: #E5E7EB;
$o-gray-300: #D1D5DB;
$o-gray-600: #6B7280;
$o-gray-900: #1E293B;

// Surface + ink (primary_variables !default consumers)
$o-view-background-color: #FFFFFF;
$o-main-text-color: #1E293B;
```

Update `assets` in `extra-addons/tweak/__manifest__.py`:

```python
    "assets": {
        "web._assets_primary_variables": [
            (
                "before",
                "web/static/src/scss/primary_variables.scss",
                "tweak/static/src/scss/primary_variables.scss",
            ),
        ],
    },
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -u tweak --test-enable --stop-after-init --http-port=8070
```

Expected: all three tests PASS.

If `ir.asset` rows use a different `path` form on this build (e.g. leading `/`), print `search_read` of matching assets and align the domain — still require the tweak SCSS on `web._assets_primary_variables` and **no** `directive=replace` color hooks.

- [ ] **Step 5: Manual chrome check (optional but recommended)**

```bash
./odoo-bin -d odoo_dev --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -i tweak --http-port=8069
```

Open the backend: navbar / primary buttons should read indigo `#6366F1`, not stock purple `#71639e`.

- [ ] **Step 6: Commit**

```bash
git add extra-addons/tweak/static/src/scss/primary_variables.scss \
  extra-addons/tweak/__manifest__.py \
  extra-addons/tweak/tests/test_scaffold.py
git commit -m "$(cat <<'EOF'
feat(tweak): bake Corporate Modern light primary variables

Register layer-1 $o-* overrides before stock primary_variables so stock chrome picks up Signal indigo and paper surfaces.
EOF
)"
```

---

### Task 3: Uninstall cleanliness + close ticket 01

**Files:**
- Modify: `extra-addons/tweak/tests/test_scaffold.py`
- Modify: `.scratch/odoo-backend-theme/tickets/01-tweak-scaffold-corporate-modern.md` (status / checkboxes only)

**Interfaces:**
- Consumes: `ir.module.module.button_immediate_uninstall()`; `ir.asset` rows for `tweak/%`
- Produces: Proof that uninstall removes Tweak static asset registrations; ticket 01 marked done

- [ ] **Step 1: Write the failing uninstall test**

Add to `TestTweakScaffold` (keep it last — it uninstalls the module in this DB):

```python
    def test_uninstall_removes_tweak_assets(self):
        module = self.env["ir.module.module"].search([("name", "=", "tweak")], limit=1)
        self.assertEqual(module.state, "installed")
        module.button_immediate_uninstall()
        self.assertEqual(
            module.state,
            "uninstalled",
            "tweak should be uninstalled after button_immediate_uninstall",
        )
        leftover = self.env["ir.asset"].search(
            [("path", "ilike", "tweak/%")]
        )
        self.assertFalse(
            leftover,
            "Uninstall must remove tweak ir.asset rows (no broken hooks)",
        )
```

Note: no `uninstall_hook` is required in ticket 01 — Tweak does not create MuK color attachments; manifest assets are enough for Odoo to clean up.

- [ ] **Step 2: Run the full tweak test suite**

Prefer a **fresh** DB so earlier tests see `installed` state before this uninstall test runs (Odoo test order is not a public API guarantee). Safest:

```bash
dropdb -h 127.0.0.1 -U odoo tweak_test || true
createdb -h 127.0.0.1 -U odoo tweak_test
./odoo-bin -d tweak_test --addons-path=addons,extra-addons \
  --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo \
  -i tweak --test-enable --stop-after-init --http-port=8070
```

Expected: all tests PASS. If `button_immediate_uninstall` is unsupported in this TransactionCase context on your build, fall back to documenting a manual Apps uninstall check and assert only `test_no_muk_style_color_replace_attachments` for the “no broken hooks” criterion — do not add a fake uninstall_hook.

- [ ] **Step 3: Mark ticket 01 complete**

In `.scratch/odoo-backend-theme/tickets/01-tweak-scaffold-corporate-modern.md`:

- Set `**Status:** done` (or `resolved` if you prefer tracker consistency with wayfinder — use `done` for build tickets).
- Check all acceptance criteria boxes.
- Append under `## Comments`:

```markdown
- YYYY-MM-DD: Implemented scaffold + Corporate Modern light `$o-*` bake per plan docs/superpowers/plans/2026-07-25-tweak-ticket-01-scaffold.md.
```

- [ ] **Step 4: Commit**

```bash
git add extra-addons/tweak/tests/test_scaffold.py \
  .scratch/odoo-backend-theme/tickets/01-tweak-scaffold-corporate-modern.md
git commit -m "$(cat <<'EOF'
test(tweak): assert uninstall clears scaffold assets

Close ticket 01 — installable Tweak with Corporate Modern light defaults.
EOF
)"
```

---

## Out of scope (do not do in this plan)

- Company Brand Token fields / bootstrap CSS var inject (ticket 02)
- Dark bundle / Color scheme (ticket 03)
- Theme Settings, fonts, login, Home, Apps Sidebar, Preview, view polish (04–09)
- Copying files from `reference-only/muk_*`

## Self-review notes

- Ticket 01 acceptance criteria map to Tasks 1–3.
- Full-module map hybrid scaffold covered (tops only; no feature leaves).
- No placeholders; hex values and commands are concrete.
- Manifest asset tuple uses Odoo’s `before` directive matching MuK’s seam choice without MuK code.
