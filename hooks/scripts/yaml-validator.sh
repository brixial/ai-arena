#!/bin/bash
# YAML validator hook
# Validates YAML syntax before write/edit operations on YAML files

# Read the tool input from stdin
INPUT=$(cat)

# Get file path
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

# Only check YAML files
if [[ ! "$FILE_PATH" =~ \.(ya?ml)$ ]]; then
    exit 0
fi

# Get content
TOOL_NAME=$(echo "$INPUT" | jq -r '.tool_name // empty')
CONTENT=""

if [ "$TOOL_NAME" = "Write" ]; then
    CONTENT=$(echo "$INPUT" | jq -r '.tool_input.content // empty')
fi

# Skip if no content (Edit operations are harder to validate pre-write)
if [ -z "$CONTENT" ]; then
    exit 0
fi

# Validate YAML syntax
VALIDATION_ERROR=$(echo "$CONTENT" | python3 -c "
import sys
import yaml
try:
    yaml.safe_load(sys.stdin.read())
except yaml.YAMLError as e:
    print(f'YAML Error: {e}')
    sys.exit(1)
" 2>&1)

if [ $? -ne 0 ]; then
    echo "⚠️  YAML VALIDATION FAILED"
    echo "File: $FILE_PATH"
    echo ""
    echo "$VALIDATION_ERROR"
    echo ""
    echo "Please fix the YAML syntax before proceeding."
    # This is a warning, not a block
fi

exit 0
