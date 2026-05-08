# Research Summary — Medinet Form Automation

## Key Findings

### Stack
Python 3.10+ with Playwright 1.48+ (async), Pandas 2.2+, OpenPyXL 3.1+. Use `storage_state()` for auth persistence. Avoid `time.sleep()` in async code — use `asyncio.sleep()`.

### Table Stakes
- Login + session reuse (storage_state)
- Form filling for all input types (text, dropdown, checkbox, radio)
- Excel reading with row iteration
- Human-like delays and typing cadence
- Sequential save-and-create-next workflow
- Progress logging

### Architecture
Single-script with logical sections: config → auth → data load → form fill loop → error handling. Build order: auth first, then form navigation, then field mapping, then fill loop, then error handling.

### Watch Out For
1. **Bot detection** — randomize everything, add human "mistakes"
2. **Session expiration** — check auth before each row
3. **Selector fragility** — use multiple fallback selectors
4. **Vietnamese character encoding** — ensure UTF-8 throughout
5. **No resume capability** — track progress to file for crash recovery
6. **Silent validation failures** — verify success after each submit
