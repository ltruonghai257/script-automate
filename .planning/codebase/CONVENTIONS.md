# Code Conventions

## Naming Conventions

### Variables and Functions
- **snake_case**: `excel_column`, `form_config`, `random_delay`
- **UPPER_CASE for constants**: `EXCEL_FILE`, `TARGET_URL`, `FORM_CONFIG`
- **PascalCase for classes**: `HumanBehaviorSimulator`

### File Naming
- **snake_case**: `form_automation.py`, `requirements.txt`

## Code Style

### Imports
- Standard library imports first: `asyncio`, `random`, `time`
- Third-party imports second: `pandas`, `playwright.async_api`
- Grouped logically with blank lines between groups

### Class Structure
- Docstring at class level
- Static methods with `@staticmethod` decorator
- Methods have docstrings
- No instance methods or attributes

### Function Documentation
- Docstrings for all functions and classes
- Triple-quoted strings
- Args documented where applicable
- No return type annotations

### Spacing and Formatting
- 4-space indentation
- Blank lines between functions (2 lines)
- Blank lines between class methods (1 line)
- Trailing whitespace present (line 143)

## Type System

- **No type hints**: No function signatures with type annotations
- **No mypy compatibility**: No static type checking
- **Runtime typing**: Uses `pd.notna()` for type checks

## Error Handling

- **Try-except blocks**: Used for Excel reading and automation
- **Print-based logging**: No logging framework
- **Generic exceptions**: Catches `Exception` broadly
- **No custom exceptions**: No defined exception classes

## Async Patterns

- **async/await**: Consistent use for Playwright operations
- **asyncio.run()**: Entry point for async execution
- **No async generators**: No async iteration patterns

## Comments

- **Docstrings present**: For classes and functions
- **No inline comments**: Minimal inline explanations
- **No TODO markers**: No future work markers

## Constants Configuration

- **Hardcoded in main()**: Constants defined at function scope
- **No external config**: No .env or config files
- **No config validation**: No checks for missing config
