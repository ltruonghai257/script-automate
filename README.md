<!-- generated-by: gsd-doc-writer -->

# Medinet Form Automation

Automate filling Medinet patient record forms from Excel data using Playwright.

## Installation

```bash
pip install -r requirements.txt
playwright install chromium
```

## Quick Start

1. Configure credentials in `.env` (copy from `.env.example`)
2. Place patient data in `data.xlsx`
3. Run the automation:

```bash
python form_automation.py
```

## Usage Examples

```bash
# Standard run with vector similarity matching
python form_automation.py

# Use fuzzy matching instead of vector similarity
MATCHING_MODE=fuzzy python form_automation.py

# Adjust matching thresholds
VECTOR_THRESHOLD=0.2 python form_automation.py
```

## Features

- Preserves leading zeros in Số CCCD and SĐT fields
- Nghề nghiệp matching with fuzzy or vector similarity modes
- Configurable matching thresholds
- Duplicate submission prevention via CCCD logging
- Radio button verification with retry logic
- Human-like interaction delays

## Configuration

See `.env.example` for available configuration options:
- `MATCHING_MODE`: "fuzzy" or "vector" (default: vector)
- `FUZZY_THRESHOLD`: 0-100 (default: 70)
- `VECTOR_THRESHOLD`: 0.0-1.0 (default: 0.3)

## License

See LICENSE file for details.
