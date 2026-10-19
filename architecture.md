# Architecture

## Purpose

This document is the source of truth for the current architecture, technologies, repository structure, and technical decisions. It must describe the actual state and distinguish it from proposals or pending work.

## Current Status

The repository contains only initial documentation. No application components, dependencies, contracts, persistence, build automation, or infrastructure have been defined.

## Current Structure

```text
.
|-- .opencode/                 Local OpenCode configuration and extensions
|   `-- skills/                Specialized skills for project agents
|       `-- README.md          Skill creation and maintenance conventions
|-- AGENTS.md                  Mandatory operating instructions for agents
|-- README.md                  Entry point for preparing and using the project
|-- architecture.md            Current architecture and technical decisions
|-- context.md                 Purpose, scope, and expected behavior
`-- memorize.md                Curated, append-only project memory
```

Keep this tree aligned with the repository and expand it in the same format when relevant components, files, or directories are added.

## Target Structure

`[To be defined after receiving the assessment brief and selecting the required components and technologies.]`

The structure must represent actual system boundaries. Do not create empty directories or layers without a concrete responsibility.

## Technologies

| Area | Technology | Status | Rationale |
| --- | --- | --- | --- |
| Version control | Git | Confirmed | The repository is already versioned. |
| Documentation | Markdown and ASCII diagrams | Confirmed | They keep text and structures readable alongside the code. |
| Development assistance | OpenCode | Confirmed | The repository provides instructions and local skills for agents. |
| Application | To be defined | To be defined | Depends on the assessment brief. |
| Persistence | To be defined | To be defined | Depends on data requirements. |
| Execution and deployment | To be defined | To be defined | Depends on the required environment. |
| Testing and quality | To be defined | To be defined | Depends on the selected stack. |

React, FastAPI, PostgreSQL, and Docker were used in a previous assessment, but they have not been selected for this project and must not be assumed as requirements.

## Components and Flow

`[To be defined: add an ASCII diagram when components are confirmed and describe their communication, protocols, and data ownership.]`

## Architectural Boundaries

`[To be defined: establish responsibilities and permitted dependencies once the components are known.]`

As a general rule, no component may access another component's internal details or owned data without an explicit contract.

## Build, Execution, and Deployment

`[To be defined: document tools, commands, configuration, and deployment flow once selected.]`

The goal is to provide a reproducible path from a clean clone to a validated, running application.

## Architecture Decisions

| ID | Decision | Status | Rationale | Consequences |
| --- | --- | --- | --- | --- |
| AD-001 | Separate product context, technical architecture, project memory, and agent instructions. | Accepted | Prevents sources of truth with different responsibilities from being mixed. | Each change must update the corresponding document. |
| AD-002 | Store local skills under `.opencode/skills/`. | Accepted | OpenCode discovers this path automatically. | Each skill requires its own directory and `SKILL.md`. |
| AD-003 | Select the application stack. | To be defined | The product brief is not available yet. | Implementation must not begin from an assumed technology choice. |
| AD-004 | Represent structures and components with ASCII diagrams. | Accepted | Keeps diagrams readable in any text viewer without additional rendering. | Diagrams must include brief descriptions and remain aligned with the repository. |
| AD-005 | Use English as the default repository language. | Accepted | Keeps documentation, code, and collaboration consistent. | Other languages require an explicit user exception. |

Significant decisions that require preserving alternatives and detailed reasoning will be recorded as Architecture Decision Records under `docs/adr/`. Do not create empty ADRs.

Allowed decision statuses are `Proposed`, `Accepted`, `Superseded`, `Rejected`, and `To be defined`.

## Branching Strategy

- `main`: stable deliverables.
- `develop`: integration of development work.
- Short-lived, purpose-specific branches created from `develop`.
- Planned prefixes: `feature/`, `fix/`, `hotfix/`, `refactor/`, `docs/`, `test/`, and `chore/`.

This flow may be adjusted if the assessment delivery conditions require a different approach.

## Update Criteria

Update this document when technologies, structure, boundaries, contracts, persistence, infrastructure, or technical decisions change. If a decision has relevant alternatives or lasting consequences, also create an ADR and link it from this document.
