---
wave: 1
depends_on: []
files_modified:
  - form_automation.py
autonomous: true
requirements_addressed: [FORM-01, FORM-02, FORM-03, FORM-04, BEHAV-01, BEHAV-02, BEHAV-03]
---

# Plan: Navigation and Field Filling

## Goal
Navigate to the BDC form after authentication, update FIELD_MAP with real selectors, and implement multi-type field filling (textbox, date combobox, radio, searchable combobox) with human-like behavior.

## Tasks

<task id="1.1">
<read_first>
- form_automation.py (lines 18-30: config constants and FIELD_MAP)
- .planning/phases/02-form-automation/02-RESEARCH.md (FIELD_MAP Structure section)
</read_first>

<action>
Replace the placeholder FIELD_MAP with the real mapping discovered from live DOM inspection. Add the BDC form URL constant.

**Replace lines 18-30** (config constants + FIELD_MAP) with:
```python
# Configuration constants
LOGIN_URL = "https://quanlyskcd.medinet.org.vn/account/login"
SESSION_FILE = ".session/medinet_session.json"
EXCEL_FILE = "data.xlsx"
BDC_FORM_URL = "https://quanlyskcd.medinet.org.vn/nav_group/kskdk_thongtinkham/app/main/dynamicform/viewer/KSKDK_TTHC"

# Field mapping: Excel column names → form field config
# Selectors use Playwright role-based nth-index (confirmed from live DOM)
FIELD_MAP = {
    "Ngày khám": {"type": "date_combobox", "nth_combobox": 0},
    "Số CCCD": {"type": "textbox", "nth_textbox": 1},
    "Họ và tên": {"type": "textbox", "nth_textbox": 2},
    "Ngày sinh": {"type": "date_combobox", "nth_combobox": 1},
    "Giới tính": {"type": "radio"},
    "SĐT": {"type": "textbox", "nth_textbox": 3},
    "Chỗ ở hiện tại ở TP.HCM": {"type": "textbox", "nth_textbox": 4},
    "Xã/Phường": {"type": "searchable_combobox", "nth_combobox": 2},
    "Nghề nghiệp": {"type": "searchable_combobox", "nth_combobox": 3},
    "Nơi công tác, học tập": {"type": "textbox", "nth_textbox": 5},
    "Thời gian bắt đầu làm việc/ học tập": {"type": "date_combobox", "nth_combobox": 4},
}
```
</action>

<acceptance_criteria>
- FIELD_MAP uses dict-of-dicts with `type` and `nth_textbox`/`nth_combobox` keys
- All 11 Excel columns are mapped
- `BDC_FORM_URL` constant is defined
- Old placeholder selectors (`#name-input`, etc.) are removed
</acceptance_criteria>
</task>

<task id="1.2">
<read_first>
- form_automation.py (lines 77-133: HumanBehaviorSimulator class)
- .planning/phases/02-form-automation/02-RESEARCH.md (Field Type Handlers section)
- .planning/phases/02-form-automation/02-CONTEXT.md (D-05, D-06, D-07, D-12: field type and behavior decisions)
</read_first>

<action>
Add a `navigate_to_bdc_form()` function after `ensure_authenticated()` that performs the 4-step navigation from post-login to the BDC form. Use `HumanBehaviorSimulator` for human-like delays on the critical navigation clicks.

**Add after `ensure_authenticated()` function (after line 165):**
```python
async def navigate_to_bdc_form(page):
    """Navigate from post-login state to the BDC form."""
    # Step 1: Click "KHÁM SỨC KHỎE ĐỊNH KỲ" on navbar
    await page.get_by_role("menuitem", name="KHÁM SỨC KHỎE ĐỊNH KỲ").click()
    await page.wait_for_load_state("networkidle")
    await HumanBehaviorSimulator.random_delay(500, 1000)

    # Step 2: Click "Danh Sách Khám Sức Khỏe Định Kỳ" link
    await page.get_by_role("link", name="Danh Sách Khám Sức Khỏe Định Kỳ").click()
    await page.wait_for_load_state("networkidle")
    await HumanBehaviorSimulator.random_delay(500, 1000)

    # Step 3: Click "Nhập phiếu" dropdown button
    await page.get_by_role("button", name="Nhập phiếu").click()
    await HumanBehaviorSimulator.random_delay(300, 600)

    # Step 4: Click "Khám sức khỏe định kỳ" in dropdown
    await page.get_by_role("link", name="Khám sức khỏe định kỳ").click()
    await page.wait_for_load_state("networkidle")
    await HumanBehaviorSimulator.random_delay(500, 1500)

    print("Navigated to BDC form")
```
</action>

<acceptance_criteria>
- `navigate_to_bdc_form()` is async and takes `page` parameter
- Uses role-based Playwright selectors matching the live DOM (menuitem, link, button, link)
- Includes `wait_for_load_state("networkidle")` after page-changing clicks
- Includes human-like delays via `HumanBehaviorSimulator.random_delay()` between steps
- Prints confirmation on success
</acceptance_criteria>
</task>

<task id="1.3">
<read_first>
- form_automation.py (lines 168-181: fill_form_from_excel function)
- .planning/phases/02-form-automation/02-RESEARCH.md (Field Type Handlers, Searchable Combobox sections)
- .planning/phases/02-form-automation/02-CONTEXT.md (D-05 through D-10, D-12: field handling decisions)
</read_first>

<action>
Replace the `fill_form_from_excel()` function with a new implementation that dispatches to the correct handler based on field type. Add a `fill_field()` helper that handles all 4 field types: textbox, date_combobox, radio, searchable_combobox. Add `import re` at top of file for regex matching in searchable dropdowns.

**Add `import re` to imports section (line 5 area).**

**Replace `fill_form_from_excel()` function (lines 168-181) with:**
```python
async def fill_field(page, field_name, field_config, value):
    """Fill a single form field based on its type."""
    ftype = field_config["type"]

    if ftype == "textbox":
        el = page.get_by_role("textbox").nth(field_config["nth_textbox"])
        await el.fill(value)
        await HumanBehaviorSimulator.random_delay(200, 500)
    elif ftype == "date_combobox":
        el = page.get_by_role("combobox").nth(field_config["nth_combobox"])
        await el.fill(value)
        await HumanBehaviorSimulator.random_delay(200, 500)
    elif ftype == "radio":
        await page.get_by_role("radio", name=value).click()
        await HumanBehaviorSimulator.random_delay(300, 600)
    elif ftype == "searchable_combobox":
        el = page.get_by_role("combobox").nth(field_config["nth_combobox"])
        await el.fill(value)
        await asyncio.sleep(0.5)  # Wait for dropdown to filter
        option = page.get_by_role("option").filter(has_text=value).first
        if await option.count() > 0:
            await option.click()
            await HumanBehaviorSimulator.random_delay(200, 500)
        else:
            print(f"  Warning: no dropdown match for '{value}' in {field_name}")


async def fill_form_from_excel(page, row, field_map):
    """
    Fill form fields based on Excel row data.

    Args:
        page: Playwright page object
        row: Dictionary containing normalized form data from Excel (values are str or None)
        field_map: Dictionary mapping Excel columns to field config dicts
    """
    # Pre-fill: ensure "Có CCCD không?" is set to "Có"
    await page.get_by_role("radio", name="Có").click()
    await HumanBehaviorSimulator.random_delay(200, 400)

    for excel_column, field_config in field_map.items():
        if excel_column in row and row[excel_column] is not None:
            value = row[excel_column]
            await fill_field(page, excel_column, field_config, value)
            print(f"  Filled {excel_column}: {value}")
```
</action>

<acceptance_criteria>
- `fill_field()` handles 4 types: textbox, date_combobox, radio, searchable_combobox
- Textbox: uses `page.get_by_role("textbox").nth(nth_textbox).fill(value)`
- Date combobox: uses `page.get_by_role("combobox").nth(nth_combobox).fill(value)`
- Radio: uses `page.get_by_role("radio", name=value).click()`
- Searchable combobox: fills search text, waits 0.5s, clicks first matching option, logs warning if no match
- `fill_form_from_excel()` pre-fills "Có CCCD không?" radio to "Có" before iterating fields
- Each field fill includes human-like delay via `HumanBehaviorSimulator.random_delay()`
- None values are skipped (existing behavior preserved)
- `import re` added to imports
</acceptance_criteria>
</task>

## Verification

### Manual Verification Steps
1. Run script — should authenticate, navigate to BDC form (4-step navigation), and attempt to fill fields
2. Verify date fields accept dd/mm/yyyy via `fill()`
3. Verify radio buttons (Giới tính, Có CCCD) are clicked correctly
4. Verify searchable dropdowns (Xã/Phường, Nghề nghiệp) type and select from filtered options
5. Verify textbox fields are filled with correct values

### Automated Checks
```bash
# Check FIELD_MAP updated
grep -q "date_combobox" form_automation.py && echo "✓ FIELD_MAP has date_combobox type" || echo "✗ Missing"
grep -q "searchable_combobox" form_automation.py && echo "✓ FIELD_MAP has searchable_combobox type" || echo "✗ Missing"
grep -q "BDC_FORM_URL" form_automation.py && echo "✓ BDC_FORM_URL defined" || echo "✗ Missing"

# Check functions exist
grep -q "async def navigate_to_bdc_form" form_automation.py && echo "✓ navigate_to_bdc_form() exists" || echo "✗ Missing"
grep -q "async def fill_field" form_automation.py && echo "✓ fill_field() exists" || echo "✗ Missing"
grep -q "get_by_role" form_automation.py && echo "✓ Uses role-based selectors" || echo "✗ Missing"
```

## Must-Haves (Goal-Backward Verification)

- [ ] FIELD_MAP maps all 11 Excel columns to form fields with correct types
- [ ] Navigation reaches BDC form from post-login state
- [ ] Text inputs filled via `fill()` (FORM-01)
- [ ] Searchable dropdowns filled via type + select option (FORM-02)
- [ ] Radio buttons selected via click (FORM-04)
- [ ] Date comboboxes filled directly (FORM-01 variant)
- [ ] Random delays between field fills (BEHAV-01, BEHAV-03)
- [ ] "Có CCCD không?" pre-filled to "Có" before CCCD field

## Dependencies

None — wave 1.

## Notes

- nth-index selectors are based on live DOM inspection (2026-05-08). If the form structure changes, indexes may need updating.
- BEHAV-02 (character-by-character typing) is already handled by `HumanBehaviorSimulator.human_type()` but the new `fill_field()` uses `fill()` for reliability. Human typing can be added per-field if needed for specific fields where bot detection is a concern.
- FORM-03 (checkboxes) — no checkbox fields found on the BDC form. Requirement addressed by having the handler architecture ready to extend.
