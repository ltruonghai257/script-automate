# Phase 3: Resilience - Context

**Gathered:** 2026-05-09
**Status:** Ready for planning

<domain>
## Phase Boundary

Add robustness to the automation loop. This includes handling network blips with retries, classifying and recovering from errors (validation, auth, site failures), saving progress to allow resuming after interruptions, and capturing failure artifacts (screenshots) for visual debugging.

Phase 2 delivers: working form-filling loop. Phase 3 makes this loop "resilient" enough for unattended long runs.

</domain>

<decisions>
## Implementation Decisions

### Progress Tracking & Error Logging
- **D-01:** Use an external JSON file `.session/progress.json` to store state.
- **D-02:** Track the `last_successful_index` to allow resuming from where the script left off.
- **D-03:** Maintain a `failures` list in the JSON file. Each entry includes:
  - Row index and patient name
  - Specific error message/reason
  - Timestamp
  - Path to the failure screenshot
- **D-04:** Check for existing progress at startup and prompt (or auto-resume) to continue.

### Retry Strategy & Backoff
- **D-05:** Implement a standard 3-retry strategy for transient errors (network, timeout, site-unresponsiveness).
- **D-06:** Use exponential backoff: 2s, 4s, 8s delays between retries.
- **D-07:** Differentiate retryable errors (timeouts, network blips) from terminal errors (bad selectors, permissions).

### Error Classification & Recovery
- **D-08:** **Validation Errors**: If the site displays a data validation error (e.g., "Invalid ID"), the script must:
  1. Capture a screenshot.
  2. Log the error and row details to the progress JSON.
  3. Skip the current row and continue to the next one.
- **D-09:** **Authentication Failures**: If the session expires or login fails mid-run, the script should attempt continuous re-login until successful (or a max threshold is reached, though the preference is to keep trying).

### Failure Artifacts
- **D-10:** Capture a `.png` screenshot of the browser window on every failure (after retries exhausted or on validation error).
- **D-11:** Save screenshots to `.session/failures/` with naming convention `fail_row_{index}_{timestamp}.png`.
- **D-12:** Do not save HTML source by default unless explicitly needed for a specific debugging session.

### Claude's Discretion
- Exact JSON schema for `progress.json`.
- Mapping of specific Playwright/Python exceptions to "retryable" vs "skip" categories.
- UI/CLI feedback for retry attempts and skip events.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project
- `.planning/PROJECT.md` — Project scope, constraints, key decisions
- `.planning/REQUIREMENTS.md` — RESIL-01–04 requirements with success criteria
- `.planning/ROADMAP.md` — Phase 3 success criteria and requirement mapping

### Existing Code
- `form_automation.py` — The main script where the processing loop and error handling logic resides.
- `.planning/phases/01-setup-and-auth/01-CONTEXT.md` — Session persistence (storage_state) details.
- `.planning/phases/02-form-automation/02-CONTEXT.md` — Form filling flow and human behavior patterns.

### No external specs — requirements fully captured in decisions above

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `try/except` patterns in `main()` — wrap the row processing loop with these resilience features.
- `.session/` directory — reuse for progress and failure logs.
- `HumanBehaviorSimulator` — use its `random_delay` during backoff if appropriate.

### Established Patterns
- Sequential `for` loop over rows — naturally supports "resume from index N".
- Print-based progress reporting — extend with "Retry attempt X..." and "Row N skipped..." messages.

### Integration Points
- `main()` row loop — entry point for progress checking and update logic.
- `fill_form_from_excel()` — wrap internal field actions or the whole function call with retry logic.
- `ensure_authenticated()` — entry point for continuous re-login logic.

</code_context>

<specifics>
## Specific Ideas

- "I want the script to keep running even if one patient has bad data in Excel."
- "The JSON log should tell me exactly WHY a row failed so I can fix it later."

</specifics>

<deferred>
## Deferred Ideas

- None — discussion stayed within phase scope.

</deferred>

---

*Phase: 03-resilience*
*Context gathered: 2026-05-09*
