# Project Memory

This document preserves decisions, discoveries, risks, and changes relevant to future work. Detailed modification history belongs in Git and must not be duplicated here.

## Recording Rules

- Add entries in reverse chronological order, with the newest entry first.
- Use ISO 8601 timestamps in the `America/Santiago` time zone, including the UTC offset.
- Write all entries in English unless the user explicitly requests an exception.
- Do not modify or remove previous entries. If an entry becomes obsolete, add a replacement and link both entries.
- Record only information that helps a future session understand decisions, constraints, risks, or pending work.
- Do not include secrets, credentials, personal data, or sensitive content.
- Reference a branch, commit, issue, or ADR when one exists.

The translation recorded at `2026-10-19T12:29:08-03:00` was a one-time exception to the append-only rule. It changed only the language of earlier entries while preserving their timestamps and meaning.

## Entry Format

```markdown
## YYYY-MM-DDTHH:MM:SS+/-HH:MM - Title

- Owner: agent or person name.
- Branch: branch name.
- Summary: relevant change or discovery.
- Decisions: decisions made and their rationale.
- Files: affected paths.
- Verification: commands or inspections performed and their outcome.
- Pending: remaining work or risks.
- Reference: commit, issue, or ADR; `Not applicable` if none exists yet.
```

## 2026-10-19T12:29:08-03:00 - Repository language standardized to English

- Owner: OpenCode.
- Branch: `agents`.
- Summary: all existing repository documentation was translated from Spanish to English.
- Decisions: use English for documentation, code, comments, configuration descriptions, commit messages, and user-facing text unless the user explicitly requests an exception; allow a one-time translation of existing memory entries while preserving their timestamps and meaning.
- Files: `AGENTS.md`, `context.md`, `architecture.md`, `memorize.md`, and `.opencode/skills/README.md`.
- Verification: reviewed the translated documents, placeholders, cross-references, ASCII trees, and architecture decision identifiers; the repository does not yet provide automated documentation validators.
- Pending: incorporate the assessment brief, define the product and architecture, replace `[To be defined]` fields, and document real commands after executing them.
- Reference: `AD-005`; changes have not been committed yet.

## 2026-10-19T12:23:15-03:00 - ASCII architecture diagrams

- Owner: OpenCode.
- Branch: `agents`.
- Summary: replaced the Mermaid diagram of the current structure with an ASCII tree that includes a brief description for each element.
- Decisions: use ASCII diagrams to document future structures and components, and keep the current tree aligned with the repository.
- Files: `architecture.md` and `memorize.md`.
- Verification: compared the tree with the existing files and confirmed that `architecture.md` no longer contained Mermaid references.
- Pending: expand the tree when new components or relevant files are added.
- Reference: `AD-004`; changes have not been committed yet.

## 2026-10-19T12:04:09-03:00 - Initial agent infrastructure

- Owner: OpenCode.
- Branch: `agents`.
- Summary: prepared the agent context sources and the versioned structure for local skills.
- Decisions: separate product context, technical architecture, project memory, and operating instructions; keep project memory curated instead of duplicating Git; use the automatically discovered `.opencode/skills/` path without additional configuration; do not select a stack before receiving the assessment brief.
- Files: `AGENTS.md`, `context.md`, `architecture.md`, `memorize.md`, and `.opencode/skills/README.md`.
- Verification: statically reviewed the content, cross-references, Markdown structure, and Mermaid diagram; the repository did not yet provide automated validators.
- Pending: incorporate the assessment brief, define the product and architecture, replace `[To be defined]` fields, and document real commands after executing them.
- Reference: not applicable; changes have not been committed yet.
