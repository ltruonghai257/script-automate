# Phase 2: Form Automation - Research

**Phase:** 2 — Form Automation  
**Researched:** 2026-05-08  
**Confidence:** High (live DOM inspection via Playwright + Excel screenshot + CONTEXT.md decisions)

## Live DOM Discovery

The BDC form was inspected by logging into Medinet and navigating to the form. All selectors and behaviors below are confirmed from the live page.

### Form URL
`/nav_group/kskdk_thongtinkham/app/main/dynamicform/viewer/KSKDK_TTHC`

### Navigation Flow (confirmed — 3 steps, not 4)

The CONTEXT.md D-01 described 4 navigation steps, but live inspection shows the actual flow is simpler:

1. **Click menuitem "KHÁM SỨC KHỎE ĐỊNH KỲ"** on top navbar
   - Playwright: `page.get_by_role("menuitem", name="KHÁM SỨC KHỎE ĐỊNH KỲ").click()`
   - This reveals a left-side nav with "Danh Sách Khám Sức Khỏe Định Kỳ" link
2. **Click link "Danh Sách Khám Sức Khỏe Định Kỳ"** in left nav
   - URL changes to: `/app/main/dynamicreport/report/viewer-utility/KSKDK_DanhSach_KSK`
   - Page shows "DANH SÁCH KHÁM" with "Nhập phiếu" button
3. **Click button "Nhập phiếu"** → opens dropdown with 3 options:
   - "Khám sức khỏe định kỳ" ← click this one
   - "Khám sức khỏe trên 18 tuổi"
   - "Khám sức khỏe dưới 18 tuổi"
4. **Click link "Khám sức khỏe định kỳ"** in dropdown
   - URL changes to the form page

Note: Steps 3+4 map to D-01's steps 3+4. The "Nhập phiếu" button acts as the dropdown trigger.

### Form Structure

The form page has:
- **Left sidebar:** Tree navigation with 4 sections (Thông tin hành chính, Tiền sử bản thân, Khám lâm sàng, Kết luận)
- **Top action bar:** "Thêm mới phiếu" | "Lưu thay đổi" | "Quay lại"
- **Tabs:** Chi tiết (selected) | Danh sách | Lịch sử
- **Main form area:** "THÔNG TIN HÀNH CHÍNH" section with all fields

### All Form Fields (from live DOM)

| # | Label | DOM Element | Role/Type | Playwright Selector | Notes |
|---|-------|-------------|-----------|-------------------|-------|
| 1 | Ngày khám * | combobox | date combobox | `page.get_by_role("combobox").nth(0)` | Pre-filled with today's date (08/05/2026). `fill()` works directly. |
| 2 | Có CCCD không? * | radiogroup | radio | `page.get_by_role("radio", name="Có")` / `name="Không"` | Default: "Có" checked. Not in Excel — always "Có". |
| 3 | Số CMND/CCCD * | textbox | text input | `page.get_by_role("textbox").nth(1)` or by placeholder context | Placeholder: "Nhập cccd 12 số, nhập 000 nếu không có". "Tìm kiếm" button adjacent — skip (D-08). |
| 4 | Họ và tên * | textbox | text input | `page.get_by_role("textbox").nth(2)` | |
| 5 | Ngày sinh * | combobox | date combobox | `page.get_by_role("combobox").nth(1)` | `fill("dd/mm/yyyy")` works directly. Confirmed. |
| 6 | Giới tính * | radiogroup | radio | `page.get_by_role("radio", name="Nữ")` / `name="Nam"` | |
| 7 | SĐT * | textbox | text input | `page.get_by_role("textbox").nth(3)` | |
| 8 | Chỗ ở hiện tại ở TP.HCM * | textbox | text input | `page.get_by_role("textbox").nth(4)` | |
| 9 | Xã/Phường * | combobox | searchable dropdown | `page.get_by_role("combobox").nth(2)` | See "Searchable Combobox" section below. |
| 10 | Nghề nghiệp * | combobox | searchable dropdown | `page.get_by_role("combobox").nth(3)` | Same pattern as Xã/Phường. See "Nghề nghiệp Matching" issue. |
| 11 | Nơi công tác, học tập | textbox | text input | `page.get_by_role("textbox").nth(5)` | Not required (no *). |
| 12 | Thời gian bắt đầu làm việc tại đơn vị | combobox | date combobox | `page.get_by_role("combobox").nth(4)` | Under "Quá trình làm việc" section. |
| 13 | Nghề, công việc trước đây | grid/table | data grid | N/A | Separate grid with columns: Tên công việc, Từ ngày, Đến ngày. Not in Excel — skip. |

### Action Buttons (confirmed selectors)

- **"Thêm mới phiếu"** — `page.get_by_role("button", name="Thêm mới phiếu")`
- **"Lưu thay đổi"** — `page.get_by_role("button", name="Lưu thay đổi")`
- **"Quay lại"** — `page.get_by_role("button", name="Quay lại")`

## Excel-to-Form Field Mapping

| # | Excel Column | Form Field | Type | Handler |
|---|-------------|------------|------|---------|
| 1 | Ngày khám | Ngày khám * | date combobox | `fill("dd/mm/yyyy")` |
| 2 | Số CCCD | Số CMND/CCCD * | textbox | `fill(value)` |
| 3 | Họ và tên | Họ và tên * | textbox | `fill(value)` |
| 4 | Ngày sinh | Ngày sinh * | date combobox | `fill("dd/mm/yyyy")` |
| 5 | Giới tính | Giới tính * | radio | `click(radio matching value)` |
| 6 | SĐT | SĐT * | textbox | `fill(value)` |
| 7 | Chỗ ở hiện tại ở TP.HCM | Chỗ ở hiện tại ở TP.HCM * | textbox | `fill(value)` |
| 8 | Xã/Phường | Xã/Phường * | searchable combobox | `fill(search) → click option` |
| 9 | Nghề nghiệp | Nghề nghiệp * | searchable combobox | `fill(search) → click first option` |
| 10 | Nơi công tác, học tập | Nơi công tác, học tập | textbox | `fill(value)` |
| 11 | Thời gian bắt đầu làm việc/ học tập | Thời gian bắt đầu làm việc tại đơn vị | date combobox | `fill("dd/mm/yyyy")` |

**Pre-fill action (not from Excel):** "Có CCCD không?" radio → always click "Có" (already default-checked, but confirm it).

## Key Behaviors Confirmed via Live Testing

### Date Combobox (confirmed)
- `page.fill(combobox, "05/12/2000")` works directly — sets value, no calendar picker interference
- No need for triple-click or Escape — `fill()` replaces content

### Searchable Combobox — Xã/Phường (confirmed)
1. Click the combobox to open → shows listbox with all options
2. Type text → filters options in real-time
3. Options are prefixed with `"_ "` (e.g., `"_ Phường Thạnh Mỹ Tây"`)
4. Click the matching `option` element to select
5. Has a "Lựa chọn" button and options lazy-load ("Đang tải..." shown at bottom)

**Pattern:**
```python
# 1. Fill search text into combobox
await combobox.fill("Thạnh Mỹ Tây")
# 2. Wait for options to filter
await asyncio.sleep(0.5)
# 3. Click the matching option from listbox
option = page.get_by_role("option", name=re.compile("Thạnh Mỹ Tây"))
await option.first.click()
```

### Searchable Combobox — Nghề nghiệp (confirmed, with caveat)
Same combobox pattern as Xã/Phường, but:
- Options are very specific government/professional titles prefixed with `"_ "`
- "Chuyên viên" (from Excel) returns **no matches** — "Không có dữ liệu để hiển thị"
- "Lập trình" finds `"_ Nhà lập trình các ứng dụng"`
- Search is substring-based within option text

**⚠ Data mismatch risk:** Excel values for Nghề nghiệp may not exactly match dropdown options. Strategy: type search text, select first matching option if available, log warning if no match.

### Radio Buttons (confirmed)
- Giới tính: `page.get_by_role("radio", name="Nữ")` and `page.get_by_role("radio", name="Nam")`
- Có CCCD: `page.get_by_role("radio", name="Có")` and `page.get_by_role("radio", name="Không")`
- Standard `.click()` works

## Architecture Patterns

### FIELD_MAP Structure

Use role-based Playwright selectors (confirmed working) with nth-index:

```python
FIELD_MAP = {
    "Ngày khám": {"type": "date_combobox", "nth_combobox": 0},
    "Số CCCD": {"type": "textbox", "nth_textbox": 1},
    "Họ và tên": {"type": "textbox", "nth_textbox": 2},
    "Ngày sinh": {"type": "date_combobox", "nth_combobox": 1},
    "Giới tính": {"type": "radio"},  # value directly maps to radio name
    "SĐT": {"type": "textbox", "nth_textbox": 3},
    "Chỗ ở hiện tại ở TP.HCM": {"type": "textbox", "nth_textbox": 4},
    "Xã/Phường": {"type": "searchable_combobox", "nth_combobox": 2},
    "Nghề nghiệp": {"type": "searchable_combobox", "nth_combobox": 3},
    "Nơi công tác, học tập": {"type": "textbox", "nth_textbox": 5},
    "Thời gian bắt đầu làm việc/ học tập": {"type": "date_combobox", "nth_combobox": 4},
}
```

**Why nth-index over CSS selectors:** The Medinet form uses dynamic rendering — elements lack stable IDs or unique CSS selectors. The role-based `nth()` approach matches what Playwright MCP successfully used during live testing.

### Field Type Handlers (4 types)

```python
async def fill_field(page, field_name, field_config, value, human):
    ftype = field_config["type"]
    
    if ftype == "textbox":
        el = page.get_by_role("textbox").nth(field_config["nth_textbox"])
        await el.fill(value)
    elif ftype == "date_combobox":
        el = page.get_by_role("combobox").nth(field_config["nth_combobox"])
        await el.fill(value)
    elif ftype == "radio":
        await page.get_by_role("radio", name=value).click()
    elif ftype == "searchable_combobox":
        el = page.get_by_role("combobox").nth(field_config["nth_combobox"])
        await el.fill(value)
        await asyncio.sleep(0.5)
        option = page.get_by_role("option").filter(has_text=value).first
        if await option.count() > 0:
            await option.click()
        else:
            print(f"  Warning: no dropdown match for '{value}' in {field_name}")
```

## Don't Hand-Roll

1. **CSS selectors for this form** — Use role-based Playwright locators (`get_by_role`). The form lacks stable IDs.
2. **Text field clearing** — `fill()` auto-clears on both textbox and combobox elements (confirmed).
3. **Calendar picker workarounds** — Not needed. Date comboboxes accept `fill()` directly (confirmed).

## Common Pitfalls

### 1. Nghề nghiệp Value Mismatch
**Problem:** Excel values like "Chuyên viên" don't exist in dropdown options  
**Solution:** Type the value, select first match if available, log-and-skip if no match. Do NOT fail the entire row.

### 2. nth-Index Fragility
**Problem:** If the form structure changes or sections load dynamically, nth-indexes may shift  
**Solution:** Use label-based locators as fallback. E.g., locate the label "SĐT *" then find the adjacent textbox. But for now, nth-index is reliable and simpler.

### 3. Save Confirmation Detection (D-04 — still unknown)
**Problem:** No save was tested during DOM exploration  
**Solution:** Use `wait_for_load_state("networkidle")` + safety delay after clicking "Lưu thay đổi". Watch for toast/popup/alert. If needed, check for URL change or element state.

### 4. Post-Save Navigation (D-02 — still unknown)
**Problem:** After save, "Thêm mới phiếu" button behavior unknown  
**Solution:** Click it, then verify form URL is still the BDC form page. If redirected, re-navigate.

### 5. Searchable Dropdown Lazy Loading
**Problem:** Xã/Phường and Nghề nghiệp options show "Đang tải..." (loading) at the bottom  
**Solution:** Wait for the option to appear after typing search text. Use `await option.click(timeout=3000)` with error handling.

### 6. "Có CCCD không?" Radio Default
**Problem:** "Có" is already checked by default, but form may reset on "Thêm mới phiếu"  
**Solution:** Always explicitly click "Có" before filling CCCD to be safe.

## Research Confidence

- **Form field selectors:** ✓ High — confirmed from live DOM
- **Date combobox fill:** ✓ High — confirmed `fill("dd/mm/yyyy")` works
- **Searchable combobox (Xã/Phường):** ✓ High — confirmed type-to-filter + click option
- **Searchable combobox (Nghề nghiệp):** ◆ Medium — confirmed pattern works, but Excel values may not match options
- **Navigation sequence:** ✓ High — confirmed 4-step flow with exact selectors
- **Radio buttons:** ✓ High — confirmed role-based click works
- **Save/Create-new behavior:** ◆ Medium — not tested, need runtime discovery
- **Excel→Form mapping:** ✓ High — 11 columns map to 11 form fields + 1 pre-fill action

## Sources

- Live DOM inspection via Playwright MCP (2026-05-08)
- Playwright Python docs: https://playwright.dev/python/docs/input
- Excel screenshot: 11 columns with Vietnamese headers
- CONTEXT.md: D-01 through D-14 decisions
- Existing codebase: `form_automation.py`

---

*Phase: 02-form-automation*  
*Research complete: 2026-05-08*
