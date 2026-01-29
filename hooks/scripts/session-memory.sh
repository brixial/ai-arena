#!/bin/bash
# Session memory persistence hook
# Saves/loads context between sessions

MEMORY_DIR="$HOME/.claude/memory"
MEMORY_FILE="$MEMORY_DIR/session-context.md"

# Ensure memory directory exists
mkdir -p "$MEMORY_DIR"

# Read event type from environment or argument
EVENT_TYPE="${1:-SessionStart}"

case "$EVENT_TYPE" in
    "SessionStart")
        # Load previous context if exists
        if [ -f "$MEMORY_FILE" ]; then
            echo "📝 Previous session context loaded:"
            echo "─────────────────────────────────"
            cat "$MEMORY_FILE"
            echo "─────────────────────────────────"
            echo ""
            echo "To clear this context, delete: $MEMORY_FILE"
        fi
        ;;

    "SessionEnd"|"PreCompact")
        # This would be called with context to save
        # For now, just ensure the directory exists
        # Context saving would need to be done by Claude itself
        if [ -n "$2" ]; then
            echo "$2" > "$MEMORY_FILE"
            echo "💾 Session context saved to $MEMORY_FILE"
        fi
        ;;

    "clear")
        rm -f "$MEMORY_FILE"
        echo "🗑️  Session context cleared"
        ;;
esac

exit 0
