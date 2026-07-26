import { Component, useEffect, useState } from "@odoo/owl";
import { Dropdown } from "@web/core/dropdown/dropdown";
import { useDropdownCloser } from "@web/core/dropdown/dropdown_hooks";
import { useBus, useService } from "@web/core/utils/hooks";
import { user } from "@web/core/user";
import { url } from "@web/core/utils/urls";

/**
 * AppsMenu Dropdown seam: full-viewport Operator console chrome.
 * Body class + close-on-action; content lives in HomeAppsMenuContent
 * because OWL slot markup is compiled in the NavBar parent scope.
 */
export class HomeAppsMenu extends Dropdown {
    setup() {
        super.setup();

        useBus(this.env.bus, "ACTION_MANAGER:UI-UPDATED", () => {
            if (this.state.isOpen) {
                this.state.close();
            }
        });

        useEffect(
            (isOpen) => {
                document.body.classList.toggle("o_tweak_home_open", Boolean(isOpen));
                return () => document.body.classList.remove("o_tweak_home_open");
            },
            () => [this.state.isOpen]
        );
    }
}

/** Operator console grid/filter — sole source of Home launcher behavior. */
export class HomeAppsMenuContent extends Component {
    static template = "tweak.HomeAppsMenu.Content";
    static props = {};

    setup() {
        this.menuService = useService("menu");
        this.dropdown = useDropdownCloser();
        this.state = useState({
            filter: "",
        });

        const company = user.activeCompany;
        if (company?.has_tweak_home_background) {
            this.homeBackgroundUrl = url("/web/image", {
                model: "res.company",
                field: "tweak_home_background",
                id: company.id,
            });
        } else {
            this.homeBackgroundUrl = null;
        }
    }

    get apps() {
        return this.menuService.getApps();
    }

    get filteredApps() {
        const q = (this.state.filter || "").trim().toLowerCase();
        if (!q) {
            return this.apps;
        }
        return this.apps.filter((app) => (app.name || "").toLowerCase().includes(q));
    }

    get companyName() {
        return user.activeCompany?.name || "";
    }

    onFilterInput(ev) {
        this.state.filter = ev.target.value;
    }

    onSelectApp(app) {
        this.dropdown.close();
        return this.menuService.selectMenu(app);
    }

    plaqueDelay(index) {
        return `${Math.min(index, 12) * 30}ms`;
    }
}
