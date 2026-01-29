---
allowed-tools: Read, Bash, Grep, Glob, Write
argument-hint: [service name]
description: Generate operational runbook from code and configs
---

# Runbook Generator

Generate runbook for: $ARGUMENTS

## Discovery

```bash
kubectl get deploy,svc,cm -l app=$ARGUMENTS -o yaml
helm get values $ARGUMENTS 2>/dev/null
grep -r "health\|ready" --include="*.go" --include="*.ts" .
```

## Output Structure

```markdown
# [Service] Runbook

## Quick Reference
| Item | Value |
|------|-------|
| Namespace | |
| Port | |
| Health | /health |

## Operations
- Health check commands
- Restart procedure
- Scale procedure
- Log viewing

## Dependencies
| Service | Health Check |

## Alerts & Troubleshooting
| Alert | Diagnosis | Resolution |
```

Write to `docs/runbooks/[service].md` or present directly.
