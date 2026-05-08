# Phase 2: Form Automation - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-08
**Phase:** 02-form-automation
**Areas discussed:** Field type handling, Save-and-continue flow, Selector discovery strategy, Progress and error feedback, Date picker interaction, Form validation errors, First-run / dry-run mode, Human behavior tuning

---

## Field Type Handling

| Option | Description | Selected |
|--------|-------------|----------|
| Encode type in FIELD_MAP | Each entry includes a type: text/dropdown/checkbox/radio. Explicit and predictable. | |
| Auto-detect from DOM | Script inspects elements at runtime to pick the right method. | |
| Let Claude decide | Claude picks the approach during planning. | ✓ |

**User's choice:** Let Claude decide
**Notes:** User confirmed form has mixed types (text, dropdown, date picker, checkbox, radio). BDC form screenshot provided showing actual field layout.

---

## Save-and-Continue Flow

**User's choice:** Provided full navigation flow directly (no option selection)
**Notes:** User described the complete workflow:
1. Login → click "Đăng nhập"
2. Click "Khám sức khoẻ định kỳ" on navbar
3. Click "Danh sách khám sức khoẻ định kỳ"
4. Click "Nhập Phiếu" dropdown → "Khám sức khoẻ định kỳ"
5. Fill BDC form from Excel row
6. Click "Lưu Thay Đổi" → wait for save
7. Click "Thêm Mới Phiếu" → loop

Save confirmation mechanism: not sure (Claude to detect).
One-time navigation vs per-record: not sure (Claude to handle both).

---

## Selector Discovery Strategy

| Option | Description | Selected |
|--------|-------------|----------|
| Manual inspection first | Open form in browser, inspect with DevTools, provide selectors. | |
| Build a discovery helper | Script includes "discover mode" listing all fields. | |
| Let Claude decide | Claude picks the most practical approach. | ✓ |

**User's choice:** Let Claude decide
**Notes:** Excel column names are same/similar to Vietnamese form labels — simplifies mapping.

---

## Progress and Error Feedback

| Option | Description | Selected |
|--------|-------------|----------|
| Row-level only | "Processing row 5/100" and "Row 5 saved". | |
| Field-level detail | Show each field as it's filled. | |
| Let Claude decide | Claude picks the right verbosity. | ✓ |

**User's choice:** Let Claude decide

---

## Date Picker Interaction

| Option | Description | Selected |
|--------|-------------|----------|
| Type into input directly | Clear date field and type dd/mm/yyyy string. | ✓ |
| Interact with calendar widget | Click picker, navigate months, click day. | |
| Let Claude decide | Claude figures it out based on actual implementation. | |

**User's choice:** Type into the input directly

---

## Form Validation Errors

| Option | Description | Selected |
|--------|-------------|----------|
| Log and skip the row | Log failure, skip to next row. | |
| Stop and alert | Stop execution, print error details. | |
| Let Claude decide | Claude picks the best error handling strategy. | ✓ |

**User's choice:** Let Claude decide

---

## First-Run / Dry-Run Mode

| Option | Description | Selected |
|--------|-------------|----------|
| Yes, with selector discovery | --dry-run navigates to form, lists all fields with selectors/labels, exits. | ✓ |
| Yes, basic navigation only | --dry-run walks login → navigate → open form, confirms steps work. | |
| No dry-run needed | Just run and fix issues as they come. | |

**User's choice:** Yes, with selector discovery

---

## Human Behavior Tuning

| Option | Description | Selected |
|--------|-------------|----------|
| Current defaults are fine | Existing delay ranges work as-is. | |
| Make them configurable | Add constants for delay ranges. | |
| Let Claude decide | Claude picks the right balance. | ✓ |

**User's choice:** Let Claude decide
**Notes:** User indicated human behavior simulation is most important around save and create-new actions, not necessarily for every field fill.

---

## CCCD Search Button

| Option | Description | Selected |
|--------|-------------|----------|
| Click Tìm kiếm first | Enter CCCD → Search → wait for auto-fill → then fill remaining. | |
| Skip search, fill all manually | Enter CCCD, don't click Search, fill everything from Excel. | ✓ |
| Not sure | Let Claude handle it. | |

**User's choice:** Skip search, fill all manually

---

## Claude's Discretion

- Field type detection strategy
- Selector discovery approach
- Save confirmation detection
- Post-save navigation handling
- Form validation error handling
- Progress output verbosity
- Field-fill delay pacing

## Deferred Ideas

None — discussion stayed within phase scope.
