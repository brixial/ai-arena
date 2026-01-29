---
allowed-tools: Read, Bash, Grep, Glob, Write, AskUserQuestion
argument-hint: [service name]
description: Define SLOs, SLIs, and generate alerting rules
---

# SLO Setup

Service: $ARGUMENTS

## Tier Targets

| Tier | Availability | p99 Latency |
|------|--------------|-------------|
| 1 | 99.95% | < 100ms |
| 2 | 99.9% | < 200ms |
| 3 | 99.5% | < 500ms |

## SLI Expressions

```yaml
# Availability
sum(rate(http_requests_total{status!~"5.."}[5m])) / sum(rate(http_requests_total[5m]))

# Latency p99
histogram_quantile(0.99, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))
```

## Output

1. PrometheusRule YAML with recording rules and alerts
2. Error budget calculation
3. Alert thresholds based on tier
