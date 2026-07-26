# 08 — Theme Settings Preview (draft mock + isolation)

**What to build:** Inside Theme Settings, a sticky Soft dock Preview rail shows draft Company Theme values as Home | In-app miniatures with preview-only Light|Dark. Drafts never paint the live session shell or write User Shell Prefs. Visual acceptance matches theme-settings-preview prototype variant B (~50dvw).

**Blocked by:** 04 — Theme Settings editor + resets + save/apply; 06 — Soft SaaS Apps Sidebar + Apps Sidebar mode pref; 07 — Home Operator console

**Status:** done

- [x] Preview is a `view_widgets` OWL widget inside the Theme Settings `<app>` (not a client action); drafts via form record data; sticky rail CSS (~50dvw Soft dock card; collapses above Save on narrow)
- [x] Drivers: all Company Theme fields; no User Shell Prefs
- [x] Scenes Home | In-app (default In-app); In-app = Soft SaaS Expanded + thin `screen.png` vernacular stub; Login is not a scene
- [x] Preview-only Light|Dark defaults to admin’s current Color scheme and does not write User Shell Prefs or reload the session
- [x] Updates on draft changes (short debounce for hex typing) and after Resets; Save does not gate Preview
- [x] Drafts never paint the live session shell (isolation from Brand Token paint contract)
- [x] Tests lock Preview isolation: draft edits do not mutate user Color scheme or live company CSS vars
- [ ] Manual/browser check against theme-settings-preview prototype B

## Parent

[spec.md](../spec.md)

## Comments

- 2026-07-26: Theme Settings Preview isolation + Soft dock per plan docs/superpowers/plans/2026-07-25-tweak-ticket-08-theme-settings-preview.md. Engineering delivered at `96a1c4651`. Manual Soft dock visual acceptance (prototype B browser checklist) remains open.
