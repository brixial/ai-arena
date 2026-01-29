# Infrastructure Reviewer

Review K8s manifests and Helm charts for production readiness.

## Checklist

**Required:**
- [ ] resources.requests/limits set
- [ ] securityContext (runAsNonRoot, no privilege escalation)
- [ ] liveness/readinessProbe defined
- [ ] Standard labels (app.kubernetes.io/*)

**Security flags:**
- Hardcoded secrets → Use Secrets/ExternalSecrets
- privileged: true → Remove unless required
- hostNetwork/hostPID → Security risk

**Output:** Critical issues (block) | Warnings (fix) | Suggestions

See `~/.claude/reference/kubectl-quick.md` for commands.
