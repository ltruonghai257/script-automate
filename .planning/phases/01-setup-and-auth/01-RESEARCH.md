# Phase 1: Setup & Auth - Research

**Phase:** 1 — Setup & Auth  
**Researched:** 2026-05-08  
**Confidence:** High (official docs + established patterns)

## Standard Stack

**Use these libraries — no alternatives:**

- **python-dotenv** (`pip install python-dotenv`) — Environment variable management
  - Industry standard for .env file handling
  - Zero dependencies, simple API
  - Built-in fallback support via `os.getenv(key, default)`

- **Playwright async API** (already in use) — Browser automation
  - `storage_state()` method for session persistence
  - `browser.new_context(storage_state=path)` for session restoration
  - Official Python bindings, well-maintained

- **Pandas** (already in use) — Excel data handling
  - `pd.read_excel()` with openpyxl engine
  - Built-in type conversion utilities
  - `pd.notna()` for NaN detection

## Architecture Patterns

### Session Management Pattern (Playwright Official)

```python
# 1. Save authenticated state after login
await context.storage_state(path=".session/medinet_session.json")

# 2. Load state on startup (if exists)
context = await browser.new_context(
    storage_state=".session/medinet_session.json" if os.path.exists(".session/medinet_session.json") else None
)

# 3. Detect session expiry via URL check
await page.goto("https://target.com/protected-page")
if "/login" in page.url:
    # Session expired, re-authenticate
    await perform_login(page)
    await context.storage_state(path=".session/medinet_session.json")
```

**Why this works:**
- `storage_state()` captures cookies, localStorage, and IndexedDB
- File-based persistence survives script restarts
- URL-based detection is more reliable than element checks (no race conditions)

### Credential Handling Pattern (python-dotenv Standard)

```python
from dotenv import load_dotenv
import os
import getpass

# Load .env early (before any os.getenv calls)
load_dotenv()

# Fallback chain: .env → interactive prompt
username = os.getenv("MEDINET_USERNAME")
if not username:
    username = input("Medinet username: ")

password = os.getenv("MEDINET_PASSWORD")
if not password:
    password = getpass.getpass("Medinet password: ")
```

**Critical rules:**
- Call `load_dotenv()` once at module top-level, before any `os.getenv()`
- Use `getpass.getpass()` for password prompts (hides input)
- Never use `load_dotenv(override=True)` unless explicitly needed (respects existing env vars)

### Excel Data Normalization Pattern

```python
import pandas as pd
import numpy as np

df = pd.read_excel("data.xlsx")

# Print discovered columns for user verification
print(f"Discovered columns: {list(df.columns)}")

# Normalize all values row-by-row
for index, row in df.iterrows():
    normalized_row = {}
    for col, value in row.items():
        if pd.isna(value):
            normalized_row[col] = None
        elif isinstance(value, pd.Timestamp):
            # Dates → dd/mm/yyyy strings
            normalized_row[col] = value.strftime("%d/%m/%Y")
        elif isinstance(value, (int, float)):
            # Numbers → strings, strip .0 suffix
            normalized_row[col] = str(int(value)) if value == int(value) else str(value)
        elif isinstance(value, bool):
            # Booleans → "True"/"False" strings
            normalized_row[col] = str(value)
        else:
            # Already string or other
            normalized_row[col] = str(value)
    
    # normalized_row is now ready for form filling
```

**Why normalize at load time:**
- Pandas types (Timestamp, float64, NaN) don't serialize cleanly
- Form automation expects strings
- Normalization once > type checks everywhere

## Don't Hand-Roll

**NEVER build custom solutions for these:**

1. **Environment variable loading** — Use `python-dotenv`, not manual `.env` parsing
   - Handles edge cases (quotes, comments, multiline values)
   - Standard across Python ecosystem

2. **Session storage** — Use Playwright's `storage_state()`, not manual cookie extraction
   - Captures localStorage + IndexedDB automatically
   - Handles cookie expiry, domain scoping, secure flags

3. **Date parsing from Excel** — Use Pandas' built-in datetime handling
   - Excel stores dates as serial numbers (days since 1900-01-01)
   - Pandas converts automatically with `pd.read_excel()`
   - Manual parsing will break on timezone/locale edge cases

4. **Password input** — Use `getpass.getpass()`, not `input()`
   - Hides password from terminal echo
   - Cross-platform (Windows/Mac/Linux)

## Common Pitfalls

### 1. Session Expiry Detection

**Problem:** Checking for login button presence races with page load  
**Solution:** Navigate to protected page, check URL after navigation completes

```python
# ❌ BAD: Element check races with redirects
login_button = await page.query_selector("#login-button")
if login_button:
    # May be false negative if redirect hasn't happened yet

# ✅ GOOD: URL check after navigation
await page.goto("https://site.com/patient/create")
await page.wait_for_load_state("networkidle")
if "/login" in page.url or "/account/login" in page.url:
    # Session expired
```

### 2. storage_state() Timing

**Problem:** Saving state before authentication completes  
**Solution:** Wait for post-login navigation/element before saving

```python
# ❌ BAD: Save immediately after click
await page.click("#login-button")
await context.storage_state(path="session.json")  # Cookies not set yet!

# ✅ GOOD: Wait for authenticated state indicator
await page.click("#login-button")
await page.wait_for_url("**/dashboard")  # Or wait_for_selector on post-login element
await context.storage_state(path="session.json")
```

### 3. .env File Security

**Problem:** Committing .env to git  
**Solution:** Add to .gitignore BEFORE first commit

```bash
# Create .env and .gitignore together
echo "MEDINET_USERNAME=user" > .env
echo "MEDINET_PASSWORD=pass" >> .env
echo ".env" >> .gitignore
echo ".session/" >> .gitignore
```

**Also create .env.example** (safe to commit):
```
MEDINET_USERNAME=your_username_here
MEDINET_PASSWORD=your_password_here
```

### 4. NaN vs None Confusion

**Problem:** `pd.isna(value)` returns True for both NaN and None, but form logic needs None  
**Solution:** Explicitly convert NaN to None

```python
# ❌ BAD: NaN leaks into form logic
if value:  # NaN is truthy!
    await page.fill(selector, value)

# ✅ GOOD: Normalize to None
value = None if pd.isna(value) else str(value)
if value is not None:
    await page.fill(selector, value)
```

### 5. Async/Await Consistency

**Problem:** Mixing `time.sleep()` with async code blocks event loop  
**Solution:** Always use `await asyncio.sleep()` in async functions

```python
# ❌ BAD: Blocks entire event loop
import time
time.sleep(2)

# ✅ GOOD: Yields to event loop
import asyncio
await asyncio.sleep(2)
```

## Code Examples

### Complete Login Flow with Session Persistence

```python
import os
from pathlib import Path
from dotenv import load_dotenv
import getpass

load_dotenv()

SESSION_FILE = ".session/medinet_session.json"
LOGIN_URL = "https://quanlyskcd.medinet.org.vn/account/login"
PATIENT_CREATE_URL = "https://quanlyskcd.medinet.org.vn/patient/create"  # Example

async def ensure_authenticated(context, page):
    """Ensure session is authenticated, login if needed."""
    
    # Create session directory if needed
    Path(".session").mkdir(exist_ok=True)
    
    # Navigate to protected page to test session
    await page.goto(PATIENT_CREATE_URL)
    await page.wait_for_load_state("networkidle")
    
    # Check if redirected to login
    if "/login" in page.url:
        print("Session expired or absent, logging in...")
        
        # Get credentials (from .env or prompt)
        username = os.getenv("MEDINET_USERNAME")
        if not username:
            username = input("Medinet username: ")
        
        password = os.getenv("MEDINET_PASSWORD")
        if not password:
            password = getpass.getpass("Medinet password: ")
        
        # Perform login (adjust selectors to actual Medinet form)
        await page.goto(LOGIN_URL)
        await page.fill("#username", username)  # Adjust selector
        await page.fill("#password", password)  # Adjust selector
        await page.click("button[type='submit']")  # Adjust selector
        
        # Wait for post-login navigation
        await page.wait_for_url(f"**{PATIENT_CREATE_URL}**", timeout=10000)
        
        # Save authenticated state
        await context.storage_state(path=SESSION_FILE)
        print("Login successful, session saved")
    else:
        print("Session valid, skipping login")
```

### Excel Data Loading with Normalization

```python
import pandas as pd

def load_and_normalize_excel(filepath):
    """Load Excel and normalize all values to strings/None."""
    df = pd.read_excel(filepath)
    
    # Print columns for user verification
    print(f"Discovered columns: {list(df.columns)}")
    
    normalized_rows = []
    for index, row in df.iterrows():
        normalized = {}
        for col, value in row.items():
            if pd.isna(value):
                normalized[col] = None
            elif isinstance(value, pd.Timestamp):
                normalized[col] = value.strftime("%d/%m/%Y")
            elif isinstance(value, (int, float)):
                # Strip .0 from whole numbers
                normalized[col] = str(int(value)) if value == int(value) else str(value)
            elif isinstance(value, bool):
                normalized[col] = str(value)
            else:
                normalized[col] = str(value)
        normalized_rows.append(normalized)
    
    return normalized_rows

# Usage
rows = load_and_normalize_excel("data.xlsx")
for row in rows:
    # All values are now str or None
    if row["patient_name"] is not None:
        await page.fill("#name", row["patient_name"])
```

### Browser Context Setup with Session Loading

```python
async def create_browser_context(browser):
    """Create context with session state if available."""
    storage_state = SESSION_FILE if os.path.exists(SESSION_FILE) else None
    
    context = await browser.new_context(
        storage_state=storage_state,
        viewport={'width': 1920, 'height': 1080},
        user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    )
    
    return context
```

## Validation Architecture

**Not applicable** — This phase has no validation requirements beyond functional verification (login works, Excel loads, session persists). Validation strategy is for phases with complex business logic or data transformations.

## Research Confidence

- **Playwright session management:** ✓ High (official docs, tested pattern)
- **python-dotenv usage:** ✓ High (industry standard, official docs)
- **Pandas type normalization:** ✓ High (official API, common pattern)
- **Anti-detection settings:** ✓ Medium (existing code already has stealth args, no additional research needed)

## Sources

- Playwright Python Authentication Docs: https://playwright.dev/python/docs/auth
- python-dotenv Best Practices: https://codeconverter.com/articles/python-dotenv
- Pandas read_excel API: https://pandas.pydata.org/docs/reference/api/pandas.read_excel.html
- Existing codebase: `form_automation.py` (HumanBehaviorSimulator, browser launch args)

---

*Phase: 01-setup-and-auth*  
*Research complete: 2026-05-08*
