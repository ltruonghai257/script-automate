# Medinet Form Automation

## What This Is

A Playwright-based automation script that reads patient records from an Excel file and fills them into the Medinet medical management system (https://quanlyskcd.medinet.org.vn/account/login) with human-like behavior to avoid detection. Each Excel row becomes one patient record — the script logs in, fills the form, saves, creates another, and repeats until all rows are processed.

## Core Value

Eliminate manual patient record entry by automating form filling from Excel, saving hours of repetitive data entry work.

## Requirements

### Validated

- ✓ Excel data reading via Pandas — existing
- ✓ Playwright browser automation with async API — existing
- ✓ Human behavior simulation (random delays, human-like typing/clicking) — existing
- ✓ Stealth browser settings (anti-detection) — existing
- ✓ Basic error handling with try-except — existing

### Active

- [ ] Login to Medinet system (auto-login or detect if already logged in)
- [ ] Navigate to patient record creation form after login
- [ ] Fill all form fields from Excel row data (text, dropdowns, checkboxes)
- [ ] Save each patient record and create the next one
- [ ] Loop through all Excel rows until end of file
- [ ] Handle form validation errors gracefully
- [ ] Configurable field-to-selector mapping for the specific Medinet form
- [ ] Progress tracking (current row / total rows)

### Out of Scope

- Parallel row processing — sequential is sufficient for this use case
- Headless mode — visible browser needed for debugging and trust
- Multi-site support — focused on Medinet only
- GUI or web interface — CLI script only

## Context

- **Target system**: Medinet (quanlyskcd.medinet.org.vn) — Vietnamese medical management platform
- **Data source**: Excel file (data.xlsx) with patient record data
- **Existing code**: form_automation.py has working Playwright setup, human behavior simulation, and Excel reading logic
- **Key gap**: Current script uses placeholder URL and selectors; needs to be adapted for the actual Medinet form flow
- **Login required**: Must handle authentication before form access
- **Form flow**: After saving a record, the system should allow creating another record (exact flow TBD during discuss phase)

## Constraints

- **Tech stack**: Python 3.x, Playwright, Pandas, OpenPyXL (already in requirements.txt)
- **Browser**: Chromium via Playwright
- **Visibility**: Non-headless mode for monitoring and debugging
- **Pacing**: Must use human-like delays to avoid bot detection

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Playwright over Selenium | Better async support, built-in stealth features, modern API | ✓ Good |
| Single script (monolithic) | Simple tool for personal use, no need for modular architecture | — Pending |
| Sequential row processing | Avoids rate limiting and detection; personal use doesn't need speed | — Pending |
| Excel as data source | User already has data in Excel format | ✓ Good |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-05-08 after initialization*
