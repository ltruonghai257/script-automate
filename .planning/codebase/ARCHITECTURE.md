# Architecture Overview

## System Type

**Single-Script Automation Tool**: Monolithic Python script for browser-based form automation.

## Architectural Pattern

### Procedural with Class Helpers
- Main logic in `main()` async function
- Helper class `HumanBehaviorSimulator` for behavior simulation
- No dependency injection or inversion of control
- Direct function calls and class static methods

## Component Structure

```
main()
  ├── Configuration setup (EXCEL_FILE, TARGET_URL, FORM_CONFIG)
  ├── Excel data loading (Pandas)
  ├── Playwright browser initialization
  │   ├── Browser launch with stealth args
  │   ├── Context creation (viewport, user agent)
  │   └── Page creation
  ├── Form processing loop
  │   ├── Page navigation
  │   ├── Row iteration (Excel data)
  │   ├── Form filling (fill_form_from_excel)
  │   │   └── Human-like typing (HumanBehaviorSimulator)
  │   ├── Form submission
  │   └── Random delays between actions
  └── Cleanup (browser close)
```

## Data Flow

1. **Input**: Excel file (XLSX) with form data
2. **Processing**: Pandas loads data → DataFrame → row iteration
3. **Execution**: For each row → navigate to form → fill fields → submit
4. **Output**: Form submissions to target website (side effect)

## Concurrency Model

- **Async/Await**: Single-threaded async execution
- **No parallelism**: Sequential row processing
- **Browser automation**: Async Playwright API calls

## Error Handling

- **Try-except blocks**: Around Excel reading and automation loop
- **Basic logging**: Print statements for progress and errors
- **No structured logging**: No logging framework
- **No retry logic**: Fail-fast on errors

## State Management

- **No persistent state**: All state in-memory
- **No database**: Excel is source of truth
- **No session storage**: Each run is independent
