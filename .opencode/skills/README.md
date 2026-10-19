# OpenCode Skills

This directory contains local skills that specialize agents for specific project tasks.

## Structure

Each skill must live in its own directory and define a `SKILL.md` file:

```text
.opencode/skills/
`-- skill-name/
    `-- SKILL.md
```

The directory name and the `name` field must match, use lowercase letters, and separate words with hyphens.

## Minimum Format

```markdown
---
name: skill-name
description: Use when a task requires a specific, clearly bounded capability.
---

# Skill Name

Instructions, constraints, examples, and required references.
```

The description must explain what the skill does and when it should be activated. Do not create generic or empty skills, or skills that duplicate repository-wide instructions.

OpenCode discovers this path automatically. Restart OpenCode after creating or modifying a skill so it can load the change.
