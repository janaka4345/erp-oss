# Standalone CRM, Odoo as reference only

CRM (and sibling Modules) reimplement selected Odoo concepts in FastAPI/Postgres/React. Odoo is a behavior and domain reference, not the system of record — no shared Odoo DB and no live sync in this effort. That keeps Module seams free of the Odoo ORM and matches the greenfield `standalone-pos` stack.
