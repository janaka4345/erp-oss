{
    "name": "Tweak",
    "summary": "Community backend theme — branding, shell, and Theme Settings",
    "description": """
        Clean-room Odoo Community backend theme (Tweak).
        Ticket 01: installable scaffold + Corporate Modern light defaults.
    """,
    "version": "19.0.1.0.0",
    "category": "Themes/Backend",
    "license": "LGPL-3",
    "depends": ["web"],
    "excludes": ["web_enterprise"],
    "data": [],
    "assets": {
        "web._assets_primary_variables": [
            (
                "before",
                "web/static/src/scss/primary_variables.scss",
                "tweak/static/src/scss/primary_variables.scss",
            ),
        ],
    },
    "installable": True,
    "application": False,
    "auto_install": False,
}
