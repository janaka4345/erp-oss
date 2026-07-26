import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { NavBar } from "@web/webclient/navbar/navbar";
import { HomeAppsMenu, HomeAppsMenuContent } from "@tweak/webclient/home/home_apps_menu";

patch(NavBar.prototype, {
    setup() {
        super.setup();
        this.tweakHomeMenuService = useService("menu");
    },
});

patch(NavBar, {
    components: {
        ...NavBar.components,
        HomeAppsMenu,
        HomeAppsMenuContent,
    },
});
