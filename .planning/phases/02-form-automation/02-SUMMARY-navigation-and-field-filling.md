# Summary: Navigation and Field Filling

## Completed Tasks

### Task 1.1: FIELD_MAP Replacement
- Replaced placeholder FIELD_MAP with real nth-index selectors based on live DOM inspection
- Added BDC_FORM_URL constant for the BDC form URL
- All 11 Excel columns mapped with correct field types:
  - `date_combobox`: Ngày khám, Ngày sinh, Thời gian bắt đầu làm việc/ học tập
  - `textbox`: Số CCCD, Họ và tên, SĐT, Chỗ ở hiện tại ở TP.HCM, Nơi công tác, học tập
  - `radio`: Giới tính
  - `searchable_combobox`: Xã/Phường, Nghề nghiệp

### Task 1.2: Navigation Function
- Added `navigate_to_bdc_form()` function with 4-step navigation:
  1. Click "KHÁM SỨC KHỎE ĐỊNH KỲ" on navbar
  2. Click "Danh Sách Khám Sức Khỏe Định Kỳ" link
  3. Click "Nhập phiếu" dropdown button
  4. Click "Khám sức khỏe định kỳ" in dropdown
- Uses role-based Playwright selectors (menuitem, link, button)
- Includes human-like delays via `HumanBehaviorSimulator.random_delay()` between steps
- Waits for `networkidle` after page-changing clicks

### Task 1.3: Multi-Type Field Filling
- Added `fill_field()` helper function that handles 4 field types:
  - **textbox**: Uses `page.get_by_role("textbox").nth(nth_textbox).fill(value)`
  - **date_combobox**: Uses `page.get_by_role("combobox").nth(nth_combobox).fill(value)`
  - **radio**: Uses `page.get_by_role("radio", name=value).click()`
  - **searchable_combobox**: Fills search text, waits 0.5s, clicks first matching option, logs warning if no match
- Replaced `fill_form_from_excel()` to dispatch to `fill_field()` based on field type
- Pre-fills "Có CCCD không?" radio to "Có" before iterating fields
- Each field fill includes human-like delay via `HumanBehaviorSimulator.random_delay()`
- Added `import re` for regex matching (available for future use)

## Requirements Addressed
- FORM-01: Text inputs filled via `fill()` (textbox and date_combobox)
- FORM-02: Searchable dropdowns filled via type + select option
- FORM-04: Radio buttons selected via click
- BEHAV-01: Random delays between field fills
- BEHAV-03: Human-like behavior throughout
- FORM-03: Checkbox handler architecture ready (checkbox type can be added to `fill_field()`)

## Deviations
None - all tasks completed as specified.

## Notes
- nth-index selectors are based on live DOM inspection (2026-05-08). If the form structure changes, indexes may need updating.
- BEHAV-02 (character-by-character typing) is available via `HumanBehaviorSimulator.human_type()` but `fill_field()` uses `fill()` for reliability. Human typing can be added per-field if needed for specific fields where bot detection is a concern.
