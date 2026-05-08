---
wave: 1
depends_on: []
files_modified:
  - form_automation.py
autonomous: true
requirements_addressed: [DATA-01, DATA-02, DATA-03]
---

# Plan: Excel Data Loading and Normalization

## Goal
Load patient data from Excel file and normalize all cell values (dates, numbers, booleans, NaN) to strings or None for reliable form filling.

## Tasks

<task id="2.1">
<read_first>
- form_automation.py (lines 87-107: Excel loading section in main())
- .planning/phases/01-setup-and-auth/01-RESEARCH.md (Excel Data Normalization Pattern section)
- .planning/phases/01-setup-and-auth/01-CONTEXT.md (D-08, D-09, D-10: Excel data decisions)
</read_first>

<action>
Create a `load_and_normalize_excel()` function that loads the Excel file, prints discovered columns for user verification, and normalizes all cell values to strings or None.

**Add new function before main() (around line 86, before ensure_authenticated if it exists):**
```python
def load_and_normalize_excel(filepath):
    """Load Excel and normalize all values to strings/None."""
    df = pd.read_excel(filepath)
    
    # Print columns for user verification
    print(f"Discovered columns: {list(df.columns)}")
    print(f"Loaded {len(df)} rows from {filepath}")
    
    normalized_rows = []
    for index, row in df.iterrows():
        normalized = {}
        for col, value in row.items():
            if pd.isna(value):
                # NaN or empty cells → None
                normalized[col] = None
            elif isinstance(value, pd.Timestamp):
                # Dates → dd/mm/yyyy strings
                normalized[col] = value.strftime("%d/%m/%Y")
            elif isinstance(value, (int, float)):
                # Numbers → strings, strip .0 from whole numbers
                normalized[col] = str(int(value)) if value == int(value) else str(value)
            elif isinstance(value, bool):
                # Booleans → "True"/"False" strings
                normalized[col] = str(value)
            else:
                # Already string or other type
                normalized[col] = str(value)
        normalized_rows.append(normalized)
    
    return normalized_rows
```
</action>

<acceptance_criteria>
- `load_and_normalize_excel()` function exists
- Function takes filepath parameter and returns list of dicts
- Function calls `pd.read_excel(filepath)`
- Function prints discovered column names using `print(f"Discovered columns: {list(df.columns)}")`
- Function prints row count
- Function iterates through df.iterrows()
- For each cell: if `pd.isna(value)` → set to None
- For pd.Timestamp values → convert to string using `.strftime("%d/%m/%Y")`
- For int/float values → convert to string, strip `.0` suffix for whole numbers
- For bool values → convert to string "True" or "False"
- All other values → convert to string
- Function returns list of normalized dicts (one per row)
</acceptance_criteria>
</task>

<task id="2.2">
<read_first>
- form_automation.py (lines 100-107: current Excel loading in main())
- .planning/phases/01-setup-and-auth/01-CONTEXT.md (D-09: normalization requirements)
</read_first>

<action>
Replace the existing Excel loading code in main() with a call to `load_and_normalize_excel()`.

**In main() function, replace:**
```python
# Read Excel file
try:
    df = pd.read_excel(EXCEL_FILE)
    print(f"Loaded {len(df)} rows from {EXCEL_FILE}")
except Exception as e:
    print(f"Error reading Excel file: {e}")
    return
```

**With:**
```python
# Load and normalize Excel data
try:
    normalized_rows = load_and_normalize_excel(EXCEL_FILE)
except Exception as e:
    print(f"Error reading Excel file: {e}")
    return
```
</action>

<acceptance_criteria>
- main() calls `load_and_normalize_excel(EXCEL_FILE)` inside try block
- Result is stored in variable named `normalized_rows`
- Exception handling remains (catches and prints error, returns early)
- Old `df = pd.read_excel()` code is removed
</acceptance_criteria>
</task>

<task id="2.3">
<read_first>
- form_automation.py (lines 133-153: row iteration loop in main())
- .planning/phases/01-setup-and-auth/01-CONTEXT.md (D-09: None handling for empty cells)
</read_first>

<action>
Update the row iteration loop in main() to use normalized_rows instead of df.iterrows(), and update the fill_form_from_excel() function to handle None values correctly.

**In main() function, replace:**
```python
# Process each row from Excel
for index, row in df.iterrows():
    print(f"\nProcessing row {index + 1}/{len(df)}")
    
    # Fill the form
    await fill_form_from_excel(page, row, FORM_CONFIG)
    
    # ... rest of loop
```

**With:**
```python
# Process each row from Excel
for index, row in enumerate(normalized_rows):
    print(f"\nProcessing row {index + 1}/{len(normalized_rows)}")
    
    # Fill the form
    await fill_form_from_excel(page, row, FORM_CONFIG)
    
    # ... rest of loop
```

**Update fill_form_from_excel() function (around line 71):**

Replace:
```python
async def fill_form_from_excel(page, row, form_config):
    """
    Fill form fields based on Excel row data.
    
    Args:
        page: Playwright page object
        row: Dictionary containing form data from Excel
        form_config: Dictionary mapping Excel columns to CSS selectors
    """
    for excel_column, selector in form_config.items():
        if excel_column in row and pd.notna(row[excel_column]):
            value = str(row[excel_column])
            await HumanBehaviorSimulator.human_type(page, selector, value)
            print(f"Filled {excel_column}: {value}")
```

With:
```python
async def fill_form_from_excel(page, row, form_config):
    """
    Fill form fields based on Excel row data.
    
    Args:
        page: Playwright page object
        row: Dictionary containing normalized form data from Excel (values are str or None)
        form_config: Dictionary mapping Excel columns to CSS selectors
    """
    for excel_column, selector in form_config.items():
        if excel_column in row and row[excel_column] is not None:
            value = row[excel_column]  # Already a string from normalization
            await HumanBehaviorSimulator.human_type(page, selector, value)
            print(f"Filled {excel_column}: {value}")
```
</action>

<acceptance_criteria>
- main() iterates using `for index, row in enumerate(normalized_rows):`
- Loop uses `len(normalized_rows)` for progress display
- fill_form_from_excel() checks `row[excel_column] is not None` instead of `pd.notna()`
- fill_form_from_excel() does NOT call `str()` on value (already normalized to string)
- fill_form_from_excel() docstring updated to reflect normalized data (values are str or None)
- Old `df.iterrows()` code is removed
</acceptance_criteria>
</task>

<task id="2.4">
<read_first>
- form_automation.py (lines 88-99: FORM_CONFIG section)
- .planning/phases/01-setup-and-auth/01-CONTEXT.md (D-10: FIELD_MAP placement)
</read_first>

<action>
Rename FORM_CONFIG to FIELD_MAP and move it to the config constants section at the top of the file for consistency with project naming.

**Move FORM_CONFIG from main() function to config constants section (around line 20, after SESSION_FILE definition):**
```python
# Field mapping: Excel column names → CSS selectors
# TODO: Update selectors after inspecting actual Medinet form
FIELD_MAP = {
    "name": "#name-input",
    "email": "#email-input",
    "phone": "#phone-input",
    "message": "#message-textarea"
}
```

**Update all references:**
- In fill_form_from_excel() signature: change `form_config` parameter to `field_map`
- In main() function: change `FORM_CONFIG` to `FIELD_MAP` in the fill_form_from_excel() call
- Remove the old FORM_CONFIG definition from inside main()
</action>

<acceptance_criteria>
- FIELD_MAP constant exists in config section (around line 20, before any functions)
- FIELD_MAP is a dict mapping Excel column names to CSS selectors
- FIELD_MAP includes TODO comment about updating selectors
- fill_form_from_excel() parameter renamed from `form_config` to `field_map`
- main() passes `FIELD_MAP` to fill_form_from_excel()
- Old FORM_CONFIG definition inside main() is removed
</acceptance_criteria>
</task>

## Verification

### Manual Verification Steps
1. Create a test `data.xlsx` with columns: name, email, phone, date_of_birth
2. Include test data with:
   - A date value (e.g., 2024-01-15)
   - A number with .0 (e.g., 12345.0)
   - An empty cell (NaN)
   - A boolean value (True/False)
3. Run the script and verify printed output shows:
   - "Discovered columns: ['name', 'email', 'phone', 'date_of_birth']"
   - Date is formatted as "15/01/2024"
   - Number is "12345" (no .0)
   - Empty cell is skipped (not filled)
   - Boolean is "True" or "False"

### Automated Checks
```bash
# Check function exists
grep -q "def load_and_normalize_excel" form_automation.py && echo "✓ load_and_normalize_excel() exists" || echo "✗ Missing function"

# Check normalization logic
grep -q "pd.isna(value)" form_automation.py && echo "✓ NaN handling present" || echo "✗ Missing NaN check"
grep -q 'strftime("%d/%m/%Y")' form_automation.py && echo "✓ Date formatting present" || echo "✗ Missing date format"
grep -q "isinstance(value, pd.Timestamp)" form_automation.py && echo "✓ Timestamp check present" || echo "✗ Missing Timestamp check"

# Check main() uses normalized data
grep -q "normalized_rows = load_and_normalize_excel" form_automation.py && echo "✓ main() calls normalization" || echo "✗ Missing normalization call"
grep -q "enumerate(normalized_rows)" form_automation.py && echo "✓ Iterates normalized_rows" || echo "✗ Still using df.iterrows()"

# Check fill function updated
grep -q "is not None" form_automation.py && echo "✓ None check present" || echo "✗ Still using pd.notna()"

# Check FIELD_MAP exists
grep -q "FIELD_MAP = {" form_automation.py && echo "✓ FIELD_MAP defined" || echo "✗ Missing FIELD_MAP"
```

## Must-Haves (Goal-Backward Verification)

From phase goal: "Establish authenticated session on Medinet and load patient data from Excel"

- [ ] Excel file is loaded successfully
- [ ] All column names are printed for user verification
- [ ] Date values are converted to dd/mm/yyyy strings
- [ ] Number values are converted to strings with .0 stripped
- [ ] Boolean values are converted to "True"/"False" strings
- [ ] NaN/empty cells are converted to None
- [ ] None values are skipped during form filling (no error)
- [ ] All rows are accessible for iteration

## Dependencies

None — this plan can run in parallel with the credentials plan (wave 1).

## Notes

- The FIELD_MAP selectors are placeholders and MUST be updated after inspecting the actual Medinet patient form
- Date format dd/mm/yyyy is chosen based on Vietnamese locale conventions (common in Vietnam)
- The normalization happens once at load time, not per-field, for performance
- Phase 2 will handle the actual form filling logic using these normalized values
