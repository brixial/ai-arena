# Kubernetes Standards

## Mandatory for All Containers

```yaml
resources:
  requests: { memory: "64Mi", cpu: "100m" }
  limits: { memory: "256Mi", cpu: "500m" }

securityContext:
  runAsNonRoot: true
  allowPrivilegeEscalation: false
  readOnlyRootFilesystem: true
  capabilities: { drop: [ALL] }

livenessProbe: { httpGet: { path: /healthz, port: 8080 }, initialDelaySeconds: 15 }
readinessProbe: { httpGet: { path: /ready, port: 8080 }, initialDelaySeconds: 5 }
```

## Required Labels

```yaml
app.kubernetes.io/name: myapp
app.kubernetes.io/instance: myapp-prod
app.kubernetes.io/version: "1.0.0"
app.kubernetes.io/component: api
```

## Anti-Patterns (REJECT)

- No resource limits → OOM kills
- No health probes → zombie containers
- `privileged: true` → security risk
- `latest` tag → non-deterministic
- Hardcoded secrets → use Secrets/ExternalSecrets
- No PodDisruptionBudget → downtime during updates

## DOKS Specifics

- Storage: `storageClassName: do-block-storage`
- LoadBalancer: use `service.beta.kubernetes.io/do-loadbalancer-*` annotations
