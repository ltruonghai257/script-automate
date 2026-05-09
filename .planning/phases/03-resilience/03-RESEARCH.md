# Phase 3: Resilience - Research

**Researched:** 2026-05-09
**Domain:** Automation Resilience and Error Recovery
**Confidence:** HIGH

## Summary

This research establishes the patterns and technical requirements for making the Medinet form automation resilient to transient failures and data issues. The primary focus is on implementing a robust retry mechanism with exponential backoff, state persistence for crash recovery, and automated failure artifact collection.

**Primary recommendation:** Use a custom exception classifier to distinguish between transient network issues (retryable) and permanent data/logic errors (log and skip), while maintaining a persistent checkpoint in `.session/progress.json` to allow seamless resuming.

<user_constraints>
## User Constraints (from 03-CONTEXT.md)

### Locked Decisions
- **D-01:** Use an external JSON file `.session/progress.json` to store state.
- **D-02:** Track the `last_successful_index` to allow resuming from where the script left off.
- **D-03:** Maintain a `failures` list in the JSON file. Each entry includes:
  - Row index and patient name
  - Specific error message/reason
  - Timestamp
  - Path to the failure screenshot
- **D-04:** Check for existing progress at startup and prompt (or auto-resume) to continue.
- **D-05:** Implement a standard 3-retry strategy for transient errors (network, timeout, site-unresponsiveness).
- **D-06:** Use exponential backoff: 2s, 4s, 8s delays between retries.
- **D-07:** Differentiate retryable errors (timeouts, network blips) from terminal errors (bad selectors, permissions).
- **D-08:** **Validation Errors**: Capture screenshot, log error, skip row, continue.
- **D-09:** **Authentication Failures**: Attempt continuous re-login until successful.
- **D-10:** Capture a `.png` screenshot of the browser window on every failure.
- **D-11:** Save screenshots to `.session/failures/` with naming convention `fail_row_{index}_{timestamp}.png`.
- **D-12:** Do not save HTML source by default.

### the agent's Discretion
- Exact JSON schema for `progress.json`.
- Mapping of specific Playwright/Python exceptions to "retryable" vs "skip" categories.
- UI/CLI feedback for retry attempts and skip events.

### Deferred Ideas (OUT OF SCOPE)
- None.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| RESIL-01 | Retries with exponential backoff | Classified Playwright exceptions and defined `asyncio.sleep` backoff pattern. |
| RESIL-02 | Save progress and resume | Defined JSON schema and `normalized_rows` slicing logic. |
| RESIL-03 | Error classification and recovery | Identified transient network codes vs terminal logic errors. |
| RESIL-04 | Screenshot on failure | Verified Playwright `page.screenshot` async patterns and directory structure. |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Retry Logic | Controller (Python) | Client (Playwright) | Python handles the loop and backoff timing. |
| State Persistence | Persistence (JSON) | — | `.session/progress.json` is the source of truth for progress. |
| Error Classification | Logic (Python) | — | Decides whether to retry, skip, or abort based on exception type. |
| Artifact Capture | Client (Playwright) | FS (Local) | Playwright captures the image; local FS stores it. |
| Session Recovery | Logic (Python) | Client (Playwright) | Script detects expiry and re-runs auth flow. |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Playwright | ^1.48.0 | Browser automation | Native async support, robust locators. |
| Pandas | ^2.2.0 | Data management | Industry standard for Excel/tabular data. |
| JSON | Built-in | State storage | Human-readable, native Python support. |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|--------------|
| asyncio | Built-in | Async orchestration | Essential for Playwright's async loop. |
| Pathlib | Built-in | Path management | Safer and more modern than `os.path`. |

## Architecture Patterns

### System Architecture Diagram

```
[ Excel File ]
      |
      v
[ Normalized Rows ] <------------------ [ progress.json ]
      |                                      |
      v                                      |
[ Processing Loop ] <------------------------+
      |
      +-- [ Retry Manager ] (3 attempts, exp. backoff)
      |         |
      |         +-- Success? --> [ Update Progress ] --> [ Next Row ]
      |         |
      |         +-- Transient Error? --> [ Backoff & Retry ]
      |         |
      |         +-- Terminal/Data Error? --> [ Capture Screenshot ] --> [ Log Failure ] --> [ Skip Row ]
      |
      +-- [ Auth Monitor ] (Detects logout, triggers re-login)
```

### Recommended Project Structure
```
.session/
├── progress.json       # Current index and failure logs
├── medinet_session.json # Playwright storage_state
└── failures/           # Screenshot repository
    └── fail_row_N_timestamp.png
```

### Pattern 1: Exception Classification
Distinguish between errors that benefit from retrying and those that represent static failures.

**What:** A helper function to inspect `playwright.async_api.Error`.
**Example:**
```python
def is_retryable(error):
    if isinstance(error, TimeoutError): return True
    msg = str(error).lower()
    retryable_codes = ["net::err_connection_reset", "net::err_name_not_resolved", "net::err_timed_out"]
    return any(code in msg for code in retryable_codes)
```

### Pattern 2: Resumable Loop
Start the iteration from a saved offset.

**Example:**
```python
start_index = progress.get("last_successful_index", -1) + 1
for i, row in enumerate(normalized_rows[start_index:], start=start_index):
    # Process
```

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Screenshot handling | Custom file binary ops | `page.screenshot(path=...)` | Playwright handles image encoding and timing. |
| JSON Serialization | String templates | `json.dump()` | Handles escaping and nesting correctly. |
| Fuzzy Matching | Custom edit-distance | `thefuzz` / `scikit-learn` | Already integrated and tested in Phase 2. |

## Common Pitfalls

### Pitfall 1: Hard Retries on Terminal Errors
**What goes wrong:** Retrying a "Selector not found" error caused by a site update or bad data.
**How to avoid:** Only retry if `is_retryable` is true. Terminal errors should be logged as failures and the row skipped.

### Pitfall 2: Stale Screenshots
**What goes wrong:** Reusing the same filename for multiple failures, overwriting debug info.
**How to avoid:** Use `timestamp` and `index` in the filename as decided in D-11.

### Pitfall 3: Infinite Auth Loops
**What goes wrong:** Re-logging in fails repeatedly, but script keeps trying forever.
**How to avoid:** Set a `max_auth_retries` (e.g., 5) before aborting the entire script.

## Code Examples

### Exponential Backoff Retry Loop
```python
# Source: [Derived from Playwright Best Practices & Python Async Patterns]
async def execute_with_retry(action, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await action()
        except Exception as e:
            if is_retryable(e) and attempt < max_retries - 1:
                delay = 2 ** (attempt + 1)
                print(f"Retrying in {delay}s...")
                await asyncio.sleep(delay)
            else:
                raise e
```

### State Persistence Update
```python
def update_progress(index, status="success", error_details=None):
    with open(".session/progress.json", "r+") as f:
        data = json.load(f)
        if status == "success":
            data["last_successful_index"] = index
        else:
            data["failures"].append({
                "index": index,
                **error_details
            })
        f.seek(0)
        json.dump(data, f, indent=2)
        f.truncate()
```

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | All network errors contain `net::ERR` strings in Playwright Python | Pattern 1 | Some network errors might be missed if strings differ from JS version. |
| A2 | Pandas `normalized_rows` index matches the row number in Excel | Pattern 2 | Off-by-one errors in logging/resuming. |

## Open Questions (RESOLVED)

1. **RESOLVED: How should we handle a crash during the `update_progress` call itself?**
   - *Recommendation:* Write to a temp file and rename (atomic swap) to prevent JSON corruption.
2. **RESOLVED: What happens if the Excel file is modified while a resumed run is in progress?**
   - *Recommendation:* Warn the user that the file should not change during the automation cycle.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3 | Runtime | ✓ | 3.12+ | — |
| Playwright | Automation | ✓ | 1.48+ | — |
| .session/ | Persistence | ✓ | — | Create directory |

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V5 Input Validation | yes | Row-level validation check; skip on failure. |
| V6 Cryptography | no | N/A (credentials handled by env). |

### Known Threat Patterns for Playwright/Python

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Credential Leak in Logs | Information Disclosure | Ensure `MEDINET_PASSWORD` is never printed to console or logged to `progress.json`. |
| Excessive Retries (DoS) | Availability | Exponential backoff and max retry limits. |

## Sources

### Primary (HIGH confidence)
- [Playwright Python Docs] - Error handling and screenshot APIs.
- [Python Asyncio Docs] - Sleep and task management.

### Secondary (MEDIUM confidence)
- [Community Forums] - List of common `net::ERR` codes for Chromium.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - Verified via local context.
- Architecture: HIGH - Follows project constraints and standard Python patterns.
- Pitfalls: MEDIUM - Based on common automation experience.

**Research date:** 2026-05-09
**Valid until:** 2026-06-09
