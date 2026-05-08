# Summary: Save/Loop, Dry-Run, and Progress Logging

## Completed Tasks

### Task 2.1: Save and Create New Function
- Added `save_and_create_new()` function that:
  - Adds human-like delay before save (1-2 seconds)
  - Clicks "Lưu thay đổi" (Save) button using role-based selector
  - Waits for `networkidle` after save click
  - Clicks "Thêm mới phiếu" (Add New) button using role-based selector
  - Waits for `networkidle` after create-new click
  - Includes human-like delays after save and after create-new (D-12)

### Task 2.2: Main() Rewrite with Dry-Run and Loop
- Added `import argparse` for command-line argument parsing
- Added `dry_run_discover()` function that:
  - Lists all visible form fields (input, select, textarea)
  - Displays tag type, type attribute, id, name, placeholder
  - Prints total field count
  - Useful for mapping verification and selector stability checks
- Rewrote `main()` function to:
  - Parse `--dry-run` flag via argparse
  - Skip Excel loading in dry-run mode
  - Call `navigate_to_bdc_form(page)` after authentication
  - In dry-run mode: navigate to form, list fields, and exit
  - In normal mode: loop over `normalized_rows` sequentially (WORK-01)
  - Each row processing:
    - Log progress as `[N/total] Processing row...`
    - Fill all mapped fields via `fill_form_from_excel()`
    - If not last row: call `save_and_create_new()` and log `[N/total] Row saved, new form opened ✓` (WORK-02)
    - If last row: save only (no create-new) and log `[N/total] Last row saved ✓`
  - Final summary: `All {total} rows processed successfully!`
  - Progress logging shows current row number and total rows (WORK-03)
- Removed old `TARGET_URL` and duplicate `EXCEL_FILE` assignments
- Preserved exception handling and browser cleanup in finally block

## Requirements Addressed
- WORK-01: Rows processed one at a time in sequential order
- WORK-02: After save, new blank form opened via "Thêm mới phiếu"
- WORK-03: Progress logged showing current row number and total rows
- D-11: `--dry-run` lists form fields without filling
- D-12: Human-like delays around save and create-new actions
- BEHAV-01: Human-like behavior maintained throughout

## Deviations
None - all tasks completed as specified.

## Notes
- Save confirmation detection (D-04) uses `networkidle` + delay. If saves fail silently, a more robust detection strategy may be needed (check for toast/popup, or verify record appears in list).
- Form validation errors (D-13) are handled by the try/except around the loop — errors are logged but the script stops. A log-and-skip strategy could be added later if needed.
- The `--dry-run` discovery output helps verify selector stability if the form changes.
