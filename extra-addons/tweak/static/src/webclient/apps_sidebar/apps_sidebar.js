import { Component, useState, onWillUnmount } from "@odoo/owl";
import { useBus, useService } from "@web/core/utils/hooks";
import { session } from "@web/session";
import { user } from "@web/core/user";
import { url } from "@web/core/utils/urls";
import { rpc } from "@web/core/network/rpc";

const MODES = Object.freeze({
    EXPANDED: "expanded",
    COLLAPSED: "collapsed",
    HIDDEN: "hidden",
});

export class AppsSidebar extends Component {
    static template = "tweak.AppsSidebar";
    static props = {};

    setup() {
        this.menuService = useService("menu");
        this.ui = useService("ui");
        this.state = useState({
            mode: session.tweak_apps_sidebar_mode || MODES.EXPANDED,
        });
        this.companyLogoUrl = url("/web/image", {
            model: "res.company",
            field: "logo",
            id: user.activeCompany.id,
        });
        const rerender = () => this.render();
        this.env.bus.addEventListener("MENUS:APP-CHANGED", rerender);
        onWillUnmount(() => {
            this.env.bus.removeEventListener("MENUS:APP-CHANGED", rerender);
            this._clearShellClasses();
        });
        // Re-apply shell classes when crossing md (ui.isSmall); setup/_persistMode alone leave stale classes.
        let wasSmall = this.ui.isSmall;
        useBus(this.ui.bus, "resize", () => {
            if (wasSmall === this.ui.isSmall) {
                return;
            }
            wasSmall = this.ui.isSmall;
            this._applyShellClasses();
            this.render();
        });
        this._applyShellClasses();
    }

    get isSmall() {
        return this.ui.isSmall;
    }

    get shouldRender() {
        return !this.isSmall && this.state.mode !== MODES.HIDDEN;
    }

    get apps() {
        return this.menuService.getApps();
    }

    get currentApp() {
        return this.menuService.getCurrentApp();
    }

    get isCollapsed() {
        return this.state.mode === MODES.COLLAPSED;
    }

    get companyName() {
        return user.activeCompany.name;
    }

    _shellClassFor(mode) {
        return `o_tweak_apps_sidebar_${mode}`;
    }

    _clearShellClasses() {
        const root = document.querySelector(".o_web_client");
        if (!root) {
            return;
        }
        root.classList.remove(
            "o_tweak_shell",
            this._shellClassFor(MODES.EXPANDED),
            this._shellClassFor(MODES.COLLAPSED),
            this._shellClassFor(MODES.HIDDEN)
        );
    }

    _applyShellClasses() {
        const root = document.querySelector(".o_web_client");
        if (!root) {
            return;
        }
        this._clearShellClasses();
        root.classList.add("o_tweak_shell");
        const effective = this.isSmall ? MODES.HIDDEN : this.state.mode;
        root.classList.add(this._shellClassFor(effective));
    }

    async _persistMode(mode) {
        this.state.mode = mode;
        session.tweak_apps_sidebar_mode = mode;
        this._applyShellClasses();
        await rpc("/web/dataset/call_kw/res.users/write", {
            model: "res.users",
            method: "write",
            args: [[user.userId], { tweak_apps_sidebar_mode: mode }],
            kwargs: {},
        });
    }

    onCollapse() {
        return this._persistMode(MODES.COLLAPSED);
    }

    onExpand() {
        return this._persistMode(MODES.EXPANDED);
    }

    onAppClick(app) {
        return this.menuService.selectMenu(app);
    }
}
