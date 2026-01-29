---
allowed-tools: Read, Bash, Grep, Glob, Write
argument-hint: [database name or type]
description: Generate database operations runbook
---

# Database Runbook

Database: $ARGUMENTS

## Discovery

```bash
doctl databases list --format ID,Name,Engine,Size
kubectl get secrets -A | grep -i database
```

## Output Structure

```markdown
# [Database] Runbook

## Connection Info
| Env | Host | Port |

## Health Checks
[Commands for the specific DB type]

## Common Issues
| Issue | Diagnosis | Resolution |

## Backup & Recovery
[Provider-specific commands]
```

See `~/.claude/reference/db-commands.md` for command templates.
