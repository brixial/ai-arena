#!/bin/bash
# Secret scanner hook
# Checks for potential secrets in file content before write/edit
# Enhanced with better patterns based on security review

# Read the tool input from stdin
INPUT=$(cat)

# Get file path and content based on tool type
TOOL_NAME=$(echo "$INPUT" | jq -r '.tool_name // empty')
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')
CONTENT=""

if [ "$TOOL_NAME" = "Write" ]; then
    CONTENT=$(echo "$INPUT" | jq -r '.tool_input.content // empty')
elif [ "$TOOL_NAME" = "Edit" ]; then
    CONTENT=$(echo "$INPUT" | jq -r '.tool_input.new_string // empty')
fi

# Skip if no content to check
if [ -z "$CONTENT" ]; then
    exit 0
fi

# Skip known safe files (examples, templates, documentation)
if [[ "$FILE_PATH" =~ \.(md|txt|example|template|sample)$ ]] || \
   [[ "$FILE_PATH" =~ (README|EXAMPLE|TEMPLATE|\.example) ]]; then
    exit 0
fi

FOUND_SECRETS=""

# AWS Keys
if echo "$CONTENT" | grep -qE 'AKIA[0-9A-Z]{16}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - AWS Access Key ID"
fi
if echo "$CONTENT" | grep -qE 'ASIA[0-9A-Z]{16}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - AWS Session Token Key"
fi

# Google API Keys
if echo "$CONTENT" | grep -qE 'AIza[0-9A-Za-z\-_]{35}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - Google API Key"
fi

# OpenAI Keys (all variants)
if echo "$CONTENT" | grep -qE 'sk-[a-zA-Z0-9]{20,}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - OpenAI API Key"
fi
if echo "$CONTENT" | grep -qE 'sk-proj-[a-zA-Z0-9\-_]{20,}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - OpenAI Project Key"
fi

# Stripe Keys
if echo "$CONTENT" | grep -qE 'sk_live_[a-zA-Z0-9]{24,}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - Stripe Live Secret Key"
fi
if echo "$CONTENT" | grep -qE 'rk_live_[a-zA-Z0-9]{24,}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - Stripe Restricted Key"
fi

# GitHub Tokens
if echo "$CONTENT" | grep -qE 'ghp_[a-zA-Z0-9]{36}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - GitHub Personal Access Token"
fi
if echo "$CONTENT" | grep -qE 'gho_[a-zA-Z0-9]{36}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - GitHub OAuth Token"
fi
if echo "$CONTENT" | grep -qE 'github_pat_[a-zA-Z0-9]{22}_[a-zA-Z0-9]{59}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - GitHub Fine-grained Token"
fi

# GitLab Tokens
if echo "$CONTENT" | grep -qE 'glpat-[a-zA-Z0-9\-_]{20,}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - GitLab Personal Access Token"
fi

# DigitalOcean Tokens
if echo "$CONTENT" | grep -qE 'dop_v1_[a-f0-9]{64}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - DigitalOcean Personal Access Token"
fi
if echo "$CONTENT" | grep -qE 'doo_v1_[a-f0-9]{64}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - DigitalOcean OAuth Token"
fi

# Cloudflare
if echo "$CONTENT" | grep -qE '[a-z0-9]{37}'; then
    # Check if it looks like a Cloudflare API token (with context)
    if echo "$CONTENT" | grep -qiE 'cloudflare.*[a-z0-9]{37}|CF_API_TOKEN'; then
        FOUND_SECRETS="${FOUND_SECRETS}\n  - Possible Cloudflare API Token"
    fi
fi

# Private Keys (all types)
if echo "$CONTENT" | grep -qE '-----BEGIN (RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - Private Key"
fi
if echo "$CONTENT" | grep -qE '-----BEGIN PGP PRIVATE KEY BLOCK-----'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - PGP Private Key"
fi

# Database Connection Strings with embedded passwords
if echo "$CONTENT" | grep -qE '(postgres|postgresql|mysql|mongodb|redis)://[^:]+:[^@]+@[^/]+'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - Database URL with embedded credentials"
fi

# Azure
if echo "$CONTENT" | grep -qE 'DefaultEndpointsProtocol=https;AccountName=[^;]+;AccountKey=[a-zA-Z0-9+/=]{88}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - Azure Storage Connection String"
fi

# Slack
if echo "$CONTENT" | grep -qE 'xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[a-zA-Z0-9]{24}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - Slack Token"
fi
if echo "$CONTENT" | grep -qE 'https://hooks\.slack\.com/services/T[a-zA-Z0-9]+/B[a-zA-Z0-9]+/[a-zA-Z0-9]+'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - Slack Webhook URL"
fi

# NPM Tokens
if echo "$CONTENT" | grep -qE 'npm_[a-zA-Z0-9]{36}'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - NPM Access Token"
fi

# Passwords and secrets in environment variable format
if echo "$CONTENT" | grep -qiE '(PASSWORD|SECRET|API_KEY|AUTH_TOKEN|PRIVATE_KEY|CREDENTIALS|ACCESS_KEY)\s*[:=]\s*["\047][^"\047\$\{]{12,}["\047]'; then
    # Exclude template variables like ${VAR} or $VAR
    if ! echo "$CONTENT" | grep -qE '\$\{?[A-Z_]+\}?'; then
        FOUND_SECRETS="${FOUND_SECRETS}\n  - Hardcoded secret in environment variable"
    fi
fi

# JWT tokens (specific structure check)
if echo "$CONTENT" | grep -qE 'eyJ[a-zA-Z0-9_-]{10,}\.eyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]{10,}'; then
    # Only flag if not in a comment or example context
    if ! echo "$CONTENT" | grep -qE '(example|sample|test|mock).*eyJ'; then
        FOUND_SECRETS="${FOUND_SECRETS}\n  - JWT Token"
    fi
fi

# Base64-encoded secrets (high entropy check - simplified)
# Check for long base64 strings that look like secrets
if echo "$CONTENT" | grep -qE '[A-Za-z0-9+/]{40,}={0,2}' && \
   echo "$CONTENT" | grep -qiE '(secret|key|token|password|credential)'; then
    FOUND_SECRETS="${FOUND_SECRETS}\n  - Possible Base64-encoded secret"
fi

if [ -n "$FOUND_SECRETS" ]; then
    echo "🔐 POTENTIAL SECRET DETECTED"
    echo "File: $FILE_PATH"
    echo "Found:"
    echo -e "$FOUND_SECRETS"
    echo ""
    echo "Recommendations:"
    echo "  • Use environment variables or secret management (Vault, K8s Secrets)"
    echo "  • For templates, use placeholder syntax: \${SECRET_NAME}"
    echo "  • Run 'gitleaks detect' before committing"
    echo ""
    echo "If this is intentional (example/test), proceed with caution."
    # Don't block, just warn
fi

exit 0
