#!/bin/bash
# Pre-deploy safety check hook
# Triggers on kubectl apply, helm install/upgrade to production

# Read the tool input from stdin
INPUT=$(cat)

# Extract the command
COMMAND=$(echo "$INPUT" | jq -r '.tool_input.command // empty')

# Check if this is a production deployment
is_production_deploy() {
    local cmd="$1"

    # Check for production namespace indicators
    if echo "$cmd" | grep -qE "(kubectl apply|kubectl create|helm install|helm upgrade)"; then
        if echo "$cmd" | grep -qiE "(-n|--namespace)[ =]*(prod|production|prd)"; then
            return 0
        fi
        # Check for production context
        if echo "$cmd" | grep -qiE "(--context)[ =]*(prod|production)"; then
            return 0
        fi
    fi
    return 1
}

# Check for dangerous operations
is_dangerous_operation() {
    local cmd="$1"

    # Force delete
    if echo "$cmd" | grep -qE "kubectl delete.*--force"; then
        echo "DANGEROUS: Force delete operation"
        return 0
    fi

    # Delete namespace
    if echo "$cmd" | grep -qE "kubectl delete (ns|namespace)"; then
        echo "DANGEROUS: Namespace deletion"
        return 0
    fi

    # Helm delete/uninstall in production
    if echo "$cmd" | grep -qE "helm (delete|uninstall).*(-n|--namespace)[ =]*(prod|production)"; then
        echo "DANGEROUS: Helm uninstall in production"
        return 0
    fi

    return 1
}

if [ -n "$COMMAND" ]; then
    # Check for dangerous operations
    DANGER_MSG=$(is_dangerous_operation "$COMMAND")
    if [ $? -eq 0 ]; then
        echo "⚠️  SAFETY CHECK: $DANGER_MSG"
        echo "Command: $COMMAND"
        echo ""
        echo "This operation requires explicit confirmation."
        exit 0  # Don't block, just warn
    fi

    # Check for production deployments
    if is_production_deploy "$COMMAND"; then
        echo "🚨 PRODUCTION DEPLOYMENT DETECTED"
        echo "Command: $COMMAND"
        echo ""
        echo "Checklist before proceeding:"
        echo "  □ Changes tested in staging"
        echo "  □ Rollback plan ready"
        echo "  □ Monitoring dashboard open"
        echo "  □ Team notified"
        exit 0  # Don't block, just remind
    fi
fi

# Pass through silently for non-deployment commands
exit 0
