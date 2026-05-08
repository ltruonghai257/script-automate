# Stack Research — Playwright Form Automation

## Recommended Stack

### Core
- **Python 3.10+**: Required for modern async features and type hints
- **Playwright 1.48+**: Browser automation with async API, built-in auto-waiting, and actionability checks
- **Pandas 2.2+**: Excel/CSV data reading and row iteration
- **OpenPyXL 3.1+**: Excel file format support (required by Pandas for .xlsx)

### Authentication
- **storage_state()**: Playwright's built-in method to save/restore authenticated browser state (cookies, localStorage, IndexedDB). Saves login once, reuses across runs.
- **Credentials via environment variables**: Store username/password in `.env` file, never hardcode

### Anti-Detection
- **playwright-stealth** (optional): Community package that patches Playwright to hide automation fingerprints. Consider if the target site has aggressive bot detection.
- **Custom user agent**: Set realistic browser user agent string
- **Viewport**: Set realistic screen dimensions
- **`--disable-blink-features=AutomationControlled`**: Chrome flag to remove `navigator.webdriver` flag

### Human Behavior Simulation
- **Random delays**: `random.uniform()` between actions (500ms-3000ms)
- **Character-by-character typing**: `page.keyboard.type()` with per-character delays (50-200ms)
- **Random mouse movements**: Natural click positions with slight offsets
- **`press_sequentially()`**: Playwright's built-in method for character-by-character input with configurable delay

### What NOT to Use
- **Selenium**: Slower, no built-in async, less modern API. Playwright is the clear winner for 2025+.
- **Requests/httpx**: Can't handle JavaScript-rendered forms or complex interactions
- **Synchronous `time.sleep()`**: Blocks the event loop in async code. Use `asyncio.sleep()` instead.

## Confidence Levels
- Playwright + Pandas stack: **HIGH** — industry standard, well-documented
- storage_state for auth: **HIGH** — official Playwright pattern
- playwright-stealth: **MEDIUM** — community package, may break with Playwright updates
- Human behavior simulation approach: **HIGH** — proven pattern, already partially implemented
