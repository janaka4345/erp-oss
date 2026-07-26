{
    "name": "Tweak",
    "summary": "Community backend theme — branding, shell, and Theme Settings",
    "description": """
        Clean-room Odoo Community backend theme (Tweak).
        Company Theme Brand Tokens + bootstrap CSS-var paint.
    """,
    "version": "19.0.1.1.0",
    "category": "Themes/Backend",
    "license": "LGPL-3",
    "depends": ["web", "base_setup"],
    "excludes": ["web_enterprise"],
    "data": [
        "templates/webclient_bootstrap.xml",
        "templates/login_layout.xml",
        "views/res_users_views.xml",
        "views/res_config_settings_views.xml",
    ],
    "assets": {
        "web._assets_primary_variables": [
            (
                "before",
                "web/static/src/scss/primary_variables.scss",
                "tweak/static/src/scss/primary_variables.scss",
            ),
        ],
        "web.assets_backend": [
            "tweak/static/src/scss/tokens.scss",
            "tweak/static/src/scss/fonts.scss",
            "tweak/static/src/webclient/color_scheme/color_scheme_menu.js",
            "tweak/static/src/webclient/theme_settings/theme_settings_menu.js",
            "tweak/static/src/webclient/theme_settings/preview_vars.js",
            "tweak/static/src/webclient/theme_settings/preview.js",
            "tweak/static/src/webclient/theme_settings/preview.xml",
            "tweak/static/src/webclient/theme_settings/preview.scss",
            "tweak/static/src/webclient/apps_sidebar/apps_sidebar.js",
            "tweak/static/src/webclient/apps_sidebar/apps_sidebar.xml",
            "tweak/static/src/webclient/apps_sidebar/apps_sidebar.scss",
            "tweak/static/src/webclient/apps_sidebar/webclient.js",
            "tweak/static/src/webclient/apps_sidebar/webclient.xml",
            "tweak/static/src/webclient/apps_sidebar/webclient.scss",
            "tweak/static/src/webclient/home/home_apps_menu.js",
            "tweak/static/src/webclient/home/home_apps_menu.xml",
            "tweak/static/src/webclient/home/navbar.js",
            "tweak/static/src/webclient/home/navbar.xml",
            "tweak/static/src/webclient/home/home.scss",
            "tweak/static/src/views/tweak_views.scss",
        ],
        "web.assets_web_dark": [
            (
                "before",
                "web/static/src/scss/primary_variables.scss",
                "tweak/static/src/scss/primary_variables.dark.scss",
            ),
        ],
        "web.assets_frontend": [
            "tweak/static/src/login/login_brand.scss",
        ],
        "web.assets_tests": [
            "tweak/static/tests/tours/home_operator_console_tour.js",
        ],
    },
    "installable": True,
    "application": False,
    "auto_install": False,
}
