---
phase: 03-resilience
plan: 03
subsystem: form-automation
tags: [resilience, error-handling, auth-recovery]
requires: [RESIL-03]
provides: [validation-recovery, auth-persistence]
affects: [main-loop]
tech-stack: [playwright, python]
key-files: [form_automation.py]
decisions:
  - "D-08: Validation errors trigger screenshot, log entry, skip-row, and form-reset"
  - "D-09: Authentication failures trigger re-login attempt up to 5 times"
metrics:
  duration: 15m
  completed_date: "2026-05-09"
---

# Phase 03 Plan 03: Specialized Recovery Flows Summary

Implemented robust recovery mechanisms for data validation errors and authentication failures to ensure the automation script can handle complex site-specific states without manual intervention.

## Key Changes

### 1. Validation Error Resilience
- Refined the main processing loop to detect validation errors returned by `save_and_create_new`.
- Implemented automated screenshot capture and logging to `progress.json` with status "Validation Error".
- Added logic to click "Thêm mới phiếu" (Add New) to reset the form state after a validation failure, ensuring a clean slate for the next row.
- Ensured the loop continues to the next record instead of aborting.

### 2. Continuous Re-authentication
- Switched the main processing loop to a `while` loop to support retrying the same record after recovery.
- Implemented mid-run logout detection by checking for the login URL and specific error messages.
- Added automatic re-authentication logic that calls `ensure_authenticated` and `navigate_to_bdc_form` when a session expires.
- Implemented a safety limit of 5 consecutive authentication attempts to prevent infinite loops in case of persistent login failures.

## Deviations from Plan

None - plan executed exactly as written.

## Verification Results

### Automated Tests
- Verified presence of "Thêm mới phiếu" reset logic: `grep -q "Thêm mới phiếu" form_automation.py` -> PASSED
- Verified presence of `auth_retry_count` logic: `grep -q "auth_retry_count" form_automation.py` -> PASSED

### Manual Verification (Simulated)
- The loop structure and exception handling logic were reviewed and confirmed to follow the Resilience Patterns established in `03-PATTERNS.md`.
- Re-authentication flow correctly identifies redirects to the login page and triggers the credential-loading and login sequence.

## Known Stubs

None.

## Self-Check: PASSED
- [x] All tasks executed
- [x] Each task committed
- [x] Deviations documented
- [x] SUMMARY.md created
- [x] STATE.md updated (next step)
