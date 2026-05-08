<!-- generated-by: gsd-doc-writer -->

# Getting Started

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Chromium browser (installed via Playwright)

## Installation Steps

1. Clone the repository:
```bash
git clone <repository-url>
cd windsurf-project-2
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install Playwright browser:
```bash
playwright install chromium
```

5. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your Medinet credentials
```

## First Run

Run the automation script:
```bash
python form_automation.py
```

This will:
- Load patient data from `data.xlsx`
- Log in to Medinet (or use saved session)
- Navigate to the BDC form
- Fill each patient record and save
- Track submitted CCCD numbers to prevent duplicates

## Common Setup Issues

**Playwright browser not found:**
- Ensure you ran `playwright install chromium` after installing dependencies
- Run `playwright install` to install all browsers if needed

**Login fails with invalid credentials:**
- Verify `MEDINET_USERNAME` and `MEDINET_PASSWORD` in `.env` are correct
- Check for extra whitespace in credentials

**Excel file not found:**
- Ensure `data.xlsx` exists in the project root
- Or set `EXCEL_FILE` in `.env` to the correct path

**Leading zeros lost in Số CCCD or SĐT:**
- The script forces string dtype and auto-adds leading zeros
- Check that Excel cells are formatted as text, not numbers

## Next Steps

- See [DEVELOPMENT.md](DEVELOPMENT.md) for local development setup
- See [TESTING.md](TESTING.md) for testing guidelines
- See [CONFIGURATION.md](CONFIGURATION.md) for all configuration options
