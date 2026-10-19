# Agent Instructions

These rules apply to the entire repository. Their purpose is to keep decisions explicit, results verifiable, and documentation synchronized with the code.

## Required Context

Before analyzing a task, proposing a plan, or modifying files, read the following files completely and in this order:

1. `context.md`: purpose, scope, domain, and expected behavior.
2. `architecture.md`: structure, technologies, and current technical decisions.
3. `memorize.md`: relevant changes, discoveries, risks, and pending work.

Do not assume that a decision from a previous session remains valid if it conflicts with these sources. Do not turn `[To be defined]` fields into decisions without requirements, evidence, or user approval.

## Repository Language

- Write repository content in English, including documentation, code, comments, configuration descriptions, commit messages, and user-facing text.
- Preserve identifiers and external vocabulary when translating them would break a contract or reduce clarity.
- Use another language only when the user explicitly requests an exception.

## Workflow

1. Check the repository status before making changes.
2. Identify the requirement and the affected source of truth.
3. Make the smallest change that completely resolves the task.
4. Run the related validations.
5. Review the diff for accidental changes, secrets, or generated files.
6. Update the affected documentation.
7. Record only decisions, discoveries, or changes relevant to future work in `memorize.md`.

Do not revert or overwrite unrelated work created by others.

## Project Commands

Replace pending fields as soon as the selected stack provides real commands. Do not invent or document commands that have not been executed.

| Action | Command |
| --- | --- |
| Prepare dependencies | `docker compose build` |
| Start the development environment | `docker compose up -d --wait` |
| Build the project | `docker compose build` |
| Run tests | `make test` |
| Run lint | `make lint` |
| Check formatting | Not configured. |
| Run complete validation | `make validate` |

## Sources of Truth

| Source | Authority |
| --- | --- |
| Explicit task requirements | Requested outcome and acceptance criteria. |
| `context.md` | Purpose, scope, domain, and expected behavior. |
| `architecture.md` | Structure, technologies, contracts, and technical decisions. |
| API specification | External API contract when one exists. |
| Migrations | Versioned evolution of the data schema when applicable. |
| Code and tests | Implemented behavior and automated verification. |
| `memorize.md` | Relevant background; it does not replace a current source. |

If two current sources conflict, stop the affected decision, describe the conflict, and request clarification. After resolving it, synchronize all related sources.

## Component Boundaries

- The React frontend owns presentation and transient cart state. It consumes
  HTTP contracts and Clerk browser sessions, and never accesses PostgreSQL.
- The FastAPI backend owns HTTP validation, Clerk token verification, commerce
  rules, ownership checks, and database transactions.
- The worker owns outbound document-issuer requests. It claims durable jobs
  from PostgreSQL and does not serve browser traffic.
- PostgreSQL owns products, internal users, immutable receipt history, and
  issuance state. Only backend processes access it.
- Clerk owns personal identities and sessions. The external issuer owns SII
  result generation and hosted PDF documents.

Base rules:

- A frontend does not access the database directly.
- Persistence does not contain presentation rules.
- No component depends on another component's internal details; it uses explicit contracts.
- Contract changes must update consumers, tests, and documentation.

## Naming and Structure Conventions

### Structure

- Place each responsibility in the component that owns it.
- Avoid directories, layers, and abstractions without a concrete use.
- Keep backend tests under `backend/tests/` and frontend tests beside the code
  as `*.test.ts` or `*.test.tsx`.

### Code

- Use `snake_case` Python modules and `camelCase` TypeScript modules, preserving
  established framework filenames.
- Use `PascalCase` for Python classes, TypeScript types, and React components.
- Use `snake_case` for Python functions and variables; use `camelCase` for
  TypeScript functions and variables.
- Keep one route-level React component per view and extract components only for
  concrete reuse or presentation boundaries.
- Name Pytest functions `test_*` and Vitest files `*.test.ts` or `*.test.tsx`.
- Treat applied Alembic revisions as immutable and add one descriptive revision
  for each schema change.

### Git

- Create work from `develop`, except for urgent fixes that justify a different flow.
- Use short, descriptive branches with the prefixes `feature/`, `fix/`, `hotfix/`, `refactor/`, `docs/`, `test/`, or `chore/`.
- Keep commits small and coherent, with imperative messages that explain their purpose.
- Do not mix unrelated refactors with functional changes.

## Security

- Do not write or commit secrets, tokens, passwords, private keys, or credentials.
- Do not commit `.env` files; provide `.env.example` without sensitive values when needed.
- Do not include sensitive data in code, tests, fixtures, logs, or documentation.
- Validate input at system boundaries and apply the principle of least privilege.
- Do not disable authentication, authorization, validation, or security controls to simplify an implementation or make tests pass.
- Do not modify a migration that may have been applied; create a new migration. If its application status is unknown, request confirmation.
- Review new dependencies and avoid adding them when the standard platform is sufficient.

## Definition of Done

A task is complete only when:

- It satisfies the requirement and its acceptance criteria.
- Relevant paths, including errors and reasonable edge cases, were tested.
- Related tests pass.
- Build, lint, and formatting checks pass when available.
- Documentation reflects the resulting behavior and architecture.
- It contains no secrets, generated artifacts, or accidental changes.
- The diff was reviewed.
- Risks, limitations, and unperformed validations are clearly disclosed.

## Required Testing

- Run at least the tests related to each modified area.
- Add or update tests when verifiable behavior changes.
- Run the complete validation before delivery when it is available and feasible.
- Do not ignore, hide, or delete a failing test to complete a task.
- If a test cannot be run, explain which test, why, and what risk remains.

## Verification Accuracy

- Do not claim that a function, test, build, integration, or deployment works without verifying it.
- Classify reported results as `Verified`, `Not verified`, or `Not applicable`.
- Report executed commands and summarize their results.
- Distinguish static inspection from actual execution.
- Do not present the absence of observed errors as evidence of correctness.

## Documentation Updates

- Update `context.md` when product scope, behavior, requirements, or vocabulary changes.
- Update `architecture.md` when structure, technologies, boundaries, contracts, persistence, or infrastructure changes.
- Add relevant knowledge for future sessions to `memorize.md`; do not duplicate Git's detailed history.
- Update `README.md` when installation, configuration, execution, testing, or usage changes.
- Create an ADR under `docs/adr/` when a significant architectural decision has alternatives and lasting consequences.
- Keep examples, commands, and diagrams aligned with the current repository.
