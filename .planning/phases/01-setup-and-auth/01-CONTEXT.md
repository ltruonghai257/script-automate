# Phase 1: Setup & Auth - Context

**Gathered:** 2026-05-08
**Status:** Ready for planning

<domain>
## Phase Boundary

Establish an authenticated Playwright session on the Medinet system (`quanlyskcd.medinet.org.vn`) and load patient data from `data.xlsx` — everything required before form filling can begin in Phase 2.

Delivers: working login flow, session persistence, login-state detection, and a clean row-iterator that yields normalized data dicts ready for Phase 2.

</domain>

<decisions>
## Implementation Decisions

### Credentials Handling
- **D-01:** Store credentials in a `.env` file (`MEDINET_USERNAME`, `MEDINET_PASSWORD`). Load via `python-dotenv`. `.env` must be git-ignored.
- **D-02:** If `.env` is missing or a variable is unset, fall back to `input()` / `getpass()` prompts at runtime — do not exit with an error.

### Login Detection
- **D-03:** Navigate to the patient creation page URL. Check `page.url` after navigation. If the current URL contains `/account/login`, the session is expired/absent → perform login. If not, session is valid → skip login.
- **D-04:** After successful login, always save updated `storage_state` so the session file is refreshed.

### Session Storage & Reuse
- **D-05:** Save Playwright `storage_state` to `.session/medinet_session.json`. Directory created automatically if absent.
- **D-06:** On session expiry (URL-check redirects to login), re-authenticate silently using stored credentials and save new session — no user prompt, no log message.
- **D-07:** Load the session file into `browser_context` at startup if it exists; skip loading if absent (first run).

### Excel Data Loading & Type Normalization
- **D-08:** Print discovered column names to stdout when `data.xlsx` is loaded, so the user can verify the mapping before the run proceeds.
- **D-09:** Normalize all cell values during load — no raw pandas types passed to Phase 2:
  - **Dates:** convert to `dd/mm/yyyy` strings.
  - **Numbers / IDs:** convert to strings, strip trailing `.0` (e.g. `123456.0` → `"123456"`).
  - **Booleans:** convert to `"True"` / `"False"` (Phase 2 will map to Vietnamese as needed).
  - **NaN / empty cells:** convert to `None` — Phase 2 skips fields where value is `None`.
- **D-10:** `FIELD_MAP` dict stays in the script (continuation of existing pattern in `form_automation.py`) — Claude's discretion on exact placement.

### Claude's Discretion
- Exact placement of `FIELD_MAP` constant in script (top-level config section).
- Whether to use `python-dotenv` `load_dotenv()` or manual `.env` parsing — use `python-dotenv` (already implicit from choice, add to `requirements.txt`).
- `.gitignore` entries to add: `.env`, `.session/`.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project
- `.planning/PROJECT.md` — Project scope, constraints, key decisions
- `.planning/REQUIREMENTS.md` — AUTH-01–03, DATA-01–03 requirements with acceptance criteria
- `.planning/ROADMAP.md` — Phase 1 success criteria and requirement mapping

### Existing Code
- `form_automation.py` — Existing Playwright setup, `HumanBehaviorSimulator`, Excel loading pattern to extend (not replace)

### No external specs — requirements fully captured in decisions above

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `HumanBehaviorSimulator` class (`form_automation.py`) — already implemented, reuse as-is for login interactions (typing credentials, clicking login button)
- `async_playwright` setup with anti-detection args — reuse the existing browser launch block
- `pd.read_excel()` call — extend with type normalization rather than replacing

### Established Patterns
- `asyncio`-based async/await throughout — all new code must use `await asyncio.sleep()`, not `time.sleep()`
- `headless=False` — keep for all Playwright usage in this phase
- `try/except` around top-level operations — match existing error handling style

### Integration Points
- `browser_context` created in `main()` — add `storage_state` load/save here
- Excel row loop in `main()` — normalised row dicts flow from here into Phase 2's form-fill logic
- Config constants block at top of file — add `MEDINET_URL`, `SESSION_PATH`, `EXCEL_FILE` here

</code_context>

<specifics>
## Specific Ideas

- Target login URL: `https://quanlyskcd.medinet.org.vn/account/login`
- Session file path: `.session/medinet_session.json`
- Patient creation page URL: TBD (to be discovered during research/execution — script should have it as a configurable constant)
- The form has date fields, numeric/ID fields, and potentially boolean fields — all require normalization at load time

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 01-setup-and-auth*
*Context gathered: 2026-05-08*
