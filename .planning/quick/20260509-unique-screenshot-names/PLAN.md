---
slug: unique-screenshot-names
type: quick
status: in-progress
date: 2026-05-09
---

# Plan: Unique Screenshot Naming by CCCD and Row Number

## Objective
Update the screenshot naming convention to use CCCD and row number only, removing timestamps. This ensures each record has a single unique screenshot artifact that is overwritten if retried.

## Tasks
1. **Modify capture_failure_screenshot**: Update signature to accept `cccd` and change path logic to use `fail_cccd_{cccd}_row_{index+1}.png`.
2. **Update Callers**: Update the three calls in the `main()` loop to pass the `cccd` argument.

## Acceptance Criteria
- Screenshots are saved as `.session/failures/fail_cccd_{cccd}_row_{row_num}.png`.
- No timestamps are included in the filename.
- All failure points (validation errors and automation errors) use the new naming scheme.
