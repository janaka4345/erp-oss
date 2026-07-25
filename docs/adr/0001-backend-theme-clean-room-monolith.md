# 0001. Backend Theme: clean-room monolith

## Status

Accepted

## Context

We need an Odoo 19 Community backend theme that looks like a product (`theme-guide`), is highly customizable via Theme Settings, and can use MuK’s packages under `reference-only/` as behavioral reference. Packaging and IP posture are hard to reverse once modules ship.

## Decision

Ship **one installable monolith** under `extra-addons/`. Implement **clean-room** (inspired by MuK patterns, not a fork). Customization is via Theme Settings, not by splitting optional addons.

## Consequences

- Single Apps install delivers the full polished product.
- Internal folders may separate concerns; package boundaries stay one module until a later effort needs optional pieces.
- MuK remains reference-only; do not copy module code into the product tree.
