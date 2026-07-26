import { registry } from "@web/core/registry";

/**
 * Prototype-A visual checklist for Home Operator console (desktop).
 * Matches plan Step 7 vs home-launcher/?variant=A — automated subset.
 */
registry.category("web_tour.tours").add("tweak_home_operator_console_desktop", {
    url: "/odoo",
    steps: () => [
        {
            content: "Wait for backend NavBar",
            trigger: ".o_main_navbar",
        },
        {
            content: "Open Home via AppsMenu (hotkey h button)",
            trigger: ".o_navbar_apps_menu .o_tweak_home_toggle",
            run: "click",
        },
        {
            content: "Full-viewport Operator console is open",
            trigger: ".o_tweak_home",
        },
        {
            content: "Brand bar present",
            trigger: ".o_tweak_home_brandbar .o_tweak_home_brand_title",
        },
        {
            content: "Command filter with > prompt",
            trigger: ".o_tweak_home_command .o_tweak_home_command_prompt",
        },
        {
            content: "Glass plaques + mono tags (Signal rail is ::before on plaque)",
            trigger: ".o_tweak_home_tile .o_tweak_home_plaque",
        },
        {
            content: "Mono app tags present",
            trigger: ".o_tweak_home_tile .o_tweak_home_tag",
        },
        {
            content: "Filter narrows installed apps",
            trigger: ".o_tweak_home_command_input",
            run: "edit Settings",
        },
        {
            content: "Filtered tiles remain in the Operator grid",
            trigger: ".o_tweak_home_grid .o_tweak_home_tile",
        },
        {
            content: "Live --tweak-* tokens are on :root (Layer-3 paint)",
            trigger: ".o_tweak_home",
            run() {
                const primary = getComputedStyle(document.documentElement)
                    .getPropertyValue("--tweak-primary")
                    .trim();
                if (!primary) {
                    throw new Error("Expected --tweak-primary on :root while Home is open");
                }
            },
        },
        {
            content: "Dismiss Operator console (Escape closes Dropdown)",
            trigger: ".o_tweak_home",
            run() {
                document.activeElement?.blur();
                document.body.dispatchEvent(
                    new KeyboardEvent("keydown", { key: "Escape", bubbles: true })
                );
            },
        },
        {
            content: "Home overlay closed",
            trigger: "body:not(:has(.o_tweak_home))",
        },
    ],
});

registry.category("web_tour.tours").add("tweak_home_operator_console_mobile", {
    url: "/odoo",
    steps: () => [
        {
            content: "Wait for backend NavBar (isSmall viewport)",
            trigger: ".o_main_navbar .o_menu_toggle",
        },
        {
            content: "Open mobile AppsMenu / All apps",
            trigger: ".o_main_navbar .o_menu_toggle",
            run: "click",
        },
        {
            content: "Operator console mounts on Sidebar seam",
            trigger: ".o_tweak_home_mobile .o_tweak_home",
        },
        {
            content: "Explicit Brand-bar × is visible (not covered by systray)",
            trigger: ".o_tweak_home_mobile .o_tweak_home_close",
            run() {
                const btn = document.querySelector(".o_tweak_home_mobile .o_tweak_home_close");
                if (!btn) {
                    throw new Error("Close control missing");
                }
                const rect = btn.getBoundingClientRect();
                const midX = rect.left + rect.width / 2;
                const midY = rect.top + rect.height / 2;
                const top = document.elementFromPoint(midX, midY);
                if (!top || (!btn.contains(top) && top !== btn)) {
                    throw new Error(
                        `Close control covered at (${midX},${midY}); top element=${top && top.className}`
                    );
                }
            },
        },
        {
            content: "Click Brand-bar × to dismiss",
            trigger: ".o_tweak_home_mobile .o_tweak_home_close",
            run: "click",
        },
        {
            content: "Mobile Operator console closed",
            trigger: "body:not(:has(.o_tweak_home_mobile .o_tweak_home))",
        },
    ],
});
