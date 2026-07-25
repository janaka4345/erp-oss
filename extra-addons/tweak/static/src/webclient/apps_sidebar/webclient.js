import { patch } from "@web/core/utils/patch";
import { WebClient } from "@web/webclient/webclient";
import { AppsSidebar } from "@tweak/webclient/apps_sidebar/apps_sidebar";

patch(WebClient, {
    components: {
        ...WebClient.components,
        AppsSidebar,
    },
});
