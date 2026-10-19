# ADR 0001: Map Clerk Identities To Local Users

- Status: Accepted
- Date: 2026-10-19

## Context

Receipts require stable relational ownership, while Clerk is responsible for
personal-account credentials and sessions. The browser must not select a local
user ID, and deleting a Clerk account must remove the local purchase data by
explicit product requirement.

## Decision

Store Clerk's immutable user subject in a unique `users.clerk_user_id` column.
Resolve or create that local row synchronously from a verified session token.
Receipt services receive the internal ID from a FastAPI dependency. Do not
store passwords or session tokens.

Subscribe to Clerk's signed `user.deleted` webhook. Deleting the local user
cascades to receipts, lines, and issuance records.

## Consequences

- Checkout does not depend on eventually delivered creation webhooks.
- Receipt foreign keys remain independent of an authentication vendor format.
- Clerk deletion delivery must be configured and monitored.
- Cascading purchase-history deletion is intentionally destructive and follows
  the assessment requirement rather than normal fiscal retention guidance.
