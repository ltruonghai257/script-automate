---
wave: 2
depends_on: [02-PLAN-navigation-and-field-filling]
files_modified:
  - form_automation.py
autonomous: true
requirements_addressed: [WORK-01, WORK-02, WORK-03]
---

# Plan: Save/Loop, Dry-Run, and Progress Logging

## Goal
Implement the save → create-new loop, --dry-run mode for field discovery, and progress logging so that all Excel rows are processed sequentially with visibility.

## Tasks

<task id="2.1">
<read_first>
- form_automation.py (lines 184-255: main() function)
- .planning/phases/02-form-automation/02-RESEARCH.md (Action Buttons section, Save and Create New pattern)
- .planning/phases/02-form-automation/02-CONTEXT.md (D-03, D-04, D-13: save/create-new decisions)
</read_first>

<action>
Add a `save_and_create_new()` function that clicks "Lưu thay đổi", waits for save confirmation, then clicks "Thêm mới phiếu" to open a new blank form.

**Add after `fill_form_from_excel()` function:**
```python
async def save_and_create_new(page):
    """Save current record and create a new blank form."""
    # Human-like delay before save (D-12: most important around save actions)
    await HumanBehaviorSimulator.random_delay(1000, 2000)

    # Click "Lưu thay đổi" (Save)
    await page.get_by_role("button", name="Lưu thay đổi").click()

    # Wait for save to complete
    await page.wait_for_load_state("networkidle")
    await HumanBehaviorSimulator.random_delay(1000, 2000)

    # Click "Thêm mới phiếu" (Add New)
    await page.get_by_role("button", name="Thêm mới phiếu").click()
    await page.wait_for_load_state("networkidle")
    await HumanBehaviorSimulator.random_delay(1000, 2000)
```
</action>

<acceptance_criteria>
- `save_and_create_new()` is async and takes `page` parameter
- Clicks "Lưu thay đổi" button using role-based selector
- Waits for `networkidle` after save click
- Clicks "Thêm mới phiếu" button using role-based selector
- Includes human-like delays before save, after save, and after create-new (D-12)
- Waits for `networkidle` after create-new click
</acceptance_criteria>
</task>

<task id="2.2">
<read_first>
- form_automation.py (lines 184-255: main() function — the row processing loop)
- .planning/phases/02-form-automation/02-CONTEXT.md (D-03, D-11, D-14: loop, dry-run, logging decisions)
- .planning/phases/02-form-automation/02-RESEARCH.md (Navigation Flow section)
</read_first>

<action>
Rewrite main() to:
1. Add `argparse` for `--dry-run` flag
2. After authentication, navigate to BDC form via `navigate_to_bdc_form()`
3. If `--dry-run`, list form fields and exit
4. Otherwise, loop over normalized_rows: fill → save → create-new (skip create-new on last row)
5. Log progress per row (WORK-03)

**Add `import argparse` to imports (top of file).**

**Replace main() function (lines 184-255) with:**
```python
async def dry_run_discover(page):
    """List all visible form fields for mapping verification."""
    print("\n=== DRY RUN: Form Field Discovery ===\n")
    inputs = await page.query_selector_all("input, select, textarea")
    for i, el in enumerate(inputs):
        tag = await el.evaluate("el => el.tagName.toLowerCase()")
        itype = await el.get_attribute("type") or ""
        name = await el.get_attribute("name") or ""
        eid = await el.get_attribute("id") or ""
        placeholder = await el.get_attribute("placeholder") or ""
        print(f"  [{i+1}] <{tag} type='{itype}'> id='{eid}' name='{name}' placeholder='{placeholder}'")
    print(f"\nTotal: {len(inputs)} fields")
    print("=== END DRY RUN ===\n")


async def main():
    parser = argparse.ArgumentParser(description="Medinet BDC form automation")
    parser.add_argument("--dry-run", action="store_true", help="Navigate to form and list fields without filling")
    args = parser.parse_args()

    # Load session state if exists
    storage_state = SESSION_FILE if os.path.exists(SESSION_FILE) else None

    # Load and normalize Excel data (skip for dry-run)
    normalized_rows = []
    if not args.dry_run:
        try:
            normalized_rows = load_and_normalize_excel(EXCEL_FILE)
        except Exception as e:
            print(f"Error reading Excel file: {e}")
            return

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-setuid-sandbox'
            ]
        )

        context = await browser.new_context(
            storage_state=storage_state,
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        page = await context.new_page()

        # Authenticate and navigate to BDC form
        await ensure_authenticated(context, page)
        await navigate_to_bdc_form(page)

        try:
            if args.dry_run:
                await dry_run_discover(page)
                return

            # Process each row sequentially (WORK-01)
            total = len(normalized_rows)
            for index, row in enumerate(normalized_rows):
                row_num = index + 1
                print(f"\n[{row_num}/{total}] Processing row...")

                # Fill all mapped fields
                await fill_form_from_excel(page, row, FIELD_MAP)

                # Save record
                if row_num < total:
                    # Save and create new blank form (WORK-02)
                    await save_and_create_new(page)
                    print(f"[{row_num}/{total}] Row saved, new form opened ✓")
                else:
                    # Last row: save only, no create-new
                    await HumanBehaviorSimulator.random_delay(1000, 2000)
                    await page.get_by_role("button", name="Lưu thay đổi").click()
                    await page.wait_for_load_state("networkidle")
                    print(f"[{row_num}/{total}] Last row saved ✓")

            print(f"\nAll {total} rows processed successfully!")

        except Exception as e:
            print(f"Error during automation: {e}")

        finally:
            await browser.close()
```

**Also remove the duplicate `EXCEL_FILE` and `TARGET_URL` assignments from the old main() (lines 189-190), as EXCEL_FILE is already a top-level constant and TARGET_URL is replaced by BDC_FORM_URL and `navigate_to_bdc_form()`.**
</action>

<acceptance_criteria>
- `argparse` added with `--dry-run` flag
- `dry_run_discover()` lists all input/select/textarea elements with attributes
- main() calls `navigate_to_bdc_form(page)` after authentication
- `--dry-run` mode navigates to form, lists fields, and exits
- Normal mode loops over `normalized_rows` sequentially (WORK-01)
- Each row: `fill_form_from_excel()` → `save_and_create_new()` (except last row)
- Last row: save only, no create-new
- Progress logged as `[N/total] Processing row...` and `[N/total] Row saved ✓` (WORK-03)
- Final summary: `All {total} rows processed successfully!`
- Old `TARGET_URL` and duplicate `EXCEL_FILE` removed
- Exception handling preserved
- Browser cleanup in finally block preserved
</acceptance_criteria>
</task>

## Verification

### Manual Verification Steps
1. Run `python form_automation.py --dry-run` — should authenticate, navigate to BDC form, list fields, and exit
2. Run `python form_automation.py` — should process all rows:
   - Each row: fill → save → create new (except last)
   - Progress logs show `[1/N]`, `[2/N]`, etc.
   - Final message: "All N rows processed successfully!"
3. Verify save works by checking Medinet's "Danh sách" tab for new records

### Automated Checks
```bash
# Check argparse
grep -q "import argparse" form_automation.py && echo "✓ argparse imported" || echo "✗ Missing"
grep -q "dry.run" form_automation.py && echo "✓ --dry-run flag" || echo "✗ Missing"

# Check functions
grep -q "async def save_and_create_new" form_automation.py && echo "✓ save_and_create_new() exists" || echo "✗ Missing"
grep -q "async def dry_run_discover" form_automation.py && echo "✓ dry_run_discover() exists" || echo "✗ Missing"

# Check navigation called
grep -q "navigate_to_bdc_form" form_automation.py && echo "✓ navigate_to_bdc_form() called" || echo "✗ Missing"

# Check progress logging
grep -q "Processing row" form_automation.py && echo "✓ Row progress logging" || echo "✗ Missing"
grep -q "rows processed successfully" form_automation.py && echo "✓ Final summary" || echo "✗ Missing"

# Check old code removed
grep -q "TARGET_URL" form_automation.py && echo "✗ TARGET_URL still present" || echo "✓ TARGET_URL removed"
```

## Must-Haves (Goal-Backward Verification)

- [ ] Rows processed one at a time in sequential order (WORK-01)
- [ ] After save, new blank form opened via "Thêm mới phiếu" (WORK-02)
- [ ] Progress logged showing current row number and total rows (WORK-03)
- [ ] `--dry-run` lists form fields without filling (D-11)
- [ ] Human-like delays around save and create-new actions (D-12, BEHAV-01)
- [ ] Last row is saved without creating a new form

## Dependencies

Depends on `02-PLAN-navigation-and-field-filling` (wave 1) — needs `FIELD_MAP`, `navigate_to_bdc_form()`, and `fill_form_from_excel()` to exist.

## Notes

- Save confirmation detection (D-04) uses `networkidle` + delay. If saves fail silently, a more robust detection strategy may be needed (check for toast/popup, or verify record appears in list).
- Form validation errors (D-13) are handled by the try/except around the loop — errors are logged but the script stops. A log-and-skip strategy could be added later if needed.
- The `--dry-run` discovery output helps verify selector stability if the form changes.
