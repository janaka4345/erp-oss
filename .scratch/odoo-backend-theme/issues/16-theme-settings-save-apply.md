# Theme Settings save vs soft-apply

Type: grilling
Status: resolved
Blocked by: 05, 15

## Question

After Theme Settings save, must the admin hard-refresh the browser for Brand Tokens / fonts / Density / Corner radius / binaries to paint, or can v1 soft-apply from updated `session_info` (or equivalent) without a full reload — and does the answer differ for backend chrome vs login?

## Answer

**No soft-apply in v1** for post-save real shell. Apply reuses bootstrap first paint (same posture as Color scheme / company switch).

| Case | Apply |
|------|--------|
| **Save** or **Reset** (colors / layout / images), Settings company = **active** company | Full-page webclient reload after successful write |
| **Save** or **Reset**, Settings company ≠ active | Persist only; live shell unchanged until that company becomes active |
| **Login** (any company just saved) | Next full login page load only — no soft-apply, no cross-tab push |

Resets follow the same rule as Save. Theme Settings Preview remains draft-mock only ([Theme Settings live preview UX](17-theme-settings-live-preview-ux.md)).

## Comments

- Graduated from map fog after [Curated Theme Settings field inventory](05-theme-settings-field-inventory.md).
- Company switch already full-page reloads ([Backend Brand Token CSS injection seam](15-backend-brand-token-css-injection.md)); save-in-place may still need its own rule.
- Draft-time **Theme Settings Preview** is separate — [Theme Settings live preview UX](17-theme-settings-live-preview-ux.md); this ticket is post-save real-shell / login apply only.
- 2026-07-25: claimed; grilled active-company reload → non-active persist-only → login next-load → resets same as Save. Human confirmed package; resolved.
