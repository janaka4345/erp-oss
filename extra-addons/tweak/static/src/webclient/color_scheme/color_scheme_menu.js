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
            await env.services.orm.call(
                "res.users",
                "action_tweak_set_color_scheme",
                [[user.userId], next]
            );
            cookie.set("color_scheme", next);
            browser.location.reload(); // always reload after write (product lock)
        },
    };
}

registry.category("user_menuitems").add("tweak_color_scheme", tweakColorSchemeItem);
