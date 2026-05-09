---
slug: unique-screenshot-names
status: complete
date: 2026-05-09
---

# Summary: Unique Screenshot Naming by CCCD and Row Number

## Achievements
- **Standardized Naming**: Modified `capture_failure_screenshot` to use a predictable naming convention: `fail_cccd_{cccd}_row_{row_num}.png`.
- **Removed Timestamps**: Eliminated the timestamp from failure screenshots, ensuring that each record has exactly one unique artifact that is overwritten on subsequent failed attempts.
- **Consistent Implementation**: Updated all three failure points in the main processing loop to provide the CCCD for naming, ensuring consistency across validation and automation errors.

## Status Updates
- `form_automation.py` updated with the new naming logic.
- `STATE.md` updated to record the completion of this task.
