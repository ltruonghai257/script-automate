---
wave: 1
depends_on: []
files_modified:
  - .env.example
  - .gitignore
  - requirements.txt
  - form_automation.py
autonomous: true
requirements_addressed: [AUTH-01, AUTH-02, AUTH-03]
---

# Plan: Credentials and Session Management

## Goal
Implement credential loading from .env with fallback prompts, and Playwright session persistence using storage_state.

## Tasks

<task id="1.1">
<read_first>
- .gitignore (check current entries)
- requirements.txt (check if python-dotenv exists)
</read_first>

<action>
Add python-dotenv to requirements.txt if not present, create .env.example template, and update .gitignore to exclude .env and .session/ directory.

**Exact changes:**

1. **requirements.txt** — Add if missing:
```
python-dotenv==1.0.0
```

2. **.env.example** — Create new file:
```
# Medinet Credentials
MEDINET_USERNAME=your_username_here
MEDINET_PASSWORD=your_password_here
```

3. **.gitignore** — Add these lines if not present:
```
.env
.session/
```
</action>

<acceptance_criteria>
- requirements.txt contains `python-dotenv`
- .env.example exists and contains MEDINET_USERNAME and MEDINET_PASSWORD placeholders
- .gitignore contains `.env` and `.session/` entries
</acceptance_criteria>
</task>

<task id="1.2">
<read_first>
- form_automation.py (lines 1-20: imports and config section)
- .planning/phases/01-setup-and-auth/01-RESEARCH.md (Credential Handling Pattern section)
- .planning/phases/01-setup-and-auth/01-CONTEXT.md (D-01, D-02: credentials decisions)
</read_first>

<action>
Add credential loading logic at the top of form_automation.py using python-dotenv with fallback to interactive prompts.

**Add after existing imports (around line 10):**
```python
from dotenv import load_dotenv
import getpass
from pathlib import Path
```

**Add new config constants section (before HumanBehaviorSimulator class, around line 11):**
```python
# Load environment variables
load_dotenv()

# Configuration constants
LOGIN_URL = "https://quanlyskcd.medinet.org.vn/account/login"
SESSION_FILE = ".session/medinet_session.json"
EXCEL_FILE = "data.xlsx"

def get_credentials():
    """Get credentials from .env or prompt user."""
    username = os.getenv("MEDINET_USERNAME")
    if not username:
        username = input("Medinet username: ")
    
    password = os.getenv("MEDINET_PASSWORD")
    if not password:
        password = getpass.getpass("Medinet password: ")
    
    return username, password
```
</action>

<acceptance_criteria>
- form_automation.py imports `load_dotenv`, `getpass`, and `Path`
- `load_dotenv()` is called at module level before any `os.getenv()` calls
- `get_credentials()` function exists and returns tuple of (username, password)
- `get_credentials()` uses `os.getenv()` with fallback to `input()` for username
- `get_credentials()` uses `getpass.getpass()` for password prompt (not `input()`)
- Config constants LOGIN_URL, SESSION_FILE, EXCEL_FILE are defined
</acceptance_criteria>
</task>

<task id="1.3">
<read_first>
- form_automation.py (lines 87-165: main() function)
- .planning/phases/01-setup-and-auth/01-RESEARCH.md (Session Management Pattern, Complete Login Flow sections)
- .planning/phases/01-setup-and-auth/01-CONTEXT.md (D-03, D-04, D-05, D-06, D-07: session decisions)
</read_first>

<action>
Implement session persistence in main() function: load storage_state on context creation, add ensure_authenticated() function that detects session expiry via URL check and performs login if needed, save session after successful authentication.

**Add new function before main() (around line 86):**
```python
async def ensure_authenticated(context, page):
    """Ensure session is authenticated, login if needed."""
    # Create session directory
    Path(".session").mkdir(exist_ok=True)
    
    # Navigate to a protected page to test session
    # Using login URL as test - if we're not redirected, session is valid
    await page.goto(LOGIN_URL)
    await page.wait_for_load_state("networkidle")
    
    # Check if we're on the login page (session expired/absent)
    if "/account/login" in page.url:
        print("Session expired or absent, logging in...")
        
        # Get credentials
        username, password = get_credentials()
        
        # Perform login (selectors will need adjustment based on actual form)
        await page.fill('input[name="username"]', username)  # Adjust selector after inspecting page
        await page.fill('input[name="password"]', password)  # Adjust selector after inspecting page
        await page.click('button[type="submit"]')  # Adjust selector after inspecting page
        
        # Wait for post-login navigation (adjust URL pattern based on actual redirect)
        await page.wait_for_url("**/dashboard**", timeout=10000)  # Adjust expected URL
        
        # Save authenticated state
        await context.storage_state(path=SESSION_FILE)
        print("Login successful, session saved")
    else:
        print("Session valid, skipping login")
```

**Modify main() function's browser context creation (around line 119):**

Replace:
```python
context = await browser.new_context(
    viewport={'width': 1920, 'height': 1080},
    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
)
```

With:
```python
# Load session state if exists
storage_state = SESSION_FILE if os.path.exists(SESSION_FILE) else None

context = await browser.new_context(
    storage_state=storage_state,
    viewport={'width': 1920, 'height': 1080},
    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
)
```

**Add authentication check after page creation (around line 125, after `page = await context.new_page()`):**
```python
# Ensure we're authenticated before proceeding
await ensure_authenticated(context, page)
```
</action>

<acceptance_criteria>
- `ensure_authenticated()` function exists and is async
- Function creates `.session/` directory if missing using `Path(".session").mkdir(exist_ok=True)`
- Function navigates to LOGIN_URL and checks if current URL contains "/account/login"
- If on login page: calls `get_credentials()`, fills username/password fields, clicks submit, waits for post-login URL, saves storage_state
- If not on login page: prints "Session valid, skipping login" and returns
- main() loads storage_state from SESSION_FILE if file exists, passes to `browser.new_context()`
- main() calls `ensure_authenticated(context, page)` after creating page but before any form operations
- `await context.storage_state(path=SESSION_FILE)` is called after successful login
</acceptance_criteria>
</task>

## Verification

### Manual Verification Steps
1. Delete `.session/medinet_session.json` if it exists
2. Run script without `.env` file — should prompt for username/password
3. Verify login succeeds and `.session/medinet_session.json` is created
4. Run script again — should skip login and print "Session valid"
5. Delete session file, create `.env` with credentials, run script — should login without prompts

### Automated Checks
```bash
# Check dependencies
grep -q "python-dotenv" requirements.txt && echo "✓ python-dotenv in requirements" || echo "✗ Missing python-dotenv"

# Check .gitignore
grep -q "^\.env$" .gitignore && echo "✓ .env in .gitignore" || echo "✗ Missing .env"
grep -q "^\.session/" .gitignore && echo "✓ .session/ in .gitignore" || echo "✗ Missing .session/"

# Check .env.example
test -f .env.example && grep -q "MEDINET_USERNAME" .env.example && echo "✓ .env.example exists" || echo "✗ Missing .env.example"

# Check code structure
grep -q "from dotenv import load_dotenv" form_automation.py && echo "✓ dotenv imported" || echo "✗ Missing dotenv import"
grep -q "def get_credentials" form_automation.py && echo "✓ get_credentials() exists" || echo "✗ Missing get_credentials()"
grep -q "async def ensure_authenticated" form_automation.py && echo "✓ ensure_authenticated() exists" || echo "✗ Missing ensure_authenticated()"
grep -q "storage_state=storage_state" form_automation.py && echo "✓ storage_state loaded" || echo "✗ Missing storage_state loading"
```

## Must-Haves (Goal-Backward Verification)

From phase goal: "Establish authenticated session on Medinet and load patient data from Excel"

- [ ] Script can log in with credentials from .env
- [ ] Script can log in with prompted credentials when .env is missing
- [ ] Authenticated session is saved to `.session/medinet_session.json`
- [ ] Session is restored on subsequent runs (no re-login)
- [ ] Script detects existing login state and skips authentication

## Dependencies

None — this is wave 1, no dependencies.

## Notes

- Login form selectors (`input[name="username"]`, etc.) are placeholders and MUST be adjusted after inspecting the actual Medinet login page
- Post-login URL pattern (`**/dashboard**`) is a placeholder and MUST be adjusted based on actual redirect behavior
- The URL-based session detection (`"/account/login" in page.url`) is more reliable than element checks because it waits for navigation to complete
