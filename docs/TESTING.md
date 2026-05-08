<!-- generated-by: gsd-doc-writer -->

# Testing

## Test Framework and Setup

No test framework is currently configured for this project. Tests should be added to ensure reliability of the automation script.

## Running Tests

No test commands are configured. Add a test suite to verify:
- Excel data loading and normalization
- Nghề nghiệp matching (both fuzzy and vector modes)
- Form field filling logic
- Duplicate submission prevention

## Writing New Tests

No test framework is set up. Consider adding:
- Unit tests for `load_and_normalize_excel()` function
- Unit tests for Nghề nghiệp matching functions
- Integration tests for form filling workflow
- E2E tests with Playwright for actual form submission

## Coverage Requirements

No coverage thresholds are configured.

## CI Integration

No CI/CD pipeline is configured. Consider adding GitHub Actions to:
- Run tests on push/PR
- Validate Excel file format
- Check environment variable configuration
