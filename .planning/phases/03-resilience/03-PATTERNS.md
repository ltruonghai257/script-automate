# Phase 03: Resilience - Pattern Map

**Mapped:** 2026-05-09
**Files analyzed:** 1 existing script to be modified, 1 new JSON state file
**Analogs found:** 2 / 2

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `form_automation.py` | controller | request-response | `form_automation.py` (self) | exact |
| `.session/progress.json` | persistence | state-storage | `.session/validation_errors.json` | high |

## Pattern Assignments

### `form_automation.py` (controller, request-response)

**Analog:** `form_automation.py` (Current implementation)

**Imports pattern** (lines 1-18):
```python
import asyncio
import random
import os
import getpass
import re
import argparse
import json
from pathlib import Path
from playwright.async_api import async_playwright
from dotenv import load_dotenv
import pandas as pd
```

**Persistence Pattern (Analog: `ValidationErrorLogger`)** (lines 191-205):
```python
class ValidationErrorLogger:
    @staticmethod
    def log_validation_error(cccd, row_num, errors, row_data=None):
        try:
            Path(".session").mkdir(exist_ok=True)
            # Load existing errors
            failed_records = []
            if os.path.exists(VALIDATION_ERROR_LOG_FILE):
                with open(VALIDATION_ERROR_LOG_FILE, 'r', encoding='utf-8') as f:
                    failed_records = json.load(f)
            # ...
```

**Core Processing Loop Pattern** (lines 438-460):
```python
            total = len(normalized_rows)
            for index, row in enumerate(normalized_rows):
                row_num = index + 1
                cccd = row.get("Số CCCD")
                
                # ... check skipped ...
                
                # Fill all mapped fields
                await fill_form_from_excel(page, row, FIELD_MAP)

                # Save record
                # ...
```

---

### `.session/progress.json` (persistence, state-storage)

**Analog:** `.session/validation_errors.json` (implied by `ValidationErrorLogger`)

**JSON Structure Pattern:**
```json
{
  "last_successful_index": 5,
  "failures": [
    {
      "index": 6,
      "cccd": "012345678901",
      "patient_name": "NGUYEN VAN A",
      "error": "Timeout after 30s",
      "timestamp": "2026-05-09 10:30:00",
      "screenshot_path": ".session/failures/fail_row_6_20260509_103000.png"
    }
  ]
}
```

## Shared Patterns

### Exponential Backoff & Retry
**Source:** RESEARCH.md (Recommended Pattern)
**Apply to:** `fill_form_from_excel` and `save_and_create_new` calls in `main()`
```python
async def execute_with_retry(action, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await action()
        except Exception as e:
            if is_retryable(e) and attempt < max_retries - 1:
                delay = 2 ** (attempt + 1)
                print(f"  Transient error: {e}. Retrying in {delay}s... (Attempt {attempt+1}/{max_retries})")
                await asyncio.sleep(delay)
            else:
                raise e
```

### Exception Classification
**Source:** RESEARCH.md (Recommended Pattern)
**Apply to:** Retry logic to distinguish transient from terminal errors.
```python
def is_retryable(error):
    from playwright.async_api import TimeoutError as PlaywrightTimeoutError
    if isinstance(error, (PlaywrightTimeoutError, asyncio.TimeoutError)):
        return True
    msg = str(error).lower()
    retryable_codes = ["net::err_connection_reset", "net::err_name_not_resolved", "net::err_timed_out", "target closed"]
    return any(code in msg for code in retryable_codes)
```

### Screenshot Capture
**Source:** RESEARCH.md & Playwright API
**Apply to:** Error handling block when retries are exhausted or terminal error occurs.
```python
timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
screenshot_path = f".session/failures/fail_row_{index}_{timestamp}.png"
Path(".session/failures").mkdir(parents=True, exist_ok=True)
await page.screenshot(path=screenshot_path)
```

### Atomic State Update
**Source:** RESEARCH.md (Open Question recommendation)
**Apply to:** `ProgressTracker` to prevent JSON corruption.
```python
import tempfile

def save_json_atomic(path, data):
    with tempfile.NamedTemporaryFile('w', dir=os.path.dirname(path), delete=False) as tf:
        json.dump(data, tf, indent=2)
        tempname = tf.name
    os.replace(tempname, path)
```

## No Analog Found

Files with no close match in the codebase (planner should use RESEARCH.md patterns instead):

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `continuous_re_login` | logic | loop | Existing `ensure_authenticated` only checks once; needs to be callable in a loop. |

## Metadata

**Analog search scope:** Project root and `.session/` directory.
**Files scanned:** 3
**Pattern extraction date:** 2026-05-09
