# Repository Context

## Purpose

This repository contains the deliverable for a three-hour asynchronous software
engineering assessment. The product is **Carrito Feliz**, a polished mini
e-commerce application where people can browse everyday products, assemble a
cart, create electronic receipts, and review their own purchase history.

This document is the source of truth for product scope, behavior, vocabulary,
and acceptance criteria. Technical decisions belong in `architecture.md`.

## Product Problem

Small-store customers need a simple purchasing flow that keeps prices and taxes
trustworthy, associates purchases with the correct account, and makes the
eventual status of an externally issued receipt visible without blocking the
checkout experience.

## Users

- Visitors browse the catalog and prepare a cart without signing in.
- Customers use a personal Clerk account to check out and access only their own
  receipt history.
- The external document issuer accepts issuance requests and later reports an
  issued document through a webhook.

Organizations, staff roles, and anonymous checkout are not part of this
deliverable.

## Functional Scope

### Included

- Display a public catalog of products with a name and CLP price.
- Add, remove, increment, decrement, and clear products in a transient cart.
- Require authentication only when checking out or accessing receipt data.
- Create a receipt from the current cart using authoritative backend prices.
- Calculate and display a 15% tax using whole CLP amounts.
- Preserve the purchased product name and unit price in receipt history.
- List and inspect only the authenticated customer's receipts.
- Request document issuance asynchronously after local checkout succeeds.
- Display pending, failed, and issued document states.
- Display the SII number and safe PDF link returned by the issuer.
- Delete a local user and all owned receipts when Clerk reports `user.deleted`.
- Provide Spanish customer-facing content and responsive desktop/mobile views.

### Out Of Scope

- Product administration, inventory, discounts, payments, and shipping.
- Clerk organizations or application-specific passwords.
- Production deployment and a permanent public callback domain.
- Fetching, proxying, or storing externally hosted PDF files.
- Provider reconciliation when an accepted issuance never calls back.
- Cryptographic authentication of the assessment's SII callback. This is an
  explicit demo limitation, not a production recommendation.

## Functional Requirements

### Catalog And Cart

- `GET /api/products` is public.
- A product has a positive identifier, non-empty name, and positive CLP price.
- Cart state is owned by the frontend and is not persisted by the backend.
- Cart controls cannot mutate the submitted cart while checkout is in progress.

### Authentication And Ownership

- Clerk is the authentication authority for personal accounts.
- Checkout, receipt history, and receipt detail require a valid Clerk session.
- The backend derives ownership from the verified Clerk subject. A browser must
  never select or submit a database user ID.
- Access to a missing receipt and another user's receipt produces the same
  not-found response.
- A Clerk `user.deleted` event deletes the matching local user and cascades to
  owned receipts, receipt lines, and issuance data.

### Checkout And Tax

- Checkout sends only product IDs and quantities.
- The backend reloads current prices and rejects missing products.
- Net amount is the sum of current unit price multiplied by quantity.
- Tax is exactly 15% of net and is rounded to a whole CLP amount with
  round-half-up behavior.
- Total amount is net plus tax.
- The stored receipt includes net, tax rate, tax amount, total, creation time,
  and historical line values.

### Asynchronous Issuance

- Local checkout succeeds independently of the external issuer.
- Every new receipt creates one pending issuance job in the same database
  transaction.
- The issuer request body contains exactly a numeric receipt ID as `documentId`
  and the configured public ngrok callback as `callbackUrl`.
- Automated tests use a local fake issuer. At most one real assessment request
  is used for final verification.
- An accepted request is never automatically resubmitted.
- `POST /webhooks/sii` accepts only an issued result with `documentId`,
  `siiCode`, and an HTTPS `pdfUrl`.
- Duplicate identical callbacks are successful no-ops. Conflicting callbacks do
  not overwrite issued fiscal data.

## Non-Functional Requirements

- Setup and validation are reproducible through Docker Compose and documented
  commands.
- PostgreSQL is the system of record and is not published to the host.
- Secrets remain only in ignored local environment files and backend runtime
  configuration.
- Customer routes provide accessible loading, error, empty, and success states.
- The application works from a 320px mobile viewport through desktop sizes.
- Authentication and provider integrations can be replaced at explicit
  boundaries without moving their concerns into domain models or UI views.

## Domain Concepts

- **Product:** current catalog name and CLP price.
- **Cart:** transient set of products and positive quantities.
- **User:** local ownership record linked one-to-one to a Clerk subject.
- **Receipt:** immutable purchase totals owned by one user.
- **Receipt line:** historical product name, unit price, and quantity.
- **Issuance:** asynchronous lifecycle and SII result for exactly one receipt.

## Constraints And Accepted Risks

- Development time is limited to three hours.
- The application runs locally and uses ngrok for incoming webhooks.
- The external issuer contract does not define authentication, retries, failure
  callbacks, reconciliation, or request idempotency.
- The SII callback is therefore unauthenticated for this assessment. Strict
  validation and idempotent transitions reduce but do not remove forgery risk.
- Existing `previous-work/` containers and volumes belong to another checkout
  and must not be reused.

## Update Criteria

Update this document when product scope, behavior, acceptance criteria, or
domain vocabulary changes. Technical decisions belong in `architecture.md`,
and relevant future-session knowledge belongs in `memorize.md`.
