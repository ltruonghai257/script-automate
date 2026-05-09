# Phase 3: Resilience - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-09
**Phase:** 03-resilience
**Areas discussed:** Progress Tracking Mechanism, Retry Strategy & Backoff, Error Recovery Actions, Failure Artifacts (Screenshots)

---

## Progress Tracking Mechanism

| Option | Description | Selected |
|--------|-------------|----------|
| External JSON File | Save last successful row index to .session/progress.json. Safe and won't touch your source Excel. | ✓ |
| Update Excel Column | Add a 'Processed_At' column to data.xlsx and update it after each success. Easy for you to check. | |
| Separate 'Done' Excel | Save a copy of the Excel file named data_processed.xlsx with status updates. | |

**User's choice:** External JSON File
**Notes:** Preferred to keep the source Excel untouched and use a dedicated state file.

---

## Retry Strategy & Backoff

| Option | Description | Selected |
|--------|-------------|----------|
| Standard (3 Retries) | 3 retries with exponential backoff (2s, 4s, 8s). Good balance. | ✓ |
| Robust (5 Retries) | 5 retries with longer backoff. Better for very unstable connections. | |

**User's choice:** Standard (3 Retries)
**Notes:** 3 attempts is sufficient for typical network blips.

---

## Login Retries

| Option | Description | Selected |
|--------|-------------|----------|
| Single Re-login Attempt | Try to re-login once if session expires during the run. | |
| Continuous Re-login | Infinite re-login attempts (don't stop until site is back). | ✓ |

**User's choice:** Continuous Re-login
**Notes:** The script should be able to recover its session indefinitely during long runs.

---

## Error Recovery Actions (Validation Errors)

| Option | Description | Selected |
|--------|-------------|----------|
| Skip and Continue | Log the error, capture a screenshot, and move to the next row. | ✓ |
| Pause and Prompt | Pause and wait for user input before deciding. | |
| Stop Run | Terminate the script immediately. | |

**User's choice:** Skip and Continue
**Notes:** Hands-off automation is preferred. Bad data in one row shouldn't block others.

---

## Failure Artifacts (Screenshots)

| Option | Description | Selected |
|--------|-------------|----------|
| Screenshots Only | Save .png screenshot only. | |
| Screenshots + HTML Source | Save both .png screenshot and .html source code. | |

**User's choice:** Capture and save row errors in json, reason why
**Notes:** User specifically requested a JSON log of failures with reasons. I've integrated this into the Progress Tracking decision as well. Screenshots remain as a requirement.

---

## Claude's Discretion

- Exact JSON schema for progress/error logging.
- Categorization of specific exception types.
- CLI output formatting for resilience events.

## Deferred Ideas

None — discussion stayed within phase scope.

---

*Phase: 03-resilience*
*Discussion log generated: 2026-05-09*
