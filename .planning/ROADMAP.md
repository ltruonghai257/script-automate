# Roadmap — Medinet Form Automation

## Overview
**3 phases** | **20 requirements mapped** | All v1 requirements covered ✓

| # | Phase | Goal | Requirements | Success Criteria |
|---|-------|------|--------------|------------------|
| 1 | Setup & Auth | Login, session persistence, and Excel data loading | AUTH-01, AUTH-02, AUTH-03, DATA-01, DATA-02, DATA-03 | 4 ✓ |
| 2 | Form Automation | Fill patient record forms with human-like behavior | FORM-01, FORM-02, FORM-03, FORM-04, BEHAV-01, BEHAV-02, BEHAV-03, WORK-01, WORK-02, WORK-03 | 4 ✓ |
| 3 | Resilience | Error handling, retry, and crash recovery | RESIL-01, RESIL-02, RESIL-03, RESIL-04 | 3 |

## Phase Details

### Phase 1: Setup & Auth
**Goal:** Establish authenticated session on Medinet and load patient data from Excel

**Requirements:** AUTH-01, AUTH-02, AUTH-03, DATA-01, DATA-02, DATA-03

**Success criteria:**
1. Script successfully logs into Medinet with provided credentials
2. Authenticated session is saved and restored on subsequent runs without re-login
3. Script detects existing login state and skips authentication when already logged in
4. Excel file is loaded and all rows are accessible for iteration

### Phase 2: Form Automation
**Goal:** Fill patient record forms from Excel data with natural human-like behavior

**Requirements:** FORM-01, FORM-02, FORM-03, FORM-04, BEHAV-01, BEHAV-02, BEHAV-03, WORK-01, WORK-02, WORK-03

**Success criteria:**
1. All form field types (text, dropdown, checkbox, radio) are filled correctly from Excel data
2. Actions include randomized delays and character-by-character typing that appear human
3. Each row results in a saved patient record, and a new blank form is opened for the next row
4. Progress is logged showing current row and total count throughout the run

### Phase 3: Resilience
**Goal:** Handle failures gracefully with retry logic and crash recovery

**Requirements:** RESIL-01, RESIL-02, RESIL-03, RESIL-04

**Plans:** 3 plans

**Plan list:**
- [ ] 03-01-PLAN.md — Implement Progress Tracking & Resume logic
- [ ] 03-02-PLAN.md — Implement Retry Mechanism & Automated Screenshots
- [ ] 03-03-PLAN.md — Implement Error Classification & Specialized Recovery Flows

**Success criteria:**
1. Network failures trigger automatic retry with exponential backoff
2. Script can resume from the last successfully completed row after a crash or interruption
3. Errors are classified by type and appropriate recovery actions are taken
4. Screenshots are captured on failure for debugging
