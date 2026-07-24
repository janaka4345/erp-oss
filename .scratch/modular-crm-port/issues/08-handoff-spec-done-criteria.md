# Handoff spec structure and done criteria

Type: grilling
Status: resolved
Blocked by: 02, 03, 04, 05, 06, 07

## Question

What sections must the handoff spec contain (architecture seams, domain model, API sketch, UI surfaces, non-goals, implementation order), where does it live (e.g. `.scratch/modular-crm-port/spec.md`), and what checklist means “map destination reached”?

## Answer

- **Location:** [spec.md](../spec.md)
- **Sections:** Goal & non-goals · Architecture seams · Domain model · API sketch · UI surfaces · Implementation order · Decision index / ADRs / CONTEXT
- **Done criteria:** that file exists, indexes all map Decisions so far, and is sufficient for an implementation agent to build CRM v1 without re-deciding architecture — **writing the assembled spec closes this ticket and the map destination**

Assembled from tickets 01–07; OpenAPI baseline (list envelope + FastAPI errors) included so implementers are not blocked.

The implementable PRD (to-spec) superseded the handoff document at `spec.md`; the architecture handoff copy is preserved as [handoff.md](../handoff.md).
