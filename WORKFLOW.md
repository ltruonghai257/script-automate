# Form Automation Workflow

```mermaid
flowchart TD
    Start([Start]) --> Init[Load Environment Variables]
    Init --> ParseArgs[Parse Command-Line Arguments<br/>--dry-run, --rerun-failed]
    ParseArgs --> LoadSession{Session File Exists?}
    LoadSession -->|Yes| UseSession[Load Session State]
    LoadSession -->|No| NoSession[No Session]
    UseSession --> CheckMode{Dry Run Mode?}
    NoSession --> CheckMode
    
    CheckMode -->|Yes| DryRun[Skip Excel Load<br/>Navigate & List Fields]
    CheckMode -->|No| LoadExcel[Load & Normalize Excel Data]
    
    LoadExcel --> CheckRerun{Rerun Failed Mode?}
    CheckRerun -->|Yes| LoadFailed[Load Failed Records<br/>Filter Excel Rows]
    CheckRerun -->|No| CheckResume[Load Progress State]
    
    LoadFailed --> CheckResume
    DryRun --> LaunchBrowser[Launch Playwright Browser]
    CheckResume --> ResumeAvailable{Resume Available?}
    ResumeAvailable -->|Yes| AskUser[Ask User to Resume]
    ResumeAvailable -->|No| LaunchBrowser
    
    AskUser -->|Yes| SetStartIndex[Set Start Index]
    AskUser -->|No| LaunchBrowser
    SetStartIndex --> LaunchBrowser
    
    LaunchBrowser --> CreateContext[Create Browser Context<br/>with Storage State]
    CreateContext --> NewPage[Create New Page]
    NewPage --> AuthCheck{Session Valid?}
    
    AuthCheck -->|No| Login[Perform Login<br/>Save Session]
    AuthCheck -->|Yes| SkipLogin[Skip Login]
    Login --> NavigateForm[Navigate to BDC Form]
    SkipLogin --> NavigateForm
    
    NavigateForm --> DryRunCheck{Dry Run?}
    DryRunCheck -->|Yes| DiscoverFields[List Form Fields<br/>Exit]
    DryRunCheck -->|No| LoadSubmitted[Load Submitted CCCD Log]
    
    DiscoverFields --> End([End])
    LoadSubmitted --> ProcessLoop[Process Excel Rows Loop]
    
    ProcessLoop --> RowCheck{More Rows?}
    RowCheck -->|No| Summary[Print Summary<br/>Close Browser]
    RowCheck -->|Yes| GetRow[Get Next Row]
    
    GetRow --> AlreadySubmitted{CCCD Already<br/>Submitted?}
    AlreadySubmitted -->|Yes| SkipRow[Skip Row<br/>Increment Index]
    AlreadySubmitted -->|No| PrintProgress[Print Progress]
    
    SkipRow --> RowCheck
    PrintProgress --> FillForm[Fill Form Fields<br/>from Excel Row]
    
    FillForm --> IsLastRow{Is Last Row?}
    IsLastRow -->|No| SaveAndNew[Save & Create New Form]
    IsLastRow -->|Yes| SaveOnly[Save Only]
    
    SaveAndNew --> CheckValidation{Validation<br/>Errors?}
    SaveOnly --> CheckValidation
    
    CheckValidation -->|Yes| HandleValidationError[Capture Screenshot<br/>Log Error<br/>Clear Form<br/>Continue]
    CheckValidation -->|No| LogSuccess[Log CCCD Submitted<br/>Save Progress<br/>Remove from Failed]
    
    HandleValidationError --> IncrementIndex[Increment Index]
    LogSuccess --> IncrementIndex
    
    IncrementIndex --> RowCheck
    
    Summary --> End
    
    %% Error Handling
    FillForm -.-> AuthError{Auth Error?}
    SaveAndNew -.-> AuthError
    SaveOnly -.-> AuthError
    
    AuthError -->|Yes| ReauthCount{Retry Count < 5?}
    AuthError -->|No| OtherError{Other Error?}
    
    ReauthCount -->|Yes| Reauth[Re-authenticate<br/>Navigate to Form<br/>Retry Same Row]
    ReauthCount -->|No| TerminalError[Terminal Error<br/>Stop]
    
    Reauth --> FillForm
    TerminalError --> End
    
    OtherError -->|Yes| CaptureScreenshot[Capture Screenshot<br/>Log Failure<br/>Attempt Recovery]
    OtherError -->|No| IncrementIndex
    
    CaptureScreenshot --> NavigateRecovery[Navigate to Form]
    NavigateRecovery --> IncrementIndex

    %% Styling
    classDef startend fill:#e1f5ff,stroke:#01579b,stroke-width:2px
    classDef process fill:#f5f5f5,stroke:#333,stroke-width:2px
    classDef decision fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    classDef error fill:#ffebee,stroke:#c62828,stroke-width:2px
    classDef success fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    
    class Start,End startend
    class Init,ParseArgs,UseSession,NoSession,LoadExcel,LoadFailed,CheckResume,SetStartIndex,LaunchBrowser,CreateContext,NewPage,Login,SkipLogin,NavigateForm,LoadSubmitted,ProcessLoop,GetRow,PrintProgress,FillForm,SaveAndNew,SaveOnly,LogSuccess,IncrementIndex,Summary,DiscoverFields,LoadSubmitted process
    class LoadSession,CheckMode,CheckRerun,CheckResume,AuthCheck,DryRunCheck,RowCheck,AlreadySubmitted,IsLastRow,CheckValidation,AuthError,ReauthCount,OtherError decision
    class HandleValidationError,CaptureScreenshot,TerminalError,Reauth,NavigateRecovery error
    class DryRun,SkipRow,LogSuccess success
```

## Workflow Description

### 1. Initialization Phase
- Load environment variables from `.env` file
- Parse command-line arguments (`--dry-run`, `--rerun-failed`)
- Load existing session state if available
- Load and normalize Excel data (skip in dry-run mode)

### 2. Progress Management
- Load progress state from `.session/progress.json`
- Prompt user to resume from last successful index if available
- Filter Excel rows to only include failed CCCDs if `--rerun-failed` mode

### 3. Browser Setup
- Launch Playwright browser (non-headless with anti-detection flags)
- Create browser context with storage state (preserves login session)
- Create new page with custom viewport and user agent

### 4. Authentication
- Navigate to login URL to test session validity
- If on login page (session expired), perform login with credentials
- Save authenticated session state to file

### 5. Navigation
- Click "KHÁM SỨC KHỎE ĐỊNH KỲ" menu item
- Click "Danh Sách Khám Sức Khỏe Định Kỳ" link
- Click "Nhập phiếu" dropdown
- Click "Khám sức khỏe định kỳ" option

### 6. Dry Run Mode (Optional)
- If `--dry-run` flag set, list all visible form fields
- Exit without filling any forms

### 7. Main Processing Loop
For each Excel row:
1. Check if CCCD already submitted (skip duplicates)
2. Fill form fields from Excel data:
   - Set "Có CCCD không?" to "Có"
   - Fill textbox fields (CCCD, name, phone, address, workplace)
   - Fill date comboboxes (exam date, birth date, work start date)
   - Select radio button (gender)
   - Select searchable combobox options (ward, occupation)
3. Save record:
   - For non-last rows: Save & Create New Form
   - For last row: Save only
4. Handle validation errors:
   - Capture screenshot
   - Log error to validation_errors.json
   - Clear form for next row
5. Log successful submissions:
   - Add CCCD to submitted log
   - Save progress index
   - Remove from failed records if rerunning

### 8. Error Handling
- **Authentication Errors**: Re-authenticate and retry same row (max 5 retries)
- **Validation Errors**: Log error, capture screenshot, continue to next row
- **Transient Errors**: Retry with exponential backoff (max 3 retries)
- **Terminal Errors**: Stop automation (browser closed, target closed)

### 9. Cleanup
- Print summary statistics (success, skipped, validation failed)
- Close browser
- Exit

## Key Components

### Classes
- **SubmissionLogger**: Track submitted CCCD numbers to prevent duplicates
- **ProgressTracker**: Track progress for resume capability
- **ValidationErrorLogger**: Log validation errors with row data for rerun
- **HumanBehaviorSimulator**: Add random delays and human-like interactions

### Helper Functions
- `load_and_normalize_excel()`: Load Excel with type normalization and fuzzy matching
- `ensure_authenticated()`: Check and perform login if needed
- `navigate_to_bdc_form()`: Navigate through menu hierarchy
- `fill_form_from_excel()`: Fill all mapped form fields
- `save_and_create_new()`: Save record and open blank form
- `check_validation_errors()`: Check for form validation errors
- `execute_with_retry()`: Execute action with retry logic
- `capture_failure_screenshot()`: Capture screenshot on failure

### Configuration
- Excel columns mapped to form field types
- Nghề nghiệp dropdown options with fuzzy/vector matching
- Environment variables for credentials and file paths
- Retry thresholds and delays
