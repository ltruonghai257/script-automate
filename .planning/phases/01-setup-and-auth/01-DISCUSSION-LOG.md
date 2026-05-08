# Phase 1: Setup & Auth - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-05-08
**Phase:** 01-setup-and-auth
**Areas discussed:** Credentials handling, Login detection strategy, Session storage & reuse, Excel column mapping

---

## Credentials Handling

| Option | Description | Selected |
|--------|-------------|----------|
| Hardcoded in script | USERNAME/PASSWORD constants at top of file | |
| .env file | Store in git-ignored .env, load with python-dotenv | ✓ |
| Prompted at runtime | Ask each run via input() | |

**User's choice:** `.env` file
**Notes:** If `.env` is missing or variable unset, fall back to `input()`/`getpass()` prompts rather than exiting with an error.

---

## Login Detection Strategy

| Option | Description | Selected |
|--------|-------------|----------|
| Check URL after navigating to app | Navigate to patient page, check if redirected to /account/login | ✓ |
| Look for logged-in element | Check for specific authenticated UI element | |
| Try loading form page directly | Navigate to form, detect redirect | |

**User's choice:** URL check after navigation
**Notes:** Navigate to patient creation page; if `page.url` contains `/account/login`, session is expired.

---

## Session Storage & Reuse

| Option | Description | Selected |
|--------|-------------|----------|
| session.json in project root | Simple path, git-ignored | |
| .session/medinet_session.json | Organized subdirectory | ✓ |

**User's choice:** `.session/medinet_session.json`

| Expiry handling | Description | Selected |
|-----------------|-------------|----------|
| Auto re-login silently | Re-authenticate without any log output | ✓ |
| Print message then re-login | Log "Session expired" before re-authenticating | |

**Notes:** Silent re-authentication on expiry — no user-visible message.

---

## Excel Column Mapping

| Option | Description | Selected |
|--------|-------------|----------|
| Configurable dict in script | FIELD_MAP dict near top of file | |
| Separate config file | config.json or config.yaml | |
| You decide | Claude's discretion | ✓ |

**User's choice:** Claude's discretion on placement

| Column names | Description | Selected |
|--------------|-------------|----------|
| Fixed / known | Exact column names known in advance | |
| Print on load | Print discovered columns so user can set up mapping | ✓ |

**Notes:** Script prints discovered Excel column names on load. User replied "all" to type normalization question — normalize all types: dates → dd/mm/yyyy strings, numbers/IDs → strings (strip `.0`), NaN → None.

---

## Claude's Discretion

- Exact FIELD_MAP placement in script
- python-dotenv vs manual .env parsing (use python-dotenv)
- .gitignore entries (.env, .session/)

## Deferred Ideas

None.
