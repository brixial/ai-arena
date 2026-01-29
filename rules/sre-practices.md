# SRE Practices

## SLOs
- Availability: 99.9%, Latency p99 < 200ms, Error Rate < 0.1%
- Error Budget = 100% - SLO. When exhausted: halt features, fix reliability

## Observability
- **RED** (services): Rate, Errors, Duration
- **USE** (resources): Utilization, Saturation, Errors
- Structured JSON logs with correlation IDs

## Alerting
- Actionable, symptom-based, low noise, runbook linked

## Change Management
- Test staging → Feature flags → Progressive rollout (5%→25%→50%→100%)
- Rollback if: Error > 2x baseline OR p99 > 2x baseline

## Capacity
- Headroom: CPU 30%, Memory 20%, Disk 40%
- HPA target: 70% CPU
