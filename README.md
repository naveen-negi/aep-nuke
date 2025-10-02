# AEP Nuke

Adobe Experience Platform Resource Deletion Utility

## Overview

AEP Nuke is a Python utility for safely deleting resources from Adobe Experience Platform. It handles the deletion of:

- **Dataflows** (source and destination)
- **Datasets**
- **Queries**
- **Query Templates**

The tool respects deletion dependencies and executes deletions in the correct sequence:

1. Dataflows (first - may depend on datasets)
2. Queries
3. Query Templates
4. Datasets (last - may be referenced by other resources)

## Features

- ✅ **OAuth authentication** - Automatic token retrieval and refresh (recommended)
- ✅ **Dry-run mode by default** - Preview deletions before executing
- ✅ **Two deletion modes** - Inclusive (delete specific) or Exclusive (delete all except specific)
- ✅ **Configurable via YAML** - Define all resources in a config file
- ✅ **Environment variable support** - Set credentials via env vars
- ✅ **Detailed logging** - Track every deletion attempt
- ✅ **Summary reporting** - Get success/error counts
- ✅ **JSON output** - Export results for further processing

## Installation

```bash
# Clone or download the repository
cd aep-nuke

# Install dependencies
pip install -r requirements.txt

# Or install as a package
pip install -e .
```

## Configuration

AEP Nuke supports two deletion modes:

### Mode 1: Inclusive (Delete Specific Resources)

Delete only the resources you specify.

```bash
cp config.example.yaml config.yaml
```

Edit `config.yaml`:

```yaml
api_key: "your-api-key-here"
org_id: "your-org-id-here"
access_token: "your-access-token-here"
sandbox_name: "prod"

deletion:
  mode: "inclusive"  # Delete only what you specify
  dry_run: true

  dataflows: ["flow-id-1", "flow-id-2"]
  datasets: ["dataset-id-1"]
  queries: ["query-id-1"]
  query_templates: ["template-id-1"]
```

### Mode 2: Exclusive (Delete Everything Except Specified Resources)

Delete ALL resources EXCEPT the ones you want to keep.

```bash
cp config.exclusive.example.yaml config.yaml
```

Edit `config.yaml`:

```yaml
api_key: "your-api-key-here"
org_id: "your-org-id-here"
access_token: "your-access-token-here"
sandbox_name: "prod"

deletion:
  mode: "exclusive"  # Delete everything EXCEPT what you specify
  dry_run: true

  # These resources will be KEPT (everything else deleted)
  exclude_dataflows: ["flow-to-keep-1"]
  exclude_datasets: ["dataset-to-keep-1", "dataset-to-keep-2"]
  exclude_queries: ["query-to-keep-1"]
  exclude_query_templates: ["template-to-keep-1"]
```

⚠️ **WARNING: Exclusive mode is very powerful and will delete ALL resources not in the exclude lists!**

### Mode 3: OAuth Authentication (Automatic Token Management)

**Recommended:** Use OAuth for automatic token retrieval and refresh.

```bash
cp config.oauth.example.yaml config.yaml
```

Edit `config.yaml`:

```yaml
api_key: "your-client-id"
org_id: "your-org-id"
sandbox_name: "prod"

oauth:
  client_id: "your-client-id"
  client_secret: "your-client-secret"
  # Optional: technical_account_id and scopes

deletion:
  mode: "inclusive"
  dry_run: true
  dataflows: ["flow-id-1"]
```

**Benefits:**
- ✅ No need to manually manage access tokens
- ✅ Automatic token refresh every 24 hours
- ✅ More secure - tokens never stored in config
- ✅ Works for long-running operations

**Get OAuth credentials from:**
1. Adobe Developer Console
2. Your Project → Credentials
3. OAuth Server-to-Server
4. Copy Client ID and Client Secret

### Alternative: Environment Variables

You can also set credentials via environment variables:

**Manual token:**
```bash
export AEP_API_KEY="your-api-key"
export AEP_ORG_ID="your-org-id"
export AEP_ACCESS_TOKEN="your-access-token"
export AEP_SANDBOX_NAME="prod"
```

**OAuth:**
```bash
export AEP_API_KEY="your-client-id"
export AEP_ORG_ID="your-org-id"
export AEP_CLIENT_ID="your-client-id"
export AEP_CLIENT_SECRET="your-client-secret"
export AEP_SANDBOX_NAME="prod"
```

## Usage

### Dry Run (Default - No Actual Deletions)

**Inclusive mode:**
```bash
python -m aep_nuke.cli -c config.yaml
```

**Exclusive mode:**
```bash
python -m aep_nuke.cli -c config.exclusive.yaml
```

This will:
- Validate your configuration
- Discover all resources (in exclusive mode)
- Show what would be deleted
- **Not actually delete anything**

### Live Mode (Actual Deletions)

⚠️ **WARNING: This will permanently delete resources!**

**Inclusive mode:**
```bash
python -m aep_nuke.cli -c config.yaml --live
```

**Exclusive mode (VERY DANGEROUS):**
```bash
python -m aep_nuke.cli -c config.exclusive.yaml --live
```

### Verbose Output

```bash
python -m aep_nuke.cli -c config.yaml -v
```

### Save Results to JSON

```bash
python -m aep_nuke.cli -c config.yaml --live -o results.json
```

### Using as Installed Command

If installed via `pip install -e .`:

```bash
aep-nuke -c config.yaml
aep-nuke -c config.yaml --live
```

## Deletion Sequence

The tool automatically handles deletion in the correct order:

```
1. Dataflows     → Deleted first (may reference datasets)
2. Queries       → Soft deleted
3. Query Templates → Deleted
4. Datasets      → Deleted last (may be referenced by other resources)
```

## API Endpoints Used

| Resource | Endpoint | Method | Success Code |
|----------|----------|--------|--------------|
| Dataflows | `/data/foundation/flowservice/flows/{id}` | DELETE | 204 |
| Queries | `/data/foundation/query/queries/{id}` | PATCH | 200/202 |
| Query Templates | `/data/foundation/query/query-templates/{id}` | DELETE | 202 |
| Datasets | `/data/foundation/catalog/dataSets/{id}` | DELETE | 200 |

## Authentication

AEP Nuke supports two authentication methods:

### 1. OAuth Server-to-Server (Recommended)

Automatic token management with OAuth credentials:

- **Client ID** (same as API Key)
- **Client Secret**
- **Organization ID**
- **Sandbox Name**

The tool automatically:
- Fetches access tokens on startup
- Refreshes tokens before expiration (24h)
- Handles token rotation seamlessly

### 2. Manual Access Token

Provide a pre-generated access token:

- **API Key** (`x-api-key`)
- **Organization ID** (`x-gw-ims-org-id`)
- **Access Token** (`Authorization: Bearer`)
- **Sandbox Name** (`x-sandbox-name`)

**Note:** Tokens expire after 24 hours and must be regenerated manually.

Refer to [Adobe Experience Platform API Authentication](https://experienceleague.adobe.com/en/docs/experience-platform/landing/api-authentication) for obtaining credentials.

## Safety Features

1. **Dry-run by default** - Must explicitly use `--live` flag
2. **Detailed logging** - Every action is logged
3. **Error handling** - Failures don't stop the entire process
4. **Summary reporting** - Clear success/error counts

## Example Output

### Inclusive Mode Example

```
2025-10-02 10:30:15 - aep_nuke.nuke - INFO - Starting AEP Nuke in DRY RUN - INCLUSIVE MODE
2025-10-02 10:30:15 - aep_nuke.nuke - INFO - Deleting 2 dataflows...
2025-10-02 10:30:15 - aep_nuke.deleters - INFO - [DRY RUN] Deleting dataflow: flow-id-1
2025-10-02 10:30:15 - aep_nuke.deleters - INFO - [DRY RUN] Deleting dataflow: flow-id-2
2025-10-02 10:30:15 - aep_nuke.nuke - INFO - Deleting 1 datasets...
2025-10-02 10:30:15 - aep_nuke.deleters - INFO - [DRY RUN] Deleting dataset: dataset-id-1

============================================================
DELETION SUMMARY
============================================================

DATAFLOWS:
  Total: 2
  Dry Run: 2

DATASETS:
  Total: 1
  Dry Run: 1

============================================================
```

### Exclusive Mode Example

```
2025-10-02 10:35:20 - aep_nuke.nuke - INFO - Starting AEP Nuke in DRY RUN - EXCLUSIVE MODE
2025-10-02 10:35:20 - aep_nuke.nuke - INFO - Exclusive mode: discovering all resources...
2025-10-02 10:35:20 - aep_nuke.discovery - INFO - Discovering all dataflows...
2025-10-02 10:35:21 - aep_nuke.discovery - INFO - Found 15 dataflows
2025-10-02 10:35:21 - aep_nuke.discovery - INFO - Found 42 datasets
2025-10-02 10:35:22 - aep_nuke.nuke - INFO - Will delete: 13 dataflows, 0 queries, 0 query templates, 40 datasets
2025-10-02 10:35:22 - aep_nuke.nuke - INFO - Deleting 13 dataflows...
2025-10-02 10:35:22 - aep_nuke.deleters - INFO - [DRY RUN] Deleting dataflow: flow-id-3
...

============================================================
DELETION SUMMARY
============================================================

DATAFLOWS:
  Total: 13
  Dry Run: 13

DATASETS:
  Total: 40
  Dry Run: 40

============================================================
```

## Error Handling

- **404 errors** - Resource not found (may already be deleted)
- **401/403 errors** - Authentication/authorization issues
- **Network errors** - Connection problems
- All errors are logged and reported in the summary

## Requirements

- Python 3.8+
- `requests` library
- `PyYAML` library

## License

MIT

## Disclaimer

⚠️ **Use at your own risk!** This tool permanently deletes resources from Adobe Experience Platform. Always test in a non-production sandbox first.

## Support

For AEP API documentation, visit:
- [Adobe Experience Platform Documentation](https://experienceleague.adobe.com/en/docs/experience-platform)
