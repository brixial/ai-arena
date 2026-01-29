# DigitalOcean CLI (doctl) Safety Rules

## ABSOLUTE PROHIBITION - DELETE OPERATIONS

**Claude Code MUST NEVER execute any `doctl` delete operation autonomously.**

This rule has NO exceptions. Even if a delete operation is necessary, required, or seems safe, Claude Code cannot execute it directly.

## Prohibited Commands (Non-Exhaustive)

Any `doctl` command containing these patterns is FORBIDDEN from direct execution:

```bash
# Compute
doctl compute droplet delete
doctl compute volume delete
doctl compute snapshot delete
doctl compute image delete
doctl compute load-balancer delete
doctl compute firewall delete
doctl compute floating-ip delete
doctl compute reserved-ip delete
doctl compute ssh-key delete
doctl compute cdn delete

# Kubernetes
doctl kubernetes cluster delete
doctl kubernetes cluster node-pool delete

# Databases
doctl databases delete
doctl databases pool delete
doctl databases replica delete
doctl databases user delete
doctl databases db delete
doctl databases firewalls remove

# Networking
doctl vpcs delete
doctl vpcs peerings delete

# Apps
doctl apps delete

# Registry
doctl registry delete
doctl registry repository delete-manifest
doctl registry repository delete-tag
doctl registry garbage-collection start

# Storage / Spaces
doctl spaces delete

# Domains
doctl compute domain delete
doctl compute domain records delete

# Projects
doctl projects delete

# Any command with 'delete', 'destroy', 'remove', 'purge' in context of doctl
```

## Required Protocol for Delete Operations

When a delete operation on DigitalOcean infrastructure is needed, Claude Code MUST:

### Step 1: Show the Exact Command
Display the complete command that would be executed:
```
PROPOSED DELETE COMMAND:
doctl <full command with all flags>
```

### Step 2: Provide Extreme Detail
Explain in detail:
- **What resource(s) will be deleted**: Name, ID, region, specifications
- **Why this deletion is needed**: The reason/context
- **Impact assessment**: What depends on this resource, potential downtime
- **Reversibility**: Whether this can be undone, backup status
- **Cost implications**: Any billing changes
- **Alternative approaches**: If deletion can be avoided

### Step 3: Wait for Explicit Authorization
The operation can ONLY proceed if the user responds with the EXACT phrase:

```
i agree <YOUR_NAME>
```

Any other response (including "yes", "ok", "proceed", "do it", "approved") is NOT sufficient.

> **Note:** Replace `<YOUR_NAME>` with your actual name to personalize this safety rule.

### Step 4: Verify Before Execution
After receiving authorization, confirm once more before executing.

## Example Interaction

```
User: Delete the staging droplet that's no longer needed

Claude: I cannot execute doctl delete operations directly. Here's what you need to know:

PROPOSED DELETE COMMAND:
doctl compute droplet delete 123456789 --force

DETAILED ANALYSIS:
- Resource: Droplet "staging-api-server" (ID: 123456789)
- Region: fra1 (Frankfurt)
- Specs: s-2vcpu-4gb, 80GB SSD
- Created: 2024-01-15
- IP: 164.90.xxx.xxx

IMPACT:
- This droplet will be permanently destroyed
- All data on the droplet will be lost
- Associated floating IPs will be released
- DNS records pointing to this IP will break

REVERSIBILITY:
- This action is IRREVERSIBLE
- No snapshots exist for this droplet
- Recommend creating a snapshot first if data preservation needed

ALTERNATIVES:
- Power off instead: `doctl compute droplet-action power-off 123456789`
- Create snapshot first: `doctl compute droplet-action snapshot 123456789 --snapshot-name staging-backup`

To authorize this deletion, please respond with exactly:
"i agree <YOUR_NAME>"

Or you can run the command yourself:
doctl compute droplet delete 123456789 --force
```

## Self-Execution Option

Claude Code should ALWAYS offer the user the option to run the command themselves:
- Provide the exact command to copy-paste
- This is the preferred approach for delete operations
- The infrastructure owner maintains direct control

## Rationale

Infrastructure deletion is irreversible and can cause:
- Data loss
- Service outages
- Billing issues
- Security incidents
- Compliance violations

This safeguard ensures the infrastructure owner maintains explicit control over destructive operations.
