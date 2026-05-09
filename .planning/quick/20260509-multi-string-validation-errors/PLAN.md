---
slug: multi-string-validation-errors
type: quick
status: in-progress
date: 2026-05-09
---

# Plan: Support Multi-String Validation Error Logging

## Objective
Update the logging mechanism to store validation errors as a list (JSON array) instead of a single concatenated string, ensuring better data structure and readability in `failures.json`.

## Tasks
1. **Modify AutomationLogger**: Update `log_failure` to accept and store the `error` parameter without forcing it to a string.
2. **Update Main Loop**: Pass the list of validation errors directly to `log_failure` instead of joining them with `"; "`.
3. **Handle Consistency**: Ensure automation errors (which are single strings) still work correctly.

## Acceptance Criteria
- `AutomationLogger.log_failure` preserves the type of the `error` argument (string or list).
- `failures.json` contains an array of strings for "Validation Error" entries.
- `failures.json` contains a single string for "Automation Error" entries.
