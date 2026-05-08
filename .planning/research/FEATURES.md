# Features Research — Form Automation Tool

## Table Stakes (Must Have)

### Authentication
- Login with credentials, session reuse via storage_state(), login detection
- Complexity: LOW

### Form Filling
- Text inputs (locator.fill()), dropdowns (select_option()), checkboxes (check()), radio buttons
- Complexity: LOW

### Data Processing
- Excel reading via Pandas, row iteration, empty value handling, type conversion
- Complexity: LOW

### Human Behavior
- Random delays (500ms-3000ms), char-by-char typing (50-200ms), natural pauses
- Complexity: LOW (partially implemented)

### Workflow
- Sequential row processing, save-and-create-next loop, progress logging
- Complexity: LOW

## Differentiators

### Resilience
- Retry logic with exponential backoff for network failures
- Checkpointing: save progress after each row to resume on crash
- Complexity: MEDIUM

### Error Handling
- Classify errors (network, validation, auth), per-type recovery strategies
- Screenshot on failure for debugging
- Complexity: MEDIUM

## Anti-Features (Deliberately NOT Building)
- Parallel processing (increases detection risk)
- Headless mode (need visibility for debugging)
- Multi-site support (focused on Medinet only)
- GUI/Web interface (CLI only)
