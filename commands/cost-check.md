---
allowed-tools: Read, Bash, Grep, Glob, Task
argument-hint: [optional: service or time range]
description: Analyze infrastructure costs and optimization opportunities
---

# Cost Check

Scope: $ARGUMENTS

## Data Collection

```bash
doctl balance get
doctl compute droplet list --format Name,Size,Region
doctl databases list --format Name,Engine,Size
kubectl top nodes
kubectl top pods -A --sort-by=memory | head -20
```

## Analysis

1. **Utilization** - Flag < 20% CPU or < 40% memory
2. **Untagged resources** - Missing cost-center labels
3. **Unused resources** - Orphaned volumes, old snapshots

## Output

```markdown
## Cost Summary
| Category | Monthly |
|----------|---------|
| Compute | $X |
| Databases | $X |
| Storage | $X |

## Recommendations
| Action | Savings | Effort |
```
