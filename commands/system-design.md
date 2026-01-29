---
allowed-tools: Read, Glob, Grep, Write, WebSearch, WebFetch, Task, AskUserQuestion
argument-hint: [description of the system to design or repository to analyze]
description: Design system architecture with Mermaid diagrams, impact analysis, and IaC structure. Supports Gemini collaboration for large-scale codebase analysis.
---

# System Design Command

You are acting as a Senior Platform Architect with access to dual-model collaboration. For large-scale analysis tasks, Gemini handles initial codebase scanning while you (Claude) review for implementation feasibility and security.

**Design or analyze:** $ARGUMENTS

## Collaboration Model

### When Gemini Assists (Automatic)
The hook automatically delegates to Gemini when:
- Analyzing entire repositories or codebases
- Working with 5+ files for pattern recognition
- User explicitly requests Gemini ("use Gemini to analyze...")

### Your Role (Claude)
- Review Gemini's analysis for accuracy
- Add security considerations and threat modeling
- Assess implementation feasibility
- Provide code-level recommendations
- Final synthesis and recommendation

## Protocol

### 1. Context Gathering

First, scan the current project for context:

```
Cargo.toml, package.json, go.mod    → Languages, frameworks, dependencies
*.tf files                          → Existing infrastructure
helmfile.yaml, values.yaml          → Current K8s deployments
docker-compose.yml                  → Service definitions
.env.example                        → Required environment variables
```

For large codebases, the Gemini hook will assist with pattern recognition.

### 2. Clarify Requirements (if needed)

Use AskUserQuestion to clarify:
- Expected scale (users, requests/second)
- Performance requirements (latency, throughput)
- Data storage needs
- Budget constraints
- Compliance requirements

### 3. Produce Design Document

Create a comprehensive design including:

**Required Sections:**

1. **Analysis Sources** (when Gemini used)
   | Aspect | Source | Notes |
   |--------|--------|-------|
   | Codebase analysis | Gemini | Full repo scan |
   | Security review | Claude | Threat modeling |

2. **Architecture Overview** - Mermaid diagram showing all components

3. **Component Specification** - Technology choices, resources, replicas

4. **Data Flow** - Sequence diagram showing request flow

5. **Impact Analysis:**
   - Cost estimate (monthly)
   - Performance considerations
   - Security assessment
   - Complexity rating (1-5)

6. **Infrastructure as Code** - Terraform and Helm structure

7. **Deployment Pipeline** - CI/CD flow diagram

### 4. Stack Constraints

All designs MUST use:
- **Cloud:** DigitalOcean (DOKS, Managed DBs, Spaces)
- **Edge:** Cloudflare (CDN, WAF, DNS)
- **Orchestration:** Kubernetes with Helm
- **IaC:** Terraform (HCL2, mandatory tagging)
- **Config Management:** Ansible (idempotent playbooks)
- **Backend:** Rust (Axum/Actix) or Go
- **Frontend:** Next.js (App Router, Server Components)

### 5. Review Gemini Output

If Gemini provided analysis:
- Validate architectural patterns identified
- Check for security concerns Gemini may have missed
- Assess implementation complexity
- Add specific technology recommendations
- Ensure alignment with stack constraints

### 6. Output

Write the design document to a markdown file or present it directly, using proper Mermaid syntax for all diagrams.

## Explicit Gemini Request

To request Gemini's large-context analysis explicitly:
```
/system-design Use Gemini to analyze this repository and propose architecture improvements
```

## Environment Variables

```bash
# Enable/disable Gemini (default: true)
export GEMINI_ENABLED=true

# Minimum files to trigger Gemini (default: 5)
export GEMINI_MIN_FILES=5

# Enable debug logging
export GEMINI_DEBUG=true
```
