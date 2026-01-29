# Kubectl Quick Reference

## Health Check
```bash
kubectl get pods -A | grep -E "Error|Crash|Pending|0/"
kubectl top nodes && kubectl top pods -A --sort-by=memory | head -10
kubectl get events -A --sort-by='.lastTimestamp' | tail -30
```

## Logs
```bash
kubectl logs -l app=<svc> -n <ns> -f --tail=100
kubectl logs <pod> -n <ns> --previous  # crashed pod
```

## Rollback
```bash
helm rollback <rel> <rev> -n <ns>
kubectl rollout undo deployment/<name> -n <ns>
kubectl rollout history deployment/<name> -n <ns>
```

## Debug
```bash
kubectl describe pod <pod> -n <ns>
kubectl exec -it <pod> -n <ns> -- /bin/sh
kubectl port-forward svc/<svc> 8080:80 -n <ns>
```
