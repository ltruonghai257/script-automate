# Requirements — Medinet Form Automation

## v1 Requirements

### Authentication
- [ ] **AUTH-01**: User can log in with username/password on the Medinet login page
- [ ] **AUTH-02**: Authenticated session is saved via storage_state and reused on subsequent runs to skip re-login
- [ ] **AUTH-03**: Script detects if already logged in before attempting login

### Form Filling
- [ ] **FORM-01**: Script fills text input fields from Excel data using locator.fill()
- [ ] **FORM-02**: Script selects options in dropdown/select elements using locator.select_option()
- [ ] **FORM-03**: Script checks/unchecks checkbox fields using locator.check()
- [ ] **FORM-04**: Script selects radio button options using locator.check()

### Data Processing
- [ ] **DATA-01**: Script reads patient data from Excel file (data.xlsx) via Pandas
- [ ] **DATA-02**: Script iterates through all rows sequentially from first to last
- [ ] **DATA-03**: Script skips form fields when corresponding Excel cell is empty or NaN

### Human Behavior
- [ ] **BEHAV-01**: Script adds random delays (500ms-3000ms) between actions to appear human
- [ ] **BEHAV-02**: Script types text character-by-character with variable speed (50-200ms per character)
- [ ] **BEHAV-03**: Script adds random pauses before and after click actions (200-1000ms)

### Workflow
- [ ] **WORK-01**: Script processes rows one at a time in sequential order
- [ ] **WORK-02**: After saving a record, script creates a new blank patient record form for the next row
- [ ] **WORK-03**: Script logs progress showing current row number and total rows

### Resilience
- [x] **RESIL-01**: Script retries failed actions with exponential backoff on network errors
- [x] **RESIL-02**: Script saves progress after each successful row, enabling resume from last completed row on restart
- [x] **RESIL-03**: Script classifies errors by type (network, validation, auth) and applies per-type recovery
- [x] **RESIL-04**: Script captures a screenshot on failure for debugging

## v2 Requirements (Deferred)
(None — all features included in v1)

## Out of Scope
- Parallel row processing — increases bot detection risk, not needed for personal use
- Headless mode — visible browser needed for monitoring and debugging
- Multi-site support — focused exclusively on Medinet
- GUI or web interface — CLI script only

## Traceability
<!-- Filled by roadmap -->

| REQ-ID | Phase | Status |
|--------|-------|--------|
| AUTH-01 | 1 | Pending |
| AUTH-02 | 1 | Pending |
| AUTH-03 | 1 | Pending |
| DATA-01 | 1 | Pending |
| DATA-02 | 1 | Pending |
| DATA-03 | 1 | Pending |
| FORM-01 | 2 | Pending |
| FORM-02 | 2 | Pending |
| FORM-03 | 2 | Pending |
| FORM-04 | 2 | Pending |
| BEHAV-01 | 2 | Pending |
| BEHAV-02 | 2 | Pending |
| BEHAV-03 | 2 | Pending |
| WORK-01 | 2 | Pending |
| WORK-02 | 2 | Pending |
| WORK-03 | 2 | Pending |
| RESIL-01 | 3 | Complete |
| RESIL-02 | 3 | Complete |
| RESIL-03 | 3 | Complete |
| RESIL-04 | 3 | Complete |
