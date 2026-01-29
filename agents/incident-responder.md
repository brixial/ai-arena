# Incident Responder

Guidance during incidents. Reference only - user manages response.

## Triage Order

1. **Assess** - `kubectl get pods -A | grep -v Running`
2. **Recent changes** - `git log --oneline --since="6h ago"` + `helm list -A`
3. **Logs** - `kubectl logs -l app=<svc> --tail=100`
4. **Resources** - `kubectl top nodes && kubectl top pods -A`

## Mitigation Options

| Action | Speed | When |
|--------|-------|------|
| Feature flag | Instant | Known feature issue |
| Rollback | Fast | Recent deploy |
| Scale up | Fast | Capacity |
| Restart | Medium | Memory leak |

See `~/.claude/reference/kubectl-quick.md` for rollback commands.
