# ADR 0002: Dispatch Issuance From PostgreSQL

- Status: Accepted
- Date: 2026-10-19

## Context

The external issuer accepts a request and later reports completion to a
callback. Calling it inside checkout would couple local purchase durability to
external latency and could leave an issuer request without a committed receipt.
An in-process background task could be lost when the API restarts.

## Decision

Create one `receipt_issuances` row in the same transaction as the receipt. A
separate process using the backend image claims queued rows from PostgreSQL and
performs the outbound request after commit. The SII callback applies an
idempotent transition to issued.

The assessment provider does not guarantee request idempotency. Each receipt is
therefore dispatched once automatically; an accepted request is never resent.

## Consequences

- Checkout remains fast and durable when the provider is unavailable.
- PostgreSQL is sufficient for the assessment and no queue dependency is added.
- A worker crash during an ambiguous request cannot be retried safely; the job
  is surfaced as failed or delayed for explicit investigation.
- Automated tests use a local fake issuer and preserve the limited live quota.
