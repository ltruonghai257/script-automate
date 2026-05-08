<!-- generated-by: gsd-doc-writer -->

# Architecture

## System Overview

Medinet Form Automation is a Playwright-based Python script that automates the filling of Medinet patient record forms from Excel data. The system reads patient information from an Excel file, normalizes the data, and fills web forms using browser automation while simulating human-like interactions to avoid detection.

## Component Diagram

```
Excel Data → load_and_normalize_excel() → Normalized Rows
                                                    ↓
                                           fill_form_from_excel()
                                                    ↓
                                           fill_field() (by type)
                                                    ↓
                                     ┌─────────────────────┐
                                     │  Playwright Browser  │
                                     │  (Medinet Web Form)  │
                                     └─────────────────────┘
                                                    ↓
                                           save_and_create_new()
                                                    ↓
                                     SubmissionLogger (CCCD tracking)
```

## Data Flow

1. **Excel Loading**: `load_and_normalize_excel()` reads data.xlsx using pandas with forced string dtype for Số CCCD and SĐT to preserve leading zeros
2. **Data Normalization**: Each row is converted to strings, dates formatted to dd/mm/yyyy, and leading zeros are auto-added if missing
3. **Nghề nghiệp Matching**: Vector similarity (TF-IDF) or fuzzy matching (thefuzz) maps Excel values to dropdown options with configurable thresholds
4. **Form Filling**: `fill_form_from_excel()` iterates through field mappings and calls `fill_field()` based on field type (textbox, date_combobox, radio, searchable_combobox)
5. **Save Operations**: `save_and_create_new()` clicks save button, waits for completion, then clicks "Thêm mới phiếu" for next record
6. **Duplicate Prevention**: SubmissionLogger tracks submitted CCCD numbers in `.session/submitted_cccd.txt` to skip already-processed rows

## Key Abstractions

- **HumanBehaviorSimulator**: Random delay simulation to mimic human behavior and avoid detection (`form_automation.py`)
- **SubmissionLogger**: Tracks submitted CCCD numbers to prevent duplicate submissions (`form_automation.py`)
- **FIELD_MAP**: Dictionary mapping Excel columns to form field configurations with Playwright selectors (`form_automation.py`)
- **NGHE_NGHIEP_OPTIONS**: List of valid Nghề nghiệp dropdown options from Medinet form (`form_automation.py`)
- **find_best_match_fuzzy()**: Fuzzy matching using thefuzz for Nghề nghiệp matching (`form_automation.py`)
- **find_best_match_vector()**: Vector similarity using TF-IDF for Nghề nghiệp matching (`form_automation.py`)

## Directory Structure Rationale

```
windsurf-project-2/
├── form_automation.py    # Main automation script
├── data.xlsx            # Patient data source
├── requirements.txt     # Python dependencies
├── .env                 # Environment configuration (credentials, settings)
├── .env.example         # Environment configuration template
├── .session/            # Session storage and submission logs
│   ├── medinet_session.json  # Playwright session state
│   └── submitted_cccd.txt    # Submitted CCCD tracking
├── .planning/           # GSD project planning artifacts
└── docs/               # Generated documentation
```

The project follows a simple structure with the main script at the root, configuration files for credentials and settings, and a `.session/` directory for persistent state (Playwright session and submission logs). The `.planning/` directory contains GSD workflow artifacts.
