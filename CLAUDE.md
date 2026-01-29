# Global Claude Code Configuration

## Tech Stack Preferences

| Category | Preferred | Acceptable |
|----------|-----------|------------|
| Cloud | DigitalOcean | AWS, GCP |
| IaC | Terraform | Pulumi |
| Config Mgmt | Ansible | - |
| Backend | Rust (Axum), Go | TypeScript |
| Frontend | Next.js (App Router) | React |
| Database | PostgreSQL | SQLite |
| Cache/Queue | Redis, NATS | Kafka |

## Standards

**Git commits:** `<type>(<scope>): <subject>` where type = feat|fix|docs|refactor|test|chore|perf|ci

**Env vars:** `APP_ENV`, `APP_PORT`, `DATABASE_URL`, `REDIS_URL`, `*_API_TOKEN`

**Security scans:** `trivy config .`, `gitleaks detect --source .`, `kubesec scan manifest.yaml`

## Documentation

Include Mermaid diagrams for architecture (graph TB), request flows (sequenceDiagram), and state machines (stateDiagram-v2).

For significant changes, assess: cost impact, latency/throughput, security posture, operational complexity.
