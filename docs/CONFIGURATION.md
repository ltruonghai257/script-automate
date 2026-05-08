<!-- generated-by: gsd-doc-writer -->

# Configuration

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| MEDINET_USERNAME | Required | - | Medinet account username for login |
| MEDINET_PASSWORD | Required | - | Medinet account password for login |
| EXCEL_FILE | Optional | data.xlsx | Path to Excel file containing patient data |
| MATCHING_MODE | Optional | vector | Nghề nghiệp matching mode: "fuzzy" or "vector" |
| FUZZY_THRESHOLD | Optional | 70 | Fuzzy matching threshold (0-100), higher = stricter |
| VECTOR_THRESHOLD | Optional | 0.3 | Vector similarity threshold (0.0-1.0), higher = stricter |

## Config File Format

The project uses environment variables via a `.env` file (python-dotenv). No additional config files are used.

Example `.env` file:
```bash
MEDINET_USERNAME=your_username_here
MEDINET_PASSWORD=your_password_here
EXCEL_FILE=data.xlsx
MATCHING_MODE=vector
FUZZY_THRESHOLD=70
VECTOR_THRESHOLD=0.3
```

## Required vs Optional Settings

**Required settings** (cause startup failure if missing):
- `MEDINET_USERNAME`: Required for authentication. Missing value causes login failure.
- `MEDINET_PASSWORD`: Required for authentication. Missing value causes login failure.

**Optional settings** (have defaults):
- `EXCEL_FILE`: Defaults to `data.xlsx` if not specified.
- `MATCHING_MODE`: Defaults to `vector` if not specified.
- `FUZZY_THRESHOLD`: Defaults to `70` if not specified.
- `VECTOR_THRESHOLD`: Defaults to `0.3` if not specified.

## Defaults

| Variable | Default Value | Where Set |
|----------|---------------|-----------|
| EXCEL_FILE | data.xlsx | `load_and_normalize_excel()` function in form_automation.py |
| MATCHING_MODE | vector | `load_and_normalize_excel()` function in form_automation.py |
| FUZZY_THRESHOLD | 70 | `load_and_normalize_excel()` function in form_automation.py |
| VECTOR_THRESHOLD | 0.3 | `load_and_normalize_excel()` function in form_automation.py |

## Per-Environment Overrides

The project does not have per-environment configuration files (`.env.development`, `.env.production`, etc.). All configuration is managed through a single `.env` file.

For different environments, create separate `.env` files and rename them appropriately:
- Development: `.env.development`
- Production: `.env.production`

Then load the appropriate file:
```bash
# Load development environment
cp .env.development .env
python form_automation.py

# Load production environment
cp .env.production .env
python form_automation.py
```
