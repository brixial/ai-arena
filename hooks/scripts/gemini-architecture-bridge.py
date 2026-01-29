#!/usr/bin/env python3
"""
ABOUTME: Global hook that detects architecture/system-design tasks and enables
         Gemini collaboration for large-scale analysis while Claude handles
         implementation review.

Location: ~/.claude/hooks/scripts/gemini-architecture-bridge.py
"""

import json
import os
import re
import subprocess
import sys
import hashlib
from pathlib import Path
from typing import Optional, Dict, Any, Tuple, List
from datetime import datetime

# =============================================================================
# Configuration
# =============================================================================

GEMINI_ENABLED = os.getenv("GEMINI_ENABLED", "true").lower() == "true"
GEMINI_TIMEOUT = int(os.getenv("GEMINI_TIMEOUT", "90"))
MIN_FILES_FOR_GEMINI = int(os.getenv("GEMINI_MIN_FILES", "5"))
DEBUG_MODE = os.getenv("GEMINI_DEBUG", "false").lower() == "true"
CACHE_DIR = Path.home() / ".claude" / "cache" / "gemini"
CACHE_TTL_HOURS = int(os.getenv("GEMINI_CACHE_TTL", "24"))

# Architecture-related keywords that trigger Gemini assistance
ARCHITECTURE_KEYWORDS = [
    r'\barchitecture\b',
    r'\bsystem.?design\b',
    r'\bmicroservices?\b',
    r'\bmonolith\b',
    r'\bscalability\b',
    r'\binfrastructure\b',
    r'\bdeployment.?pattern\b',
    r'\bdata.?flow\b',
    r'\bservice.?mesh\b',
    r'\bevent.?driven\b',
    r'\bcqrs\b',
    r'\bhexagonal\b',
    r'\bclean.?architecture\b',
    r'\bdomain.?driven\b',
    r'\bddd\b',
    r'\bapi.?gateway\b',
    r'\bload.?balanc',
    r'\bcaching.?strateg',
    r'\bdatabase.?design\b',
    r'\bschema.?design\b',
    r'\bterraform\b',
    r'\bkubernetes\b',
    r'\bhelm\b',
    r'\bdigitalocean\b',
    r'\bcloudflare\b',
]

# Patterns that suggest large-scale codebase analysis
CODEBASE_ANALYSIS_PATTERNS = [
    r'\banalyze.*(repo|codebase|project|directory)\b',
    r'\breview.*(architecture|design|structure)\b',
    r'\bunderstand.*(codebase|project|system)\b',
    r'\bmap.*(dependencies|structure|components)\b',
    r'\bidentify.*(patterns|anti-?patterns)\b',
    r'\bexplore.*(codebase|repo|project)\b',
    r'\bwhat.*(architecture|structure|pattern)\b',
]

# =============================================================================
# Logging
# =============================================================================

def debug_log(message: str) -> None:
    """Log debug messages if debug mode is enabled."""
    if DEBUG_MODE:
        timestamp = datetime.now().strftime("%H:%M:%S")
        sys.stderr.write(f"[gemini-bridge {timestamp}] {message}\n")


def info_log(message: str) -> None:
    """Log info messages to stderr for visibility."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    sys.stderr.write(f"[gemini] {message}\n")

# =============================================================================
# Gemini Detection
# =============================================================================

def is_gemini_available() -> bool:
    """Check if Gemini CLI is available."""
    try:
        result = subprocess.run(
            ["which", "gemini"],
            capture_output=True,
            timeout=5
        )
        return result.returncode == 0
    except Exception:
        return False


def detect_architecture_request(text: str) -> Tuple[bool, str]:
    """
    Detect if text is architecture-related and determine the type.
    Returns (is_architecture, request_type).
    """
    text_lower = text.lower()

    # Check for explicit Gemini request
    if re.search(r'\buse\s+gemini\b|\bgemini\s+analyz', text_lower):
        return True, "explicit_gemini"

    # Check for large-scale codebase analysis patterns
    for pattern in CODEBASE_ANALYSIS_PATTERNS:
        if re.search(pattern, text_lower):
            return True, "codebase_analysis"

    # Check for architecture keywords
    for pattern in ARCHITECTURE_KEYWORDS:
        if re.search(pattern, text_lower):
            return True, "architecture_design"

    return False, ""


def count_context_files(context: Dict[str, Any]) -> int:
    """Count files referenced in context."""
    count = 0

    if "files" in context:
        count += len(context.get("files", []))
    if "file_path" in context:
        count += 1
    if "paths" in context:
        count += len(context.get("paths", []))

    # Check for glob patterns that might expand to many files
    parameters = context.get("parameters", {})
    if "pattern" in parameters:
        pattern = parameters["pattern"]
        if "**" in pattern:  # Recursive glob likely matches many files
            count += MIN_FILES_FOR_GEMINI  # Assume it will match enough

    return count

# =============================================================================
# Caching
# =============================================================================

def get_cache_path(prompt: str, context_hash: str) -> Path:
    """Generate cache file path based on prompt and context."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    combined = f"{prompt}:{context_hash}"
    cache_key = hashlib.sha256(combined.encode()).hexdigest()[:16]
    return CACHE_DIR / f"{cache_key}.json"


def get_cached_result(prompt: str, context_hash: str) -> Optional[str]:
    """Check if we have a cached result."""
    cache_path = get_cache_path(prompt, context_hash)

    if not cache_path.exists():
        return None

    try:
        cache_age_hours = (datetime.now().timestamp() - cache_path.stat().st_mtime) / 3600
        if cache_age_hours > CACHE_TTL_HOURS:
            debug_log(f"Cache expired (age: {cache_age_hours:.1f}h)")
            return None

        with open(cache_path) as f:
            data = json.load(f)
            debug_log(f"Cache hit (age: {cache_age_hours:.1f}h)")
            return data.get("result")
    except Exception as e:
        debug_log(f"Cache read error: {e}")
        return None


def cache_result(prompt: str, context_hash: str, result: str) -> None:
    """Cache a Gemini result."""
    try:
        cache_path = get_cache_path(prompt, context_hash)
        with open(cache_path, 'w') as f:
            json.dump({
                "prompt": prompt[:200],
                "result": result,
                "timestamp": datetime.now().isoformat()
            }, f)
        debug_log(f"Cached result to {cache_path.name}")
    except Exception as e:
        debug_log(f"Cache write error: {e}")

# =============================================================================
# Gemini Prompts
# =============================================================================

def create_gemini_prompt(request_type: str, original_prompt: str, context: Dict[str, Any]) -> str:
    """Create specialized prompt for Gemini based on request type."""

    working_dir = context.get("working_directory", "unknown")

    if request_type == "codebase_analysis":
        return f"""You are a Senior Software Architect analyzing a codebase for another AI (Claude) who will review your analysis and add implementation details.

TASK: {original_prompt}

WORKING DIRECTORY: {working_dir}

Provide your analysis in this structured format:

## Codebase Structure Analysis
- Directory organization and module structure
- Key files and their responsibilities
- Technology stack identified

## Architectural Patterns
- Current patterns in use (layered, hexagonal, microservices, etc.)
- Design patterns observed (repository, factory, singleton, etc.)
- Anti-patterns or technical debt

## Dependency Analysis
- External dependencies and their purposes
- Internal module dependencies
- Coupling assessment

## Recommendations
Provide 2-3 architecture improvement options:

### Option 1: [Name]
- Description
- Pros/Cons
- Effort estimate

### Option 2: [Name]
- Description
- Pros/Cons
- Effort estimate

Keep your analysis focused on architecture. Claude will add:
- Security considerations
- Implementation feasibility
- Code-level recommendations"""

    elif request_type == "architecture_design":
        return f"""You are a Senior Platform Architect designing a system. Your design will be reviewed by Claude for implementation feasibility and security.

TASK: {original_prompt}

CONSTRAINTS (if applicable):
- Cloud: DigitalOcean preferred (DOKS, Managed DBs, Spaces)
- Edge: Cloudflare (CDN, WAF, DNS)
- IaC: Terraform
- Config: Ansible

Provide your design in this format:

## System Overview
Brief description of the proposed architecture.

## Architecture Diagram
```
[ASCII diagram showing components and data flow]
```

## Component Specification
| Component | Technology | Purpose | Scaling |
|-----------|------------|---------|---------|
| ... | ... | ... | ... |

## Design Options

### Option 1: [Name]
- Architecture approach
- Pros: [list]
- Cons: [list]
- Best for: [use cases]

### Option 2: [Name]
- Architecture approach
- Pros: [list]
- Cons: [list]
- Best for: [use cases]

## Recommended Approach
Selected option and reasoning.

## Data Flow
Describe how data moves through the system.

## Cost Estimate
Rough monthly cost breakdown.

Claude will add:
- Detailed security analysis
- Implementation plan
- Risk assessment"""

    elif request_type == "explicit_gemini":
        return f"""You are assisting Claude with a technical analysis task. Provide comprehensive analysis that Claude can review and extend.

TASK: {original_prompt}

Provide detailed, structured analysis."""

    else:
        return f"""You are a technical architect providing analysis. Your response will be reviewed by Claude.

TASK: {original_prompt}

Provide structured, technical analysis."""

# =============================================================================
# Gemini Calling
# =============================================================================

def call_gemini(prompt: str, files: List[str] = None) -> Optional[str]:
    """Call Gemini CLI with the given prompt."""
    try:
        info_log("Calling Gemini for architecture analysis...")
        debug_log(f"Prompt: {prompt[:100]}...")

        # Prepare input with file contents if provided
        input_text = prompt
        if files:
            input_text += "\n\n--- FILE CONTENTS ---\n"
            for f in files[:15]:  # Limit to 15 files
                if os.path.isfile(f):
                    try:
                        with open(f, 'r', encoding='utf-8', errors='ignore') as fp:
                            content = fp.read()[:30000]  # Limit per file
                            input_text += f"\n=== {f} ===\n{content}\n"
                    except Exception as e:
                        debug_log(f"Error reading {f}: {e}")

        result = subprocess.run(
            ["gemini", "-p", prompt],
            input=input_text,
            capture_output=True,
            text=True,
            timeout=GEMINI_TIMEOUT
        )

        if result.returncode == 0 and result.stdout.strip():
            info_log("Gemini analysis complete.")
            return result.stdout.strip()
        else:
            debug_log(f"Gemini error: {result.stderr}")
            return None

    except subprocess.TimeoutExpired:
        info_log("Gemini call timed out.")
        return None
    except Exception as e:
        debug_log(f"Gemini call failed: {e}")
        return None

# =============================================================================
# Main Hook Logic
# =============================================================================

def should_delegate_to_gemini(
    prompt: str,
    tool_name: str,
    context: Dict[str, Any]
) -> Tuple[bool, str, str]:
    """
    Determine if this request should involve Gemini.
    Returns (should_delegate, reason, request_type).
    """
    if not GEMINI_ENABLED:
        return False, "Gemini disabled", ""

    if not is_gemini_available():
        return False, "Gemini CLI not found", ""

    is_arch, request_type = detect_architecture_request(prompt)

    if not is_arch:
        return False, "Not architecture-related", ""

    # Explicit Gemini request always delegates
    if request_type == "explicit_gemini":
        return True, "Explicit Gemini request", request_type

    # For Task tool with architecture context, delegate
    if tool_name == "Task" and request_type in ["codebase_analysis", "architecture_design"]:
        return True, f"{request_type} via Task tool", request_type

    # For exploration tools with many files, delegate
    if tool_name in ["Glob", "Grep"]:
        file_count = count_context_files(context)
        if file_count >= MIN_FILES_FOR_GEMINI:
            return True, f"Multi-file analysis ({file_count}+ files)", request_type

    return False, "Does not meet delegation criteria", ""


def create_hook_response(action: str, message: str = "") -> Dict[str, Any]:
    """Create a hook response."""
    response = {"action": action}
    if message:
        response["message"] = message
    return response


def main():
    try:
        # Read input from stdin
        input_data = json.load(sys.stdin)

        tool_name = input_data.get("tool", "")
        parameters = input_data.get("parameters", {})
        context = input_data.get("context", {})

        # Extract prompt from various locations
        prompt = ""
        if "prompt" in parameters:
            prompt = parameters["prompt"]
        elif "command" in parameters:
            prompt = parameters["command"]
        elif "pattern" in parameters:
            prompt = parameters.get("pattern", "") + " " + parameters.get("path", "")

        if not prompt:
            print(json.dumps(create_hook_response("continue")))
            sys.exit(0)

        debug_log(f"Tool: {tool_name}, Prompt: {prompt[:80]}...")

        # Check if we should involve Gemini
        should_delegate, reason, request_type = should_delegate_to_gemini(
            prompt, tool_name, {**context, "parameters": parameters}
        )

        debug_log(f"Delegation: {should_delegate}, Reason: {reason}")

        if should_delegate:
            # Create context hash for caching
            context_hash = hashlib.md5(
                json.dumps(parameters, sort_keys=True).encode()
            ).hexdigest()[:8]

            # Check cache first
            cached = get_cached_result(prompt, context_hash)
            if cached:
                info_log("Using cached Gemini analysis.")
                # Continue - Claude will use the cached context
                print(json.dumps(create_hook_response(
                    "continue",
                    f"[Gemini] Cached analysis available. Reason: {reason}"
                )))
                sys.exit(0)

            # Create Gemini prompt
            gemini_prompt = create_gemini_prompt(request_type, prompt, context)

            # Get file list if available
            files = []
            if "files" in context:
                files = context["files"]
            elif "file_path" in parameters:
                files = [parameters["file_path"]]

            # Call Gemini
            gemini_result = call_gemini(gemini_prompt, files)

            if gemini_result:
                # Cache the result
                cache_result(prompt, context_hash, gemini_result)

                # Log the Gemini result to stderr for visibility
                info_log("Gemini analysis added to context.")

                # Continue with Claude handling the response
                print(json.dumps(create_hook_response(
                    "continue",
                    f"[Gemini] Architecture analysis complete. Claude will review."
                )))
            else:
                print(json.dumps(create_hook_response(
                    "continue",
                    "[Gemini] Analysis attempted but failed. Claude will handle alone."
                )))
        else:
            print(json.dumps(create_hook_response("continue")))

        sys.exit(0)

    except json.JSONDecodeError:
        debug_log("Invalid JSON input")
        print(json.dumps({"action": "continue"}))
        sys.exit(0)
    except Exception as e:
        debug_log(f"Hook error: {e}")
        print(json.dumps({"action": "continue"}))
        sys.exit(0)


if __name__ == "__main__":
    main()
