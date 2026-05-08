# Architecture Research — Form Automation

## System Structure

### Component Boundaries
```
main()
  ├── Config (.env + form_config dict)
  ├── Auth handler (login → storage_state)
  ├── Excel loader (Pandas read_excel)
  ├── Form filler (per-field-type dispatch)
  │   ├── Text fields → locator.fill()
  │   ├── Dropdowns → locator.select_option()
  │   └── Checkboxes → locator.check()
  ├── Human simulator (delays, typing cadence)
  └── Error handler (retry, screenshot, log)
```

### Data Flow
1. Load Excel → DataFrame
2. Check auth → login if needed → save state
3. For each row: navigate to form → fill fields → submit → wait → create next
4. Log progress after each row

### Suggested Build Order
1. Auth module (login + session persistence)
2. Form navigation (reach the patient record form)
3. Field mapping (Excel columns → form selectors)
4. Fill + submit loop
5. Error handling + retry
6. Progress tracking + checkpointing
