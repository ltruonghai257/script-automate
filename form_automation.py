"""
Playwright script to read from Excel and fill forms with human-like behavior.
"""

import asyncio
import random
import os
import getpass
import re
import argparse
import json
import tempfile
from pathlib import Path
from playwright.async_api import async_playwright
from dotenv import load_dotenv
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from thefuzz import fuzz

# Load environment variables
load_dotenv()

# Configuration constants
LOGIN_URL = "https://quanlyskcd.medinet.org.vn/account/login"
SESSION_FILE = ".session/medinet_session.json"
EXCEL_FILE = os.getenv("EXCEL_FILE", "data.xlsx")
BDC_FORM_URL = "https://quanlyskcd.medinet.org.vn/nav_group/kskdk_thongtinkham/app/main/dynamicform/viewer/KSKDK_TTHC"
SUBMITTED_LOG_FILE = ".session/submitted_cccd.txt"
VALIDATION_ERROR_LOG_FILE = ".session/validation_errors.json"

# Field mapping: Excel column names → form field config
# Selectors use Playwright role-based nth-index (confirmed from live DOM)
FIELD_MAP = {
    "Ngày khám": {"type": "date_combobox", "nth_combobox": 0},
    "Số CCCD": {"type": "textbox", "nth_textbox": 1},
    "Họ và tên": {"type": "textbox", "nth_textbox": 2},
    "Ngày sinh": {"type": "date_combobox", "nth_combobox": 1},
    "Giới tính": {"type": "radio"},
    "SĐT": {"type": "textbox", "nth_textbox": 3},
    "Chỗ ở hiện tại ở TP.HCM": {"type": "textbox", "nth_textbox": 4},
    "Xã/ Phường": {"type": "searchable_combobox", "nth_combobox": 2},
    "Nghề nghiệp": {"type": "searchable_combobox", "nth_combobox": 3},
    "Nơi công tác, học tập": {"type": "textbox", "nth_textbox": 5},
    "Thời gian bắt đầu làm việc/ học tập": {"type": "date_combobox", "nth_combobox": 4},
}

def get_credentials():
    """Get credentials from .env or prompt user."""
    username = os.getenv("MEDINET_USERNAME")
    if not username:
        username = input("Medinet username: ")
    
    password = os.getenv("MEDINET_PASSWORD")
    if not password:
        password = getpass.getpass("Medinet password: ")
    
    return username, password


def load_and_normalize_excel(filepath):
    """Load Excel and normalize all values to strings/None."""
    # Force string type for columns that need leading zeros preserved
    dtype_dict = {
        "Số CCCD": str,
        "SĐT": str
    }
    df = pd.read_excel(filepath, dtype=dtype_dict)

    # Print columns for user verification
    print(f"Discovered columns: {list(df.columns)}")
    print(f"Loaded {len(df)} rows from {filepath}")

    # Nghề nghiệp dropdown options (from actual Medinet form)
    NGHE_NGHIEP_OPTIONS = [
        "Sinh viên", "Học sinh", "Nhà phát triển phần mềm", "Nhà lập trình các ứng dụng",
        "Nhà phát triển web và truyền thông đa phương tiện", "Kỹ sư công nghệ thông tin",
        "Kỹ sư phần mềm", "Nhà phân tích/thiết kế hệ thống", "Giảng viên đại học và cao học",
        "Giảng viên cao đẳng", "Giáo viên trung học phổ thông (cấp III)",
        "Giáo viên trung học cơ sở (cấp II)", "Giáo viên tiểu học (cấp I)",
        "Bác sỹ đa khoa", "Y tá/Điều dưỡng (cao cấp)", "Dược sỹ sản xuất thuốc",
        "Kế toán (trừ kế toán thuế)", "Kiểm toán", "Kế toán thuế",
        "Nhà phân tích tài chính", "Kỹ sư xây dựng", "Kỹ sư cơ học, cơ khí",
        "Kỹ sư điện", "Kỹ sư điện tử", "Kiến trúc sư xây dựng",
        "Thợ xây dựng", "Thợ điện", "Thợ cơ khí", "Lái xe taxi",
        "Lái xe buýt", "Lái xe tải hạng nhẹ", "Lái xe tải hạng nặng",
        "Công nhân", "Nông dân", "Thợ may", "Thợ hàn",
        "Nhà quản lý", "Chuyên viên", "Kế toán", "Nhân viên văn phòng",
        "Lao động tự do", "Hưu trí", "Nội trợ"
    ]

    def find_best_match_fuzzy(value, options, threshold):
        """Find best match using fuzzy matching (thefuzz)."""
        if not value:
            return value
        
        # First try exact case-insensitive match
        value_lower = value.lower()
        for option in options:
            if option.lower() == value_lower:
                return option
        
        # Use fuzzy matching
        best_match = None
        best_score = 0
        
        for option in options:
            score = fuzz.ratio(value.lower(), option.lower())
            if score > best_score and score >= threshold:
                best_score = score
                best_match = option
        
        if best_match:
            return best_match
        return value  # Return original if no good match found

    def find_best_match_vector(value, options, vectorizer, threshold):
        """Find best match using TF-IDF vector similarity."""
        if not value:
            return value
        
        # First try exact case-insensitive match
        value_lower = value.lower()
        for option in options:
            if option.lower() == value_lower:
                return option
        
        # Use TF-IDF vector similarity
        try:
            # Fit vectorizer on all texts
            all_texts = [value] + options
            tfidf_matrix = vectorizer.fit_transform(all_texts)
            
            # Get similarity scores
            similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])[0]
            
            # Find best match
            best_idx = similarities.argmax()
            best_score = similarities[best_idx]
            
            # Use threshold
            if best_score >= threshold:
                return options[best_idx]
        except Exception as e:
            print(f"  Vector similarity error: {e}")
        
        return value  # Return original if no good match found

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
        
        # Add leading zero to Số CCCD and SĐT if missing
        if "Số CCCD" in normalized and normalized["Số CCCD"] and not normalized["Số CCCD"].startswith("0"):
            normalized["Số CCCD"] = "0" + normalized["Số CCCD"]
        if "SĐT" in normalized and normalized["SĐT"] and not normalized["SĐT"].startswith("0"):
            normalized["SĐT"] = "0" + normalized["SĐT"]
        
        # Map Nghề nghiệp to exact dropdown value using selected matching mode
        if "Nghề nghiệp" in normalized and normalized["Nghề nghiệp"]:
            original = normalized["Nghề nghiệp"]
            matching_mode = os.getenv("MATCHING_MODE", "vector").lower()  # Default to vector
            
            if matching_mode == "fuzzy":
                threshold = float(os.getenv("FUZZY_THRESHOLD", "70"))
                matched = find_best_match_fuzzy(original, NGHE_NGHIEP_OPTIONS, threshold)
            else:  # vector
                threshold = float(os.getenv("VECTOR_THRESHOLD", "0.3"))
                vectorizer = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 3))
                matched = find_best_match_vector(original, NGHE_NGHIEP_OPTIONS, vectorizer, threshold)
            
            if matched != original:
                print(f"  Mapping Nghề nghiệp ({matching_mode}): '{original}' → '{matched}'")
            normalized["Nghề nghiệp"] = matched
        
        normalized_rows.append(normalized)

    return normalized_rows


class SubmissionLogger:
    """Track submitted rows to prevent duplicate submissions."""
    
    @staticmethod
    def load_submitted_cccds():
        """Load list of submitted CCCD numbers from log file."""
        try:
            if os.path.exists(SUBMITTED_LOG_FILE):
                with open(SUBMITTED_LOG_FILE, 'r', encoding='utf-8') as f:
                    submitted = set(line.strip() for line in f if line.strip())
                print(f"Loaded {len(submitted)} previously submitted CCCD numbers")
                return submitted
        except Exception as e:
            print(f"Warning: Could not load submitted log: {e}")
        return set()
    
    @staticmethod
    def is_submitted(cccd, submitted_cccds):
        """Check if a CCCD has already been submitted."""
        return cccd in submitted_cccds
    
    @staticmethod
    def add_submitted(cccd):
        """Add a CCCD to the submitted log file."""
        try:
            Path(".session").mkdir(exist_ok=True)
            with open(SUBMITTED_LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(f"{cccd}\n")
            print(f"  Logged submitted CCCD: {cccd}")
        except Exception as e:
            print(f"  Warning: Could not log submitted CCCD: {e}")


class ProgressTracker:
    """Track progress of the automation run to allow resuming."""
    
    PROGRESS_FILE = ".session/progress.json"
    
    @staticmethod
    def load_state():
        """Load progress state from JSON file."""
        try:
            if os.path.exists(ProgressTracker.PROGRESS_FILE):
                with open(ProgressTracker.PROGRESS_FILE, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                    if isinstance(state, dict) and "last_successful_index" in state:
                        return state
        except Exception as e:
            print(f"Warning: Could not load progress state: {e}")
        
        return {"last_successful_index": -1, "failures": []}
    
    @staticmethod
    def save_successful_index(index):
        """Update last successful index in progress state."""
        state = ProgressTracker.load_state()
        state["last_successful_index"] = index
        ProgressTracker.save_state_atomic(state)
    
    @staticmethod
    def log_failure(index, patient_name, error, status="Error", screenshot_path=None):
        """Log a failure entry to progress state."""
        state = ProgressTracker.load_state()
        
        failure_entry = {
            "index": index,
            "patient_name": patient_name,
            "error": str(error),
            "status": status,
            "timestamp": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
            "screenshot_path": screenshot_path
        }
        
        state["failures"].append(failure_entry)
        ProgressTracker.save_state_atomic(state)
        print(f"  Logged {status} for row {index}: {patient_name}")
    
    @staticmethod
    def save_state_atomic(data):
        """Save state to JSON file atomically to prevent corruption."""
        try:
            Path(".session").mkdir(exist_ok=True)
            
            # Write to a temporary file in the same directory
            session_dir = os.path.dirname(ProgressTracker.PROGRESS_FILE)
            with tempfile.NamedTemporaryFile('w', dir=session_dir, delete=False, encoding='utf-8') as tf:
                json.dump(data, tf, ensure_ascii=False, indent=2)
                tempname = tf.name
            
            # Atomically replace the old file with the new one
            os.replace(tempname, ProgressTracker.PROGRESS_FILE)
        except Exception as e:
            print(f"  Warning: Could not save progress state: {e}")


class ValidationErrorLogger:
    """Track validation errors for failed submissions in JSON format."""
    
    @staticmethod
    def log_validation_error(cccd, row_num, errors, row_data=None):
        """
        Log validation errors for a failed submission.
        
        Args:
            cccd: The CCCD number
            row_num: The row number in the Excel file
            errors: List of validation error messages
            row_data: Optional dictionary of the row data for rerun
        """
        try:
            Path(".session").mkdir(exist_ok=True)
            
            # Load existing errors
            failed_records = []
            if os.path.exists(VALIDATION_ERROR_LOG_FILE):
                try:
                    with open(VALIDATION_ERROR_LOG_FILE, 'r', encoding='utf-8') as f:
                        failed_records = json.load(f)
                except:
                    failed_records = []
            
            # Create error record
            error_record = {
                "cccd": cccd,
                "row_num": row_num,
                "errors": errors,
                "timestamp": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
                "row_data": row_data
            }
            
            # Check if this CCCD already exists, update if so
            existing_idx = None
            for i, record in enumerate(failed_records):
                if record.get("cccd") == cccd:
                    existing_idx = i
                    break
            
            if existing_idx is not None:
                failed_records[existing_idx] = error_record
            else:
                failed_records.append(error_record)
            
            # Save to JSON
            with open(VALIDATION_ERROR_LOG_FILE, 'w', encoding='utf-8') as f:
                json.dump(failed_records, f, ensure_ascii=False, indent=2)
            
            print(f"  Logged validation error for CCCD: {cccd}")
        except Exception as e:
            print(f"  Warning: Could not log validation error: {e}")
    
    @staticmethod
    def load_failed_records():
        """Load failed records from JSON file."""
        try:
            if os.path.exists(VALIDATION_ERROR_LOG_FILE):
                with open(VALIDATION_ERROR_LOG_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load failed records: {e}")
        return []
    
    @staticmethod
    def remove_failed_record(cccd):
        """Remove a record from failed list after successful rerun."""
        try:
            failed_records = ValidationErrorLogger.load_failed_records()
            failed_records = [r for r in failed_records if r.get("cccd") != cccd]
            
            with open(VALIDATION_ERROR_LOG_FILE, 'w', encoding='utf-8') as f:
                json.dump(failed_records, f, ensure_ascii=False, indent=2)
            
            print(f"  Removed CCCD {cccd} from failed records")
        except Exception as e:
            print(f"  Warning: Could not remove failed record: {e}")


def is_retryable(error):
    """Check if the error is transient and should be retried."""
    from playwright.async_api import TimeoutError as PlaywrightTimeoutError
    if isinstance(error, (PlaywrightTimeoutError, asyncio.TimeoutError)):
        return True
    msg = str(error).lower()
    retryable_codes = ["net::err_connection_reset", "net::err_name_not_resolved", "net::err_timed_out", "target closed"]
    return any(code in msg for code in retryable_codes)


async def execute_with_retry(action, max_retries=3):
    """Execute an async action with exponential backoff retries."""
    for attempt in range(max_retries):
        try:
            return await action()
        except Exception as e:
            if is_retryable(e) and attempt < max_retries - 1:
                delay = 2 ** (attempt + 1)
                print(f"  Transient error: {e}. Retrying in {delay}s... (Attempt {attempt+1}/{max_retries})")
                await asyncio.sleep(delay)
            else:
                raise e


async def capture_failure_screenshot(page, index):
    """Capture a screenshot of the current page on failure."""
    timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
    screenshot_path = f".session/failures/fail_row_{index}_{timestamp}.png"
    Path(".session/failures").mkdir(parents=True, exist_ok=True)
    await page.screenshot(path=screenshot_path)
    return screenshot_path


async def check_validation_errors(page):
    """
    Check for validation errors in the DOM after save attempt.
    
    Returns:
        tuple: (has_errors: bool, error_messages: list)
    """
    try:
        # Look for dx-validation-summary element
        validation_summary = await page.query_selector('dx-validation-summary')
        
        if validation_summary:
            # Check if it's visible (has error items)
            error_items = await validation_summary.query_selector_all('.dx-validationsummary-item-content')
            
            if error_items:
                errors = []
                for item in error_items:
                    text = await item.text_content()
                    if text and text.strip():
                        errors.append(text.strip())
                
                if errors:
                    return True, errors
    except Exception as e:
        print(f"  Warning: Error checking validation: {e}")
    
    return False, []


class HumanBehaviorSimulator:
    """Simulate human-like behavior to avoid detection."""
    
    @staticmethod
    async def random_delay(min_ms=500, max_ms=2000):
        """Add random delay between actions."""
        delay = random.uniform(min_ms, max_ms) / 1000
        await asyncio.sleep(delay)
    
    @staticmethod
    async def human_type(page, selector, text, min_delay=50, max_delay=200):
        """Type text with human-like typing speed and random variations."""
        await page.click(selector)
        await HumanBehaviorSimulator.random_delay(200, 500)
        
        for char in text:
            await page.keyboard.type(char)
            delay = random.uniform(min_delay, max_delay) / 1000
            await asyncio.sleep(delay)
            
            if random.random() < 0.05:
                await asyncio.sleep(random.uniform(0.3, 0.8))
        
        await HumanBehaviorSimulator.random_delay(300, 800)
    
    @staticmethod
    async def human_click(page, selector):
        """Click with random mouse movement simulation."""
        await HumanBehaviorSimulator.random_delay(300, 1000)
        
        element = await page.query_selector(selector)
        if element:
            box = await element.bounding_box()
            if box:
                x = box['x'] + box['width'] * random.uniform(0.3, 0.7)
                y = box['y'] + box['height'] * random.uniform(0.3, 0.7)
                await page.mouse.move(x, y, steps=random.randint(5, 15))
                await asyncio.sleep(random.uniform(0.1, 0.3))
        
        await page.click(selector)
        await HumanBehaviorSimulator.random_delay(200, 600)
    
    @staticmethod
    async def random_scroll(page):
        """Simulate random scrolling behavior."""
        scroll_amount = random.randint(100, 500)
        await page.evaluate(f"window.scrollBy(0, {scroll_amount})")
        await HumanBehaviorSimulator.random_delay(500, 1500)
    
    @staticmethod
    async def random_mouse_movement(page):
        """Add subtle random mouse movements."""
        viewport = page.viewport_size
        x = random.randint(0, viewport['width'])
        y = random.randint(0, viewport['height'])
        await page.mouse.move(x, y, steps=random.randint(10, 30))
        await HumanBehaviorSimulator.random_delay(100, 300)


async def ensure_authenticated(context, page):
    """Ensure session is authenticated, login if needed."""
    # Create session directory
    Path(".session").mkdir(exist_ok=True)

    # Navigate to a protected page to test session
    # Using login URL as test - if we're not redirected, session is valid
    await page.goto(LOGIN_URL)
    await page.wait_for_load_state("networkidle")

    # Check if we're on the login page (session expired/absent)
    if "/account/login" in page.url:
        print("Session expired or absent, logging in...")

        # Get credentials
        username, password = get_credentials()

        # Perform login
        await page.fill('#mat-input-0', username)
        await page.fill('#mat-input-1', password)
        await page.click('button[type="submit"]')

        # Wait for post-login navigation (any URL that's not the login page)
        await page.wait_for_load_state("networkidle")
        await asyncio.sleep(1)  # Brief pause for redirect to complete
        
        # Verify we're no longer on login page
        if "/account/login" in page.url:
            raise Exception("Login failed - still on login page after submission")

        # Save authenticated state
        await context.storage_state(path=SESSION_FILE)
        print("Login successful, session saved")
    else:
        print("Session valid, skipping login")


async def navigate_to_bdc_form(page):
    """Navigate from post-login state to the BDC form."""
    # Step 1: Click "KHÁM SỨC KHỎE ĐỊNH KỲ" on navbar
    await page.get_by_role("menuitem", name="KHÁM SỨC KHỎE ĐỊNH KỲ").click()
    await page.wait_for_load_state("networkidle")
    await HumanBehaviorSimulator.random_delay(500, 1000)

    # Step 2: Click "Danh Sách Khám Sức Khỏe Định Kỳ" link
    await page.get_by_role("link", name="Danh Sách Khám Sức Khỏe Định Kỳ").click()
    await page.wait_for_load_state("networkidle")
    await HumanBehaviorSimulator.random_delay(500, 1000)

    # Step 3: Click "Nhập phiếu" dropdown button
    await page.get_by_role("button", name="Nhập phiếu").click()
    await HumanBehaviorSimulator.random_delay(300, 600)

    # Step 4: Click "Khám sức khỏe định kỳ" in dropdown (use nth(1) to select second match)
    await page.get_by_role("link", name="Khám sức khỏe định kỳ").nth(1).click()
    await page.wait_for_load_state("networkidle")
    await HumanBehaviorSimulator.random_delay(500, 1500)

    print("Navigated to BDC form")


async def fill_field(page, field_name, field_config, value):
    """Fill a single form field based on its type."""
    ftype = field_config["type"]

    if ftype == "textbox":
        el = page.get_by_role("textbox").nth(field_config["nth_textbox"])
        await el.fill(value)
        await HumanBehaviorSimulator.random_delay(200, 500)
    elif ftype == "date_combobox":
        el = page.get_by_role("combobox").nth(field_config["nth_combobox"])
        await el.fill(value)
        await HumanBehaviorSimulator.random_delay(200, 500)
    elif ftype == "radio":
        radio = page.get_by_role("radio", name=value)
        await radio.click()
        await HumanBehaviorSimulator.random_delay(300, 600)
        
        # Verify the radio button is checked
        if await radio.is_checked():
            print(f"  Verified {field_name}: {value}")
        else:
            print(f"  WARNING: Radio button for {field_name}={value} not checked after click, retrying...")
            # Retry once
            await radio.click()
            await HumanBehaviorSimulator.random_delay(300, 600)
            if await radio.is_checked():
                print(f"  Verified {field_name}: {value} (after retry)")
            else:
                print(f"  ERROR: Radio button for {field_name}={value} still not checked after retry")
    elif ftype == "searchable_combobox":
        el = page.get_by_role("combobox").nth(field_config["nth_combobox"])
        await el.fill(value)
        await asyncio.sleep(0.5)  # Wait for dropdown to filter
        option = page.get_by_role("option").filter(has_text=value).first
        if await option.count() > 0:
            await option.click()
            await HumanBehaviorSimulator.random_delay(200, 500)
        else:
            # No exact match, select first available option
            first_option = page.get_by_role("option").first
            if await first_option.count() > 0:
                option_text = await first_option.text_content()
                await first_option.click()
                await HumanBehaviorSimulator.random_delay(200, 500)
                print(f"  Selected first match '{option_text[:30]}...' for {field_name} (no exact match for '{value}')")
            else:
                print(f"  Warning: no dropdown options available for {field_name}")


async def fill_form_from_excel(page, row, field_map):
    """
    Fill form fields based on Excel row data.

    Args:
        page: Playwright page object
        row: Dictionary containing normalized form data from Excel (values are str or None)
        field_map: Dictionary mapping Excel columns to field config dicts
    """
    # Pre-fill: ensure "Có CCCD không?" is set to "Có" (IMPORTANT FIELD - DO NOT SKIP)
    radio_clicked = False
    for attempt in range(3):  # Try up to 3 times
        try:
            await page.get_by_role("radio", name="Có").click()
            await HumanBehaviorSimulator.random_delay(200, 400)
            
            # Verify the radio button is checked
            radio = page.get_by_role("radio", name="Có")
            if await radio.is_checked():
                print("  Filled Có CCCD không?: Có (verified)")
                radio_clicked = True
                break
            else:
                print(f"  Radio button click attempt {attempt + 1} - not checked, retrying...")
        except Exception as e:
            print(f"  Radio button click attempt {attempt + 1} failed: {e}")
            await HumanBehaviorSimulator.random_delay(500, 1000)
    
    if not radio_clicked:
        print("  WARNING: Could not verify radio button is checked after 3 attempts")

    for excel_column, field_config in field_map.items():
        if excel_column in row and row[excel_column] is not None:
            value = row[excel_column]
            await fill_field(page, excel_column, field_config, value)
            print(f"  Filled {excel_column}: {value}")


async def save_and_create_new(page):
    """
    Save current record and create a new blank form.
    
    Returns:
        tuple: (success: bool, validation_errors: list)
    """
    # Click "Lưu thay đổi" (Save)
    await page.get_by_role("button", name="Lưu thay đổi").click()
    
    # Wait for save to complete - wait for button to be re-enabled or success message
    await page.wait_for_load_state("networkidle")
    
    # Additional wait to ensure page refresh completes
    await HumanBehaviorSimulator.random_delay(1000, 2000)
    
    # Wait for any loading indicators to disappear
    try:
        await page.wait_for_selector('.dx-loadpanel, .dx-overlay, .loading', state='hidden', timeout=5000)
    except:
        pass  # If no loading indicators found, continue
    
    # Final wait for page to stabilize
    await HumanBehaviorSimulator.random_delay(500, 1000)

    # Check for validation errors
    has_errors, errors = await check_validation_errors(page)
    
    if has_errors:
        return False, errors
    
    # Click "Thêm mới phiếu" (Add New)
    await page.get_by_role("button", name="Thêm mới phiếu").click()
    await page.wait_for_load_state("networkidle")
    
    # Wait for page refresh after creating new form
    await HumanBehaviorSimulator.random_delay(1000, 2000)
    
    # Wait for any loading indicators to disappear
    try:
        await page.wait_for_selector('.dx-loadpanel, .dx-overlay, .loading', state='hidden', timeout=5000)
    except:
        pass  # If no loading indicators found, continue
    
    await HumanBehaviorSimulator.random_delay(500, 1000)
    
    return True, []


async def dry_run_discover(page):
    """List all visible form fields for mapping verification."""
    print("\n=== DRY RUN: Form Field Discovery ===\n")
    inputs = await page.query_selector_all("input, select, textarea")
    for i, el in enumerate(inputs):
        tag = await el.evaluate("el => el.tagName.toLowerCase()")
        itype = await el.get_attribute("type") or ""
        name = await el.get_attribute("name") or ""
        eid = await el.get_attribute("id") or ""
        placeholder = await el.get_attribute("placeholder") or ""
        print(f"  [{i+1}] <{tag} type='{itype}'> id='{eid}' name='{name}' placeholder='{placeholder}'")
    print(f"\nTotal: {len(inputs)} fields")
    print("=== END DRY RUN ===\n")


async def main():
    parser = argparse.ArgumentParser(description="Medinet BDC form automation")
    parser.add_argument("--dry-run", action="store_true", help="Navigate to form and list fields without filling")
    parser.add_argument("--rerun-failed", action="store_true", help="Rerun only failed submissions from validation_errors.json")
    args = parser.parse_args()

    # Load session state if exists
    storage_state = SESSION_FILE if os.path.exists(SESSION_FILE) else None

    # Load and normalize Excel data (skip for dry-run)
    normalized_rows = []
    if not args.dry_run:
        try:
            normalized_rows = load_and_normalize_excel(EXCEL_FILE)
        except Exception as e:
            print(f"Error reading Excel file: {e}")
            return
    
    # Handle rerun-failed mode
    if args.rerun_failed:
        failed_records = ValidationErrorLogger.load_failed_records()
        if not failed_records:
            print("No failed records found in validation_errors.json")
            return
        
        print(f"Found {len(failed_records)} failed records to rerun")
        
        # Filter normalized_rows to only include failed CCCDs
        failed_cccds = {r.get("cccd") for r in failed_records if r.get("cccd")}
        normalized_rows = [row for row in normalized_rows if row.get("Số CCCD") in failed_cccds]
        
        if not normalized_rows:
            print("No matching rows found in Excel for failed CCCDs")
            return
        
        print(f"Filtered to {len(normalized_rows)} rows matching failed CCCDs")

    # Initialize progress tracker
    tracker = ProgressTracker()
    start_index = 0
    
    # Check for resume logic (skip if dry-run or rerun-failed)
    if not args.dry_run and not args.rerun_failed:
        state = tracker.load_state()
        last_idx = state.get("last_successful_index", -1)
        
        if last_idx > -1 and last_idx < len(normalized_rows) - 1:
            resume = input(f"Found existing progress at index {last_idx}. Resume from next row ({last_idx + 1})? (y/n): ").lower()
            if resume == 'y':
                start_index = last_idx + 1
                print(f"Resuming from index {start_index}...")
            else:
                print("Starting from the beginning...")

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-setuid-sandbox'
            ]
        )

        context = await browser.new_context(
            storage_state=storage_state,
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        page = await context.new_page()

        # Authenticate and navigate to BDC form
        await ensure_authenticated(context, page)
        await navigate_to_bdc_form(page)

        try:
            if args.dry_run:
                await dry_run_discover(page)
                return

            # Load submitted CCCD log to prevent duplicates
            submitted_cccds = SubmissionLogger.load_submitted_cccds()

            # Process each row sequentially (WORK-01)
            total = len(normalized_rows)
            skipped = 0
            validation_failed = 0
            auth_retry_count = 0
            
            index = start_index
            while index < total:
                row = normalized_rows[index]
                row_num = index + 1
                cccd = row.get("Số CCCD")
                patient_name = row.get("Họ và tên", "Unknown")
                
                # Check if already submitted
                if cccd and SubmissionLogger.is_submitted(cccd, submitted_cccds):
                    print(f"\n[{row_num}/{total}] Skipping row (already submitted): CCCD={cccd}")
                    skipped += 1
                    index += 1
                    continue
                
                print(f"\n[{row_num}/{total}] Processing row: {patient_name}...")

                try:
                    # Fill all mapped fields with retry
                    await execute_with_retry(lambda: fill_form_from_excel(page, row, FIELD_MAP))

                    # Save record
                    if row_num < total:
                        # Save and create new blank form with retry
                        success, errors = await execute_with_retry(lambda: save_and_create_new(page))
                        
                        if success:
                            print(f"[{row_num}/{total}] Row saved, new form opened ✓")
                            # Log CCCD as submitted after successful save
                            if cccd:
                                SubmissionLogger.add_submitted(cccd)
                                submitted_cccds.add(cccd)
                                # Remove from failed records if rerunning
                                if args.rerun_failed:
                                    ValidationErrorLogger.remove_failed_record(cccd)
                            
                            # Save progress
                            tracker.save_successful_index(index)
                        else:
                            # Validation Error - Refined logic (Task 1)
                            screenshot_path = await capture_failure_screenshot(page, index)
                            tracker.log_failure(
                                index,
                                patient_name,
                                "; ".join(errors),
                                status="Validation Error",
                                screenshot_path=screenshot_path
                            )
                            print(f"[{row_num}/{total}] Validation Error: {'; '.join(errors)}")
                            ValidationErrorLogger.log_validation_error(cccd, row_num, errors, row)
                            validation_failed += 1
                            
                            # Clear form for next row by clicking "Thêm mới phiếu" to get blank form
                            await page.get_by_role("button", name="Thêm mới phiếu").click()
                            await page.wait_for_load_state("networkidle")
                            await HumanBehaviorSimulator.random_delay(500, 1000)
                            
                            index += 1
                            auth_retry_count = 0  # Reset on valid interaction
                            continue
                    else:
                        # Last row: save only, no create-new
                        async def last_row_save():
                            await page.get_by_role("button", name="Lưu thay đổi").click()
                            await page.wait_for_load_state("networkidle")
                            await HumanBehaviorSimulator.random_delay(1000, 2000)
                            try:
                                await page.wait_for_selector('.dx-loadpanel, .dx-overlay, .loading', state='hidden', timeout=5000)
                            except:
                                pass
                            await HumanBehaviorSimulator.random_delay(500, 1000)
                            return await check_validation_errors(page)

                        has_errors, errors = await execute_with_retry(last_row_save)
                        
                        if has_errors:
                            screenshot_path = await capture_failure_screenshot(page, index)
                            tracker.log_failure(
                                index,
                                patient_name,
                                "; ".join(errors),
                                status="Validation Error",
                                screenshot_path=screenshot_path
                            )
                            print(f"[{row_num}/{total}] Last row Validation Error: {'; '.join(errors)}")
                            ValidationErrorLogger.log_validation_error(cccd, row_num, errors, row)
                            validation_failed += 1
                        else:
                            print(f"[{row_num}/{total}] Last row saved ✓")
                            # Log CCCD as submitted after successful save
                            if cccd:
                                SubmissionLogger.add_submitted(cccd)
                                submitted_cccds.add(cccd)
                                # Remove from failed records if rerunning
                                if args.rerun_failed:
                                    ValidationErrorLogger.remove_failed_record(cccd)
                            
                            # Save progress
                            tracker.save_successful_index(index)
                        
                        # Wait before closing browser to verify last save
                        print("  Waiting to verify last save...")
                        await HumanBehaviorSimulator.random_delay(2000, 3000)
                    
                    # Successfully processed (either saved or validation error handled)
                    index += 1
                    auth_retry_count = 0
                    
                except Exception as e:
                    # Task 2: Re-authentication logic
                    is_logged_out = "/account/login" in page.url
                    if is_logged_out or "Not logged in" in str(e) or "Redirected to login" in str(e):
                        auth_retry_count += 1
                        if auth_retry_count > 5:
                            print(f"Terminal error: Too many authentication retries ({auth_retry_count}). stopping.")
                            raise e
                        
                        print(f"  Authentication failure detected (attempt {auth_retry_count}/5). Re-authenticating...")
                        await ensure_authenticated(context, page)
                        await navigate_to_bdc_form(page)
                        # Do NOT increment index, so we retry the same row
                        continue
                        
                    # Non-auth error handling
                    # Capture screenshot on failure
                    screenshot_path = await capture_failure_screenshot(page, index)
                    
                    # Log failure to progress tracker
                    tracker.log_failure(
                        index, 
                        patient_name, 
                        str(e), 
                        status="Automation Error", 
                        screenshot_path=screenshot_path
                    )
                    
                    print(f"[{row_num}/{total}] AUTOMATION ERROR: {e}")
                    print(f"  Screenshot saved to: {screenshot_path}")
                    
                    # Decide if error is terminal
                    if "target closed" in str(e).lower() or "browser has been closed" in str(e).lower():
                        print("Terminal error encountered. Stopping.")
                        raise e
                    
                    # Attempt to recover for next row
                    try:
                        print("Attempting to recover for next row...")
                        await navigate_to_bdc_form(page)
                    except Exception as recovery_error:
                        print(f"Recovery failed: {recovery_error}. Stopping.")
                        raise e
                    
                    index += 1
                    auth_retry_count = 0

            print(f"\nAll {total} rows processed! (Success: {total - skipped - validation_failed}, Skipped: {skipped}, Validation Failed: {validation_failed})")
            if args.rerun_failed:
                print(f"  Rerun mode: Successfully removed {total - skipped - validation_failed} records from failed list")
            if validation_failed > 0:
                print(f"  Validation errors logged to: {VALIDATION_ERROR_LOG_FILE}")

        except Exception as e:
            print(f"Error during automation: {e}")

        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
