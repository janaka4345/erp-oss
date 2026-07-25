# 08 — Theme Settings Preview (draft mock + isolation)

**What to build:** Inside Theme Settings, a sticky Soft dock Preview rail shows draft Company Theme values as Home | In-app miniatures with preview-only Light|Dark. Drafts never paint the live session shell or write User Shell Prefs. Visual acceptance matches theme-settings-preview prototype variant B (~50dvw).

**Blocked by:** 04 — Theme Settings editor + resets + save/apply; 06 — Soft SaaS Apps Sidebar + Apps Sidebar mode pref; 07 — Home Operator console

**Status:** ready-for-agent

- [ ] Preview is a `view_widgets` OWL widget inside the Theme Settings `<app>` (not a client action); drafts via form record data; sticky rail CSS (~50dvw Soft dock card; collapses above Save on narrow)
- [ ] Drivers: all Company Theme fields; no User Shell Prefs
- [ ] Scenes Home | In-app (default In-app); In-app = Soft SaaS Expanded + thin `screen.png` vernacular stub; Login is not a scene
- [ ] Preview-only Light|Dark defaults to admin’s current Color scheme and does not write User Shell Prefs or reload the session
- [ ] Updates on draft changes (short debounce for hex typing) and after Resets; Save does not gate Preview
- [ ] Drafts never paint the live session shell (isolation from Brand Token paint contract)
- [ ] Tests lock Preview isolation: draft edits do not mutate user Color scheme or live company CSS vars
- [ ] Manual/tour check against theme-settings-preview prototype B

## Parent

[spec.md](../spec.md)

## Comments
