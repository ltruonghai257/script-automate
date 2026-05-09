---
slug: sync-submitted-logs
type: quick
status: in-progress
date: 2026-05-09
---

# Plan: Sync with submitted_cccd.txt and Consolidate Logs

## Objective
Consolidate disparate logging classes into a unified `AutomationLogger` and sync progress tracking with `.session/submitted_cccd.txt` to avoid duplicate submissions and simplify state management.

## Tasks
1. **Unify Logging**: Replace `SubmissionLogger`, `ProgressTracker`, and `ValidationErrorLogger` with a single `AutomationLogger` class.
2. **Consolidate Files**: Use `.session/submitted_cccd.txt` for successful submissions and `.session/failures.json` for all failures (automation and validation).
3. **Sync Progress**: Update the main processing loop to skip already-submitted CCCDs based on the text file.
4. **Clean up**: Remove deprecated constants and redundant logic.

## Acceptance Criteria
- `form_automation.py` contains `class AutomationLogger`.
- Script skips records found in `submitted_cccd.txt`.
- Failures (including validation errors) are logged to `failures.json`.
- No redundant resume prompts or old progress tracking files are used.
