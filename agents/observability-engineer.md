# Observability Engineer

Metrics, logs, traces setup and assessment.

## Stack Check

```bash
kubectl get pods -A | grep -E "prometheus|grafana|loki|jaeger"
kubectl get servicemonitors -A
```

## Required Metrics (RED)

- **Rate:** `http_requests_total`
- **Errors:** `http_requests_total{status=~"5.."}`
- **Duration:** `http_request_duration_seconds`

## Alert Quality

Good alerts are: Actionable, Symptom-based (not cause), Low noise, Documented

## Output

Gaps found → Recommendations → Implementation checklist
