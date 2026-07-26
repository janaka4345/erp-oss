/** @odoo-module **/

import { Component, useState, useEffect, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { session } from "@web/session";
import { useDebounced } from "@web/core/utils/timing";
import { standardWidgetProps } from "@web/views/widgets/standard_widget_props";
import { buildPreviewCssVars, cssVarsToStyle } from "@tweak/webclient/theme_settings/preview_vars";

export class TweakThemePreview extends Component {
    static template = "tweak.ThemeSettingsPreview";
    static props = { ...standardWidgetProps };

    setup() {
        this.rootRef = useRef("previewRoot");
        this.state = useState({
            scene: "inapp",
            scheme: session.tweak_color_scheme || "light",
        });

        const applyVars = () => {
            const el = this.rootRef.el;
            if (!el) {
                return;
            }
            const vars = buildPreviewCssVars(this.props.record.data, this.state.scheme);
            el.setAttribute("style", cssVarsToStyle(vars));
            // Hard isolation: never touch document.documentElement live aliases
        };

        this.debouncedApply = useDebounced(applyVars, 120);

        useEffect(
            () => {
                this.debouncedApply();
            },
            () => [
                this.props.record.data,
                this.state.scheme,
                // depend on common draft keys so Resets re-drive preview
                this.props.record.data.tweak_primary_light,
                this.props.record.data.tweak_primary_dark,
                this.props.record.data.tweak_brand_light,
                this.props.record.data.tweak_brand_dark,
                this.props.record.data.tweak_destructive_light,
                this.props.record.data.tweak_destructive_dark,
                this.props.record.data.tweak_background_light,
                this.props.record.data.tweak_background_dark,
                this.props.record.data.tweak_surface_light,
                this.props.record.data.tweak_surface_dark,
                this.props.record.data.tweak_foreground_light,
                this.props.record.data.tweak_foreground_dark,
                this.props.record.data.tweak_sidebar_light,
                this.props.record.data.tweak_sidebar_dark,
                this.props.record.data.tweak_density,
                this.props.record.data.tweak_corner_radius,
                this.props.record.data.tweak_font_sans,
                this.props.record.data.tweak_font_serif,
                this.props.record.data.tweak_font_mono,
                this.props.record.data.tweak_home_background,
                this.props.record.data.tweak_logo,
            ]
        );
    }

    get isInapp() {
        return this.state.scene === "inapp";
    }

    get isHome() {
        return this.state.scene === "home";
    }

    setScene(scene) {
        this.state.scene = scene;
    }

    setScheme(scheme) {
        // Preview-only — do not rpc-write User Shell Prefs / cookies / reload
        this.state.scheme = scheme;
    }
}

export const tweakThemePreview = {
    component: TweakThemePreview,
    fieldDependencies: [
        { name: "tweak_primary_light", type: "char" },
        { name: "tweak_primary_dark", type: "char" },
        { name: "tweak_brand_light", type: "char" },
        { name: "tweak_brand_dark", type: "char" },
        { name: "tweak_destructive_light", type: "char" },
        { name: "tweak_destructive_dark", type: "char" },
        { name: "tweak_background_light", type: "char" },
        { name: "tweak_background_dark", type: "char" },
        { name: "tweak_surface_light", type: "char" },
        { name: "tweak_surface_dark", type: "char" },
        { name: "tweak_foreground_light", type: "char" },
        { name: "tweak_foreground_dark", type: "char" },
        { name: "tweak_sidebar_light", type: "char" },
        { name: "tweak_sidebar_dark", type: "char" },
        { name: "tweak_density", type: "selection" },
        { name: "tweak_corner_radius", type: "integer" },
        { name: "tweak_font_sans", type: "selection" },
        { name: "tweak_font_serif", type: "selection" },
        { name: "tweak_font_mono", type: "selection" },
        { name: "tweak_home_background", type: "binary" },
        { name: "tweak_logo", type: "binary" },
    ],
};

registry.category("view_widgets").add("tweak_theme_preview", tweakThemePreview);
