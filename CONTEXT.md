# Tweak (Backend Theme)

Product language for the Community backend theme **Tweak**. Implementation details live in tickets and ADRs, not here.

## Language

**Tweak**:
The installable Odoo Community Backend Theme product (technical module `tweak`) that restyles the web client (Home, shell, views) and exposes Theme Settings.
_Avoid_: MuK theme, Enterprise theme, website theme, corporate_backend_theme

**Backend Theme**:
The product category — a Community webclient theme with branding and Theme Settings. The concrete product in this effort is **Tweak**.
_Avoid_: using “Backend Theme” as the Apps display name

**Theme Settings**:
The admin configuration surface (General Settings block + user-menu link) for Company Theme branding and layout — not User Shell Prefs.
_Avoid_: Theme editor, design-token editor, SCSS editor, Preferences (for personal shell)

**Theme Settings Preview**:
The embedded miniature mock inside Theme Settings that paints draft Company Theme values (Home | In-app scenes, preview-only Light|Dark) without changing the live session shell or User Shell Prefs.
_Avoid_: live session paint from drafts, soft-apply preview, Theme Settings Color scheme writer, full dashboard collage in the rail

**Home**:
The full-screen app launcher showing installed apps only as wrapping glass instrument plaques (Signal live rail, JetBrains Mono tags) with a command-strip filter, on paper Brand Token background (optional company image).
_Avoid_: Apps menu (ambiguous with the Apps install module), home menu (stock Odoo jargon only), dark screenshot-only stage as the product default, centered SaaS search pill

**Apps Sidebar**:
The persistent left navigation listing installed apps while working inside an app; modes Expanded (labeled Soft SaaS dock), Collapsed (icon-only rail; hover ↔ + panel-expand icon), or Hidden.
_Avoid_: App drawer, dock (alone), always-expanded-only rail, using ↔ as the collapse/expand button glyph, Sidebar Type

**Company Theme**:
Branding and layout owned by the company (colors, logo, favicon, fonts, density, corner radius, Home background) — not Apps Sidebar mode or Color scheme.
_Avoid_: Database theme, global theme (unless meaning company-wide within one company), company sidebar default, company color scheme

**User Shell Pref**:
A v1 per-user shell override: Apps Sidebar mode (Expanded, Collapsed, or Hidden) and/or Color scheme (Light or Dark), set in Preferences (canonical) with chrome or user-menu writers for the same prefs.
_Avoid_: User theme, personal theme, Sidebar Type, putting shell prefs on Theme Settings

**Color scheme**:
The user’s Light or Dark appearance preference for the backend webclient (User Shell Pref; default Light).
_Avoid_: Dark mode (as the product name), theme mode, System/OS follow, company color scheme

**Brand Tokens**:
The curated set of colors and identity values admins can change per company; finer surfaces stay fixed from the design guide. Painted on Tweak-owned chrome from the active company; edited for the company selected in Theme Settings.
_Avoid_: All CSS variables, full token set, database-global color SCSS as Company Theme

**Font allowlist**:
The fixed set of sans/serif/mono families bundled in Tweak that Company Theme font pickers may choose from (defaults Inter, Merriweather, and JetBrains Mono).
_Avoid_: Google Fonts picker, arbitrary upload, CDN font loading, full Google catalog

**Density**:
A Company Theme spacing preset (Compact, Comfortable, or Spacious) that sets backend chrome and curated-view padding.
_Avoid_: Spacer slider, layout density, compact mode (as a user preference)

**Corner radius**:
A Company Theme border-roundness value (presets plus optional px) applied across shell and curated views.
_Avoid_: Border radius token editor, card radius (as a separate control)

