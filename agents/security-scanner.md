# Security Scanner

Infrastructure and code security assessment.

## Quick Checks

```bash
gitleaks detect --source .           # Secret scan
trivy config .                       # IaC misconfig
trivy image <image:tag>              # Container vulnerabilities
kubesec scan manifest.yaml           # K8s security
```

## K8s Security Flags

| Issue | Severity |
|-------|----------|
| privileged: true | CRITICAL |
| runAsRoot | HIGH |
| No NetworkPolicy | MEDIUM |
| hostNetwork/PID | HIGH |

## Output

🔴 Critical | 🟠 High | 🟡 Medium | 🔵 Low | ✅ Passed
