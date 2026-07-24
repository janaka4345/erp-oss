# Contacts is its own Module

Contact data is owned by a Contacts vertical slice, not the shared kernel and not CRM. CRM and future Modules (e.g. POS) depend on Contacts through its public service API. Kernel stays non-domain; CRM does not become a fake platform by owning everyone else's customer record.
