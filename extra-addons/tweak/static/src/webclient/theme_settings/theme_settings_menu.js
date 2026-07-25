/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";

function tweakThemeSettingsItem(env) {
    return {
        type: "item",
        id: "tweak_theme_settings",
        description: _t("Theme Settings"),
        sequence: 45,
        callback: () => {
            // Opens General Settings; admin selects the Backend Theme app tab.
            // Separate from the Color scheme user-menu toggle (ticket 03).
            env.services.action.doAction("base_setup.action_general_configuration");
        },
    };
}

registry.category("user_menuitems").add("tweak_theme_settings", tweakThemeSettingsItem);
