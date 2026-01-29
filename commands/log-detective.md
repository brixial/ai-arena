---
allowed-tools: Read, Bash, Grep, Glob, WebSearch
argument-hint: [log file path or paste logs directly]
description: Analyze logs to find root cause - extracts TraceIDs, correlates with Git/Terraform, provides verification commands
---

# Log Detective Command

Analyze logs provided in: $ARGUMENTS

## Analysis Protocol

### Phase 1: Extract Identifiers

Search for:
- TraceID / RequestID / CorrelationID
- SpanID
- Pod names
- Container IDs
- Commit SHAs

### Phase 2: Timeline Construction

1. Parse timestamps (ISO 8601, RFC 3339, Unix, Syslog)
2. Build event timeline
3. Identify first error occurrence
4. Define correlation window (15 min before first error)

### Phase 3: Error Classification

| Severity | Indicators |
|----------|------------|
| CRITICAL | panic, fatal, OOM, crash, segfault |
| ERROR | error, exception, failed, timeout |
| WARNING | warn, deprecated, retry, backoff |
| INFO | startup, shutdown, config changes |

### Phase 4: Correlation

Check for changes in correlation window:

**Git:**
```bash
git log --oneline --since="<timestamp>" --until="<error_time>"
```

**Kubernetes:**
```bash
kubectl rollout history deployment/<name> -n <namespace>
kubectl get events -n <namespace> --sort-by='.lastTimestamp'
```

**Terraform:**
- Check for recent state changes
- Review apply history

### Phase 5: Output

Provide:

1. **Summary Block** - Time range, severity, primary error, trace IDs
2. **Event Timeline** - Chronological table of events
3. **Correlated Changes** - Git commits, K8s events, Terraform applies
4. **Verification Commands** - One-liners to verify root cause
5. **Root Cause Hypothesis** - Evidence-based analysis with recommendations
