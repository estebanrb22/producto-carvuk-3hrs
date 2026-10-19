# Architecture

## Purpose

This document is the source of truth for the selected architecture,
technologies, boundaries, contracts, persistence, and execution model.

## Status

The reusable application baseline has been migrated from the quarantined
`previous-work/` directory into root `backend/` and `frontend/` components.
Authentication, corrected commerce rules, and asynchronous issuance implement
the architecture below. Generated artifacts and the old Compose project are
intentionally excluded.

## Runtime Topology

```text
Browser
  |
  | http://localhost:5173
  v
frontend (React + Vite + ClerkProvider)
  |
  | public catalog or Clerk bearer token
  v
backend (FastAPI + Clerk verification + SQLAlchemy)
  |                         ^
  |                         | POST /webhooks/clerk (Svix signed)
  |                         | POST /webhooks/sii (assessment callback)
  v                         |
db (PostgreSQL)       Clerk / external issuer
  ^                         ^
  |                         |
  `-- worker (same backend image) -- POST issuance request
```

The database remains private. Frontend and backend development ports bind to
localhost. A temporary ngrok tunnel exposes the backend webhook routes when
performing live integration checks.

The local classic Docker builder requires host networking while locked
dependencies are downloaded. This exception applies only to image build steps;
runtime services remain on the private Compose network.

Frontend source and configuration are mounted read-only in development. Vite
uses its runner configuration loader so it does not generate temporary modules
beside the mounted configuration file.

## Repository Structure

```text
.
|-- .opencode/               Local OpenCode skills
|-- backend/
|   |-- app/
|   |   |-- api/             HTTP routes and dependencies
|   |   |-- clients/         External issuer transport
|   |   |-- core/            Settings and constants
|   |   |-- models/          SQLAlchemy persistence
|   |   |-- schemas/         Public request/response contracts
|   |   |-- services/        Commerce, identity, and issuance use cases
|   |   `-- workers/         Durable issuance dispatcher
|   |-- migrations/          Alembic schema history
|   `-- tests/               Backend tests
|-- frontend/
|   |-- src/
|   |   |-- auth/            Clerk gates and auth views
|   |   |-- components/      Reusable presentation
|   |   |-- reducers/        Redux state and thunks
|   |   |-- services/        Public and authenticated API clients
|   |   |-- types/           Frontend API/domain contracts
|   |   `-- views/           Route-level views
|   `-- package.json
|-- docs/adr/                 Lasting architecture decisions
|-- compose.yml               Isolated local runtime
|-- Makefile                  Operational commands
|-- .env.example              Non-secret configuration contract
|-- context.md                Product source of truth
|-- architecture.md           Technical source of truth
`-- memorize.md               Curated project memory
```

`previous-work/` remains an ignored local reference and is not part of the
deliverable.

## Technologies

| Area | Technology | Rationale |
| --- | --- | --- |
| Frontend | React, TypeScript, Vite | Typed SPA with fast local development. |
| Navigation | React Router | Shareable catalog, auth, history, and detail URLs. |
| Shared state | Redux Toolkit | Cart and backend-derived request state. |
| Authentication UI | Clerk React SDK | Personal account sessions and embedded auth views. |
| Backend | FastAPI and Pydantic | Typed HTTP contracts and dependency injection. |
| Authentication backend | Clerk Python backend SDK | Session-token verification and subject extraction. |
| Persistence | PostgreSQL and SQLAlchemy 2 | Relational ownership, constraints, and durable jobs. |
| Schema evolution | Alembic | Ordered, reviewable migrations. |
| Issuer transport | HTTPX | Explicit timeouts and testable outbound requests. |
| Containers | Docker Compose | Reproducible frontend, API, worker, and database runtime. |
| Backend quality | Pytest and Ruff | Automated behavior and static checks. |
| Frontend quality | Vitest, Testing Library, ESLint, TypeScript | UI behavior and build correctness. |

## Boundaries

### Frontend

- `ClerkProvider` owns browser authentication context.
- The catalog service is public and never requests a token.
- Authenticated services obtain a current token immediately before each call.
- Tokens are never stored in Redux, local storage, logs, or API payloads.
- Views dispatch thunks and render state; services are the only HTTP boundary.
- Signing out or switching accounts clears all customer-owned frontend state.

### Backend

- Routes own HTTP parsing, status codes, and dependencies.
- `get_current_user` verifies Clerk and resolves the local user.
- Receipt services receive the resolved internal user ID, never a browser-owned
  identity value.
- Services own transactions and commerce decisions.
- Models and migrations own database constraints and cascades.
- The SII webhook is deliberately separate from Clerk authentication.

### External Issuance

- Checkout stores a receipt and issuance job atomically.
- No external network request runs inside the checkout transaction.
- A separate worker claims queued jobs and performs one outbound attempt.
- A `2xx` marks dispatch as submitted but leaves public status pending.
- The callback alone supplies issued status, SII code, and PDF URL.
- The backend validates but never fetches the PDF URL.

## Data Model

```text
User 1 ---- * Receipt 1 ---- * ReceiptLine * ---- 1 Product
                     |
                     `---- 1 ReceiptIssuance
```

- `User.clerk_user_id` is unique and stores no local credential.
- Deleting a user cascades through all owned receipt data by explicit product
  requirement.
- Product names and prices are snapshotted into receipt lines.
- Receipt tax fields preserve the exact rule applied at checkout.
- `ReceiptIssuance` is both the public issuance state and durable dispatch job.

## HTTP Contracts

Public routes:

- `GET /api/health`
- `GET /api/ready`
- `GET /api/products`
- `POST /webhooks/clerk` with Svix verification
- `POST /webhooks/sii` with strict assessment payload validation

Authenticated routes:

- `POST /api/receipts`
- `GET /api/receipts`
- `GET /api/receipts/{receipt_id}`

Receipt ownership is absent from public request and response bodies. Another
user's receipt is indistinguishable from a missing receipt.

## Configuration

Frontend receives only `VITE_CLERK_PUBLISHABLE_KEY`. Backend receives database,
Clerk secret, Clerk authorized parties, Clerk webhook signing secret, issuer
URL, callback URL, and worker timing configuration. Missing required runtime
secrets fail at their integration boundary without leaking values.

`.env` files are ignored and excluded from Docker build contexts. Example
secrets contain placeholders. The non-secret assessment issuer URL is included,
but outbound issuance is disabled by default.

## Database Evolution

The imported commerce migration is immutable because it was copied from the old
checkout. New behavior is introduced by later migrations. Development uses a
new isolated volume and upgrades an empty database through the complete
revision chain. Migrating populated legacy users is intentionally unsupported:
there is no trustworthy mapping from local password identities to Clerk, and
the old database is explicitly outside this deliverable.

Only one Alembic head is permitted. Migration behavior and PostgreSQL-specific
constraints are verified against PostgreSQL, not inferred from SQLite tests.

## Architecture Decisions

| ID | Decision | Status | Reference |
| --- | --- | --- | --- |
| AD-001 | Separate context, architecture, memory, and agent instructions. | Accepted | Existing repository decision. |
| AD-002 | Store local skills under `.opencode/skills/`. | Accepted | Existing repository decision. |
| AD-003 | Use React, FastAPI, PostgreSQL, and Docker Compose. | Accepted | Assessment baseline and requirements. |
| AD-004 | Represent structures and flows with ASCII diagrams. | Accepted | Existing repository decision. |
| AD-005 | Keep repository content in English and customer UI in explicitly requested Spanish. | Accepted | Repository convention and product requirement. |
| AD-006 | Map Clerk subjects to internal users and authorize receipts by resolved ownership. | Accepted | `docs/adr/0001-clerk-identity.md`. |
| AD-007 | Use a PostgreSQL-backed issuance job processed outside checkout. | Accepted | `docs/adr/0002-durable-issuance.md`. |

## Update Criteria

Update this document when technologies, component boundaries, API contracts,
persistence, infrastructure, or lasting technical decisions change.
