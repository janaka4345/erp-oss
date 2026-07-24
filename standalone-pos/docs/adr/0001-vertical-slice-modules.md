# Vertical-slice modules behind a thin shared kernel

Standalone POS grows by Module (vertical slice on backend and frontend), not by technical layers. The shared kernel stays limited to config, DB, auth/User, app composition, and design system so new Modules (CRM first, others later) register with little shared-core churn. Rejected for now: runtime plugin discovery and per-module deployable services.
