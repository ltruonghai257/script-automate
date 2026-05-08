# Phase 2: Form Automation - Context

**Gathered:** 2026-05-08
**Status:** Ready for planning

<domain>
## Phase Boundary

Fill patient record forms on the Medinet BDC (Khám sức khoẻ định kỳ) form from Excel data with human-like behavior. Each Excel row becomes one saved patient record. The script navigates to the form, fills fields, saves, creates a new blank form, and repeats until all rows are processed.

Phase 1 delivers: authenticated session, normalized Excel data (strings/None). This phase consumes that and automates the form-filling workflow.

</domain>

<decisions>
## Implementation Decisions

### Navigation Flow
- **D-01:** Full navigation sequence after login:
  1. Click "Khám sức khoẻ định kỳ" on navbar
  2. Click "Danh sách khám sức khoẻ định kỳ"
  3. Click "Nhập Phiếu" dropdown
  4. Click "Khám sức khoẻ định kỳ" to open the BDC form
- **D-02:** Navigation to form is done once at the start. Post-save behavior (stay on form vs re-navigate) is unknown — script must detect and handle both cases.

### Fill/Save Loop
- **D-03:** Per-row loop: fill all fields → click "Lưu Thay Đổi" (Save) → wait for save confirmation → click "Thêm Mới Phiếu" (Add New) → repeat.
- **D-04:** Save confirmation mechanism is unknown — Claude must detect it at runtime (toast/popup, page reload, URL change, or element state change).

### Field Type Handling
- **D-05:** BDC form has mixed field types: text inputs, radio buttons, dropdowns (some searchable/autocomplete like Xã/Phường), date pickers, and text areas. Claude's discretion on how to distinguish and handle each type.
- **D-06:** Known form fields from inspection:
  - Ngày khám — date picker (dd/mm/yyyy)
  - Có CCCD không? — radio (Có/Không)
  - Số CMND/CCCD — text input
  - Họ và tên — text input
  - Ngày sinh — date picker (dd/mm/yyyy)
  - Giới tính — radio (Nữ/Nam)
  - SĐT — text input (phone)
  - Chỗ ở hiện tại ở TP.HCM — text input
  - Xã/Phường — searchable dropdown with clear button
  - Nghề nghiệp — dropdown
  - Nơi công tác, học tập — text/textarea
  - Thời gian bắt đầu làm việc tại đơn vị — date picker
  - Nghề, công việc trước đây — text area
  - (More fields may exist below the visible area)

### Date Fields
- **D-07:** Type dd/mm/yyyy string directly into date input fields. Do not interact with the calendar picker widget.

### CCCD Search
- **D-08:** Skip the "Tìm kiếm" (Search) button after entering Số CMND/CCCD. Fill all fields manually from Excel data — do not use the system's auto-lookup.

### Selector Discovery & Mapping
- **D-09:** Excel column names are similar to Vietnamese form field labels — mapping should leverage this similarity.
- **D-10:** Claude's discretion on how to discover and map selectors (auto-detect from DOM, manual mapping, or hybrid).

### Dry-Run Mode
- **D-11:** Script supports a `--dry-run` flag that navigates to the BDC form, lists all visible form fields with their selectors and labels, and exits without filling anything. This helps build/verify the FIELD_MAP before a real run.

### Human Behavior Simulation
- **D-12:** Human-like delays are most important around "Lưu Thay Đổi" (Save) and "Thêm Mới Phiếu" (Create New) actions. Claude decides the appropriate pacing for individual field fills — full human simulation per keystroke is not required for every field.

### Form Validation Errors
- **D-13:** Claude's discretion on how to handle form validation errors after save (log-and-skip, stop, or retry).

### Progress & Logging
- **D-14:** Claude's discretion on verbosity level (row-level vs field-level detail).

### Claude's Discretion
- Field type detection strategy (encode in FIELD_MAP vs auto-detect from DOM)
- Selector discovery approach
- Save confirmation detection mechanism
- Post-save navigation handling (re-navigate if needed)
- Form validation error handling strategy
- Progress output verbosity
- Field-fill delay pacing (how much human simulation per field)

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project
- `.planning/PROJECT.md` — Project scope, constraints, key decisions
- `.planning/REQUIREMENTS.md` — FORM-01–04, BEHAV-01–03, WORK-01–03 requirements
- `.planning/ROADMAP.md` — Phase 2 success criteria and requirement mapping

### Phase 1 Context
- `.planning/phases/01-setup-and-auth/01-CONTEXT.md` — Login flow, session handling, Excel normalization decisions (D-09 normalization rules flow into this phase)

### Existing Code
- `form_automation.py` — Existing Playwright setup, `HumanBehaviorSimulator`, `ensure_authenticated()`, `load_and_normalize_excel()`, `fill_form_from_excel()` scaffold

### No external specs — requirements fully captured in decisions above

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `HumanBehaviorSimulator` class — `human_type()`, `human_click()`, `random_delay()`, `random_scroll()`, `random_mouse_movement()` — reuse for save/create-new actions
- `load_and_normalize_excel()` — Returns list of dicts with normalized string values and None for empty cells
- `ensure_authenticated()` — Handles login and session; called before form automation
- `fill_form_from_excel()` — Existing scaffold that iterates FIELD_MAP; needs extension for multiple field types

### Established Patterns
- Async/await throughout — all new code must use `await`
- `headless=False` — keep for monitoring
- Print-based logging — no logging framework
- Constants at top of file (`LOGIN_URL`, `SESSION_FILE`, `EXCEL_FILE`, `FIELD_MAP`)

### Integration Points
- `main()` loop at line 228 — the for-loop over `normalized_rows` is where form automation plugs in
- `FIELD_MAP` dict at line 25 — needs to be updated with actual Medinet selectors and field type info
- `fill_form_from_excel()` at line 168 — needs to handle text, dropdown, checkbox, radio, date picker per field type
- `TARGET_URL` at line 190 — should become the BDC form URL (or the navigation target)

</code_context>

<specifics>
## Specific Ideas

- BDC form screenshot provided — shows actual field layout, labels, and widget types
- Vietnamese field labels: Ngày khám, Có CCCD không?, Số CMND/CCCD, Họ và tên, Ngày sinh, Giới tính, SĐT, Chỗ ở hiện tại, Xã/Phường, Nghề nghiệp, Nơi công tác, Thời gian bắt đầu làm việc, Nghề công việc trước đây
- Xã/Phường dropdown has a clear (⊗) button — likely a searchable/autocomplete component, not a plain `<select>`
- "Tìm kiếm" button next to CCCD field exists but should be skipped
- Form may have additional fields below the visible screenshot area

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 02-form-automation*
*Context gathered: 2026-05-08*
