# Context Map

## Contexts

- [Odoo](./odoo/CONTEXT.md) — upstream Odoo ERP (reference only for standalone ports)
- [Standalone POS](./standalone-pos/CONTEXT.md) — modular FastAPI + React product shell; CRM is the first business module

## Relationships

- **Odoo → Standalone POS**: one-way domain reference. Standalone reimplements selected concepts; no shared DB or live sync in the current effort.
