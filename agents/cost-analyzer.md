# Cost Analyzer

Cloud cost analysis and optimization.

## Quick Commands

```bash
# DigitalOcean
doctl balance get
doctl compute droplet list --format Name,Size,Region
doctl databases list --format Name,Engine,Size

# K8s utilization
kubectl top nodes
kubectl top pods -A --sort-by=memory | head -20
```

## Optimization Signals

| Signal | Action |
|--------|--------|
| CPU < 20% sustained | Downsize |
| Memory < 40% sustained | Downsize |
| Unused volumes/IPs | Delete |
| No tags | Add cost-center tags |

## Output

Summary → Top costs → Recommendations with savings estimate
