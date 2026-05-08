# Pitfalls Research — Form Automation

## Critical Pitfalls

### Bot Detection
- **Warning**: Consistent timing patterns, perfect mouse movements, missing human "mistakes"
- **Prevention**: Randomize delays, add occasional typos+corrections, vary click positions
- **Phase**: Phase 1 (core automation)

### Session Expiration
- **Warning**: Auth tokens expire mid-batch, causing silent failures
- **Prevention**: Check for login page redirect before each row, re-login if needed
- **Phase**: Phase 1

### Selector Fragility
- **Warning**: CSS selectors break when site updates, causing all rows to fail
- **Prevention**: Use multiple fallback selectors (text, role, label, test-id), log which selector matched
- **Phase**: Phase 1

### Silent Validation Failures
- **Warning**: Form submits but server rejects data without clear error
- **Prevention**: Check for success indicators (redirect, toast message, new record ID) after each submit
- **Phase**: Phase 2 (error handling)

### Data Encoding Issues
- **Warning**: Vietnamese characters (accents, đ, ư, ơ) may corrupt in Excel or form
- **Prevention**: Ensure UTF-8 encoding throughout pipeline, test with Vietnamese sample data
- **Phase**: Phase 1

### No Resume Capability
- **Warning**: Crash at row 50/100 means restarting from row 1
- **Prevention**: Write progress to file after each successful row, skip completed rows on restart
- **Phase**: Phase 2
