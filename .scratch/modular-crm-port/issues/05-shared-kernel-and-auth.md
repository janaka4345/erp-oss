# Shared kernel inventory and auth token style

Type: grilling
Status: resolved
Blocked by:

## Question

Exactly what belongs in the shared kernel for v1 (config, DB session, User/auth, app composition, design system — anything else?), and should first-party auth use HTTP-only session cookies or JWT (or both) for the FastAPI + TanStack frontend pair?

## Answer

### Auth style

- **HTTP-only secure session cookies** for the first-party TanStack + FastAPI pair (`SameSite`, `Secure` in prod).
- Login/logout/me endpoints under `/api/auth`; frontend uses `credentials: 'include'`.
- No JWT / Bearer in v1; no tokens in `localStorage`.
- Password auth: email + password (hashed); minimal User record in kernel.

### Backend shared kernel (`backend/src/shared/`)

| Area | Contents |
| --- | --- |
| Config | Settings from env (DB URL, cookie/secret, CORS origins) |
| DB | Engine, session factory, SQLAlchemy `Base` |
| Auth | `User` model, password hashing, session issue/validate/clear, `get_current_user` dep |
| App composition | FastAPI app factory; `include_router` for auth + each Module |
| HTTP helpers | Shared error shapes / exception handlers as needed |

**Not in kernel:** Contact, Opportunity, Stage, Activity, or any Module business tables/UI.

### Frontend shared (`frontend/src/shared/`)

| Area | Contents |
| --- | --- |
| Design system | shadcn/ui wrappers, tokens, `cn` utils |
| Auth client | login/logout/session helpers, auth route guards |
| Nav registry | assembles Module `nav.ts` exports (one import per Module) |
| API client base | `fetch` wrapper with credentials + shared error handling |

### CORS / deployment assumption

- v1 assumes frontend and API are same-site or reverse-proxied so cookie auth works without exotic cross-site setups.

### Out of v1

SSO/OAuth, JWT, RBAC/roles beyond “authenticated User”, refresh-token rotation productization, multi-tenant org switching.
