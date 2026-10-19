# Carrito Feliz

Carrito Feliz is a responsive mini e-commerce application for browsing a
public catalog, building a cart, checking out with a personal Clerk account,
and following electronic receipt issuance. The customer interface is in
Spanish. This repository contains a React frontend, a FastAPI API and worker,
and an isolated PostgreSQL database.

## Prerequisites

- Docker with the Compose plugin.
- A Clerk application configured for personal accounts.
- ngrok for live Clerk and document-issuer webhook checks.

No host Node.js, Python, or PostgreSQL installation is required.

## Configuration

Create an ignored `.env` from `.env.example` and replace every placeholder
used by the integration:

```bash
cp .env.example .env
```

Required application values:

- `VITE_CLERK_PUBLISHABLE_KEY`: Clerk publishable key exposed to Vite.
- `CLERK_SECRET_KEY`: server-only Clerk secret key.
- `CLERK_AUTHORIZED_PARTIES`: allowed browser origin, normally
  `http://localhost:5173`.
- `CLERK_WEBHOOK_SIGNING_SECRET`: signing secret for the Clerk webhook.
- `DOCUMENT_CALLBACK_URL`: public ngrok URL ending in `/webhooks/sii`.

Keep `DOCUMENT_ISSUANCE_ENABLED=false` until the callback URL is reachable.
Do not commit `.env`; Docker build contexts exclude it.

## Run Locally

Build and start all services, then load the sample catalog:

```bash
docker compose build
docker compose up -d --wait
docker compose exec backend python -m app.seed
```

Open:

- Frontend: <http://localhost:5173>
- API health: <http://localhost:8000/api/health>
- API readiness: <http://localhost:8000/api/ready>

The seed is idempotent. PostgreSQL is private to the Compose network; only the
frontend and backend bind ports, both on `127.0.0.1`.

Use `docker compose down` to stop services while preserving data. `make clean`
also deletes this Compose project's database volume.

## Clerk Setup

1. Create or select a Clerk application that uses personal accounts.
2. Put its publishable and secret keys in `.env`.
3. Allow `http://localhost:5173` as the local browser origin.
4. Start a backend tunnel with `ngrok http 8000`.
5. Create a Clerk webhook at `https://<ngrok-domain>/webhooks/clerk` and
   subscribe to `user.deleted`.
6. Put that endpoint's `whsec_...` signing secret in
   `CLERK_WEBHOOK_SIGNING_SECRET` and restart the backend.

The frontend sends a fresh Clerk bearer token for checkout and receipt reads.
The backend verifies it and maps its `sub` claim to an internal user. Client
requests never select a database user ID. A signed `user.deleted` event removes
the mapped user and cascades through their receipt data.

## Document Issuance

The default assessment issuer is configured by `DOCUMENT_ISSUER_URL`. To run a
live check:

1. Set `DOCUMENT_CALLBACK_URL` to
   `https://<ngrok-domain>/webhooks/sii`.
2. Confirm the ngrok tunnel reaches the backend.
3. Set `DOCUMENT_ISSUANCE_ENABLED=true` and recreate the worker with
   `docker compose up -d worker`.
4. Complete one authenticated checkout in the UI.

Checkout stores the receipt and a pending issuance job atomically. The worker
sends exactly `callbackUrl` and numeric `documentId` to the issuer. A successful
request remains pending until the callback supplies an SII code and HTTPS PDF
URL. Failed requests are visible as failed and are not retried automatically.

The assessment callback has no signature because the supplied contract defines
none. Payload validation and idempotent state changes are implemented, but this
endpoint must not be treated as production-secure.

## Validation

With the Compose services running:

```bash
make validate
```

This runs 21 backend tests, 13 frontend tests, Ruff, ESLint, the TypeScript and
Vite production build, and `alembic check` against PostgreSQL.

Individual commands:

```bash
make test
make lint
make build-frontend
make seed
docker compose exec backend alembic current
```

## API Summary

Public endpoints:

- `GET /api/health`
- `GET /api/ready`
- `GET /api/products`
- `POST /webhooks/clerk`, verified with Svix signatures
- `POST /webhooks/sii`, strictly validated but unsigned by contract

Clerk-authenticated endpoints:

- `POST /api/receipts`
- `GET /api/receipts`
- `GET /api/receipts/{receipt_id}`

See `context.md` for product behavior, `architecture.md` for technical
boundaries, and `docs/adr/` for the Clerk identity and durable issuance
decisions.
