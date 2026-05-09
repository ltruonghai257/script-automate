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
import httpx
import threading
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
TRACKASIA_API_URL = "https://maps.track-asia.com/api/v2/place/convert/json"
TRACKASIA_API_KEY = os.getenv("TRACKASIA_API_KEY", "public_key")

# Cache for address conversion results
_address_conversion_cache = {}

def extract_commune_from_address(full_address):
    """
    Extract commune (phường/xã) from full address using regex and TrackAsia Convert API.
    
    Args:
        full_address: Full address string (e.g., "154/7, Khu phố 3, Phường Thanh Lộc, Quận 12")
    
    Returns:
        Extracted commune name (e.g., "Phường Thanh Lộc") or None if extraction fails
    """
    if not full_address or not full_address.strip():
        return None
    
    # Check cache first
    cache_key = full_address.strip().lower()
    if cache_key in _address_conversion_cache:
        cached_result = _address_conversion_cache[cache_key]
        if cached_result:
            print(f"  Using cached commune: '{cached_result}'")
        return cached_result
    
    import re
    
    # First try: extract commune directly from original address using regex
    # Match "Phường/Xã [Name]" pattern in Vietnamese
    commune_match = re.search(r'(Phường|Xã)\s+([^,]+)', full_address)
    if commune_match:
        commune = commune_match.group(0).strip()
        _address_conversion_cache[cache_key] = commune
        print(f"  Extracted commune from original: '{commune}'")
        return commune
    
    # Second try: use TrackAsia Convert API to convert old to new administrative boundaries
    try:
        print(f"  Converting address using TrackAsia API: '{full_address[:50]}...'")
        
        params = {
            "text": full_address.strip(),
            "migrate_type": "old_to_new",
            "key": TRACKASIA_API_KEY
        }
        
        response = httpx.get(TRACKASIA_API_URL, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        # Extract commune from converted address
        if data.get("status") == "OK" and data.get("results"):
            result = data["results"][0]
            converted_address = result.get("formatted_address", "")
            
            print(f"  Converted to: '{converted_address[:100]}...'")
            
            # Try to extract commune from the converted address
            commune_match = re.search(r'(Phường|Xã)\s+([^,]+)', converted_address)
            if commune_match:
                commune = commune_match.group(0).strip()
                _address_conversion_cache[cache_key] = commune
                print(f"  Extracted commune: '{commune}' from converted address")
                return commune
    except Exception as e:
        print(f"  Warning: TrackAsia API error: {e}")
    
    print(f"  Warning: Could not extract commune from address")
    _address_conversion_cache[cache_key] = None
    return None

# Configuration constants
LOGIN_URL = "https://quanlyskcd.medinet.org.vn/account/login"
SESSION_FILE = ".session/medinet_session.json"
EXCEL_FILE = os.getenv("EXCEL_FILE", "data.xlsx")
BDC_FORM_URL = "https://quanlyskcd.medinet.org.vn/nav_group/kskdk_thongtinkham/app/main/dynamicform/viewer/KSKDK_TTHC"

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


class AutomationLogger:
    """Unified logger for tracking progress, submissions, and failures. Thread-safe for parallel execution."""
    
    SUBMITTED_FILE = ".session/submitted_cccd.txt"
    FAILURES_FILE = ".session/validation_errors.json"
    
    def __init__(self):
        Path(".session").mkdir(exist_ok=True)
        self._lock = threading.Lock()
        self.submitted_cccds = self._load_submitted()
    
    def _load_submitted(self):
        """Load list of submitted CCCD numbers from text file."""
        try:
            if os.path.exists(self.SUBMITTED_FILE):
                with open(self.SUBMITTED_FILE, 'r', encoding='utf-8') as f:
                    submitted = set(line.strip() for line in f if line.strip())
                print(f"Loaded {len(submitted)} previously submitted records from {self.SUBMITTED_FILE}")
                return submitted
        except Exception as e:
            print(f"Warning: Could not load submitted log: {e}")
        return set()
    
    def is_submitted(self, cccd):
        """Check if a CCCD has already been submitted."""
        if not cccd:
            return False
        with self._lock:
            return str(cccd) in self.submitted_cccds
    
    def log_success(self, cccd):
        """Log a successful submission by CCCD."""
        if not cccd:
            return
            
        cccd_str = str(cccd)
        with self._lock:
            try:
                with open(self.SUBMITTED_FILE, 'a', encoding='utf-8') as f:
                    f.write(f"{cccd_str}\n")
                self.submitted_cccds.add(cccd_str)
                print(f"  Logged success for CCCD: {cccd_str}")
            except Exception as e:
                print(f"  Warning: Could not log success: {e}")
            
            # Remove from failures (separate lock to avoid deadlock)
            self._remove_from_failures(cccd_str)
            
    def log_failure(self, index, patient_name, cccd, error, error_type="Automation Error", screenshot=None, row_data=None):
        """Log a failure entry (automation or validation) to failures.json."""
        with self._lock:
            failures = self._load_failures()
            
            failure_entry = {
                "index": index,
                "patient_name": patient_name,
                "cccd": str(cccd) if cccd else None,
                "error": error,
                "type": error_type,
                "timestamp": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S"),
                "screenshot": screenshot,
                "row_data": row_data
            }
            
            # Deduplicate: update existing failure if same CCCD or same index
            updated = False
            for i, f in enumerate(failures):
                if (cccd and f.get("cccd") == str(cccd)) or (not cccd and f.get("index") == index):
                    failures[i] = failure_entry
                    updated = True
                    break
            
            if not updated:
                failures.append(failure_entry)
                
            self._save_failures_atomic(failures)
            print(f"  Logged {error_type} for row {index}: {patient_name}")

    def _load_failures(self):
        """Load failed records from JSON file."""
        try:
            if os.path.exists(self.FAILURES_FILE):
                with open(self.FAILURES_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load failures log: {e}")
        return []

    def _save_failures_atomic(self, failures):
        """Save failures to JSON file atomically."""
        try:
            session_dir = os.path.dirname(self.FAILURES_FILE)
            with tempfile.NamedTemporaryFile('w', dir=session_dir, delete=False, encoding='utf-8') as tf:
                json.dump(failures, tf, ensure_ascii=False, indent=2)
                tempname = tf.name
            os.replace(tempname, self.FAILURES_FILE)
        except Exception as e:
            print(f"  Warning: Could not save failures state: {e}")

    def _remove_from_failures(self, cccd):
        """Remove a record from failures list after successful rerun."""
        if not cccd:
            return
        failures = self._load_failures()
        initial_len = len(failures)
        failures = [f for f in failures if f.get("cccd") != str(cccd)]
        if len(failures) < initial_len:
            self._save_failures_atomic(failures)
            print(f"  Removed CCCD {cccd} from failures log")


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


async def capture_failure_screenshot(page, index, cccd=None):
    """Capture a screenshot of the current page on failure."""
    row_num = index + 1
    if cccd:
        screenshot_path = f".session/failures/fail_cccd_{cccd}_row_{row_num}.png"
    else:
        screenshot_path = f".session/failures/fail_row_{row_num}.png"
        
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
    
    # Speed multiplier: 1.0 = normal speed, 0.5 = 2x faster, 0 = no delays
    _speed_multiplier = float(os.getenv("HUMAN_BEHAVIOR_SPEED", "1.0"))
    
    @classmethod
    def set_speed_multiplier(cls, multiplier):
        """Set speed multiplier (0.0 to disable delays, >0 for scaled delays)."""
        cls._speed_multiplier = max(0.0, float(multiplier))
    
    @staticmethod
    def _apply_speed_multiplier(delay_ms):
        """Apply speed multiplier to delay in milliseconds."""
        if HumanBehaviorSimulator._speed_multiplier == 0:
            return 0
        return delay_ms * HumanBehaviorSimulator._speed_multiplier
    
    @staticmethod
    async def random_delay(min_ms=500, max_ms=2000):
        """Add random delay between actions."""
        if HumanBehaviorSimulator._speed_multiplier == 0:
            return
        delay = random.uniform(min_ms, max_ms) / 1000 * HumanBehaviorSimulator._speed_multiplier
        await asyncio.sleep(delay)
    
    @staticmethod
    async def human_type(page, selector, text, min_delay=50, max_delay=200):
        """Type text with human-like typing speed and random variations."""
        await page.click(selector)
        await HumanBehaviorSimulator.random_delay(200, 500)
        
        for char in text:
            await page.keyboard.type(char)
            if HumanBehaviorSimulator._speed_multiplier == 0:
                continue
            delay = random.uniform(min_delay, max_delay) / 1000 * HumanBehaviorSimulator._speed_multiplier
            await asyncio.sleep(delay)
            
            if random.random() < 0.05 and HumanBehaviorSimulator._speed_multiplier > 0:
                await asyncio.sleep(random.uniform(0.3, 0.8) * HumanBehaviorSimulator._speed_multiplier)
        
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
                if HumanBehaviorSimulator._speed_multiplier > 0:
                    await asyncio.sleep(random.uniform(0.1, 0.3) * HumanBehaviorSimulator._speed_multiplier)
        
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
    parser.add_argument("--parallel", type=int, default=int(os.getenv("PARALLEL_WORKERS", "1")), 
                        help="Number of parallel browser workers (default: 1, set via PARALLEL_WORKERS env var)")
    parser.add_argument("--speed", type=float, default=float(os.getenv("HUMAN_BEHAVIOR_SPEED", "1.0")),
                        help="Human behavior speed multiplier (default: 1.0, 0 = no delays, set via HUMAN_BEHAVIOR_SPEED env var)")
    args = parser.parse_args()
    
    # Apply speed multiplier
    HumanBehaviorSimulator.set_speed_multiplier(args.speed)
    print(f"Human behavior speed multiplier: {args.speed} (0 = no delays)")
    print(f"Parallel workers: {args.parallel}")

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
    
    # Initialize unified logger
    logger = AutomationLogger()
    start_index = 0
    
    # Filter out already submitted rows
    rows_to_process = []
    for index, row in enumerate(normalized_rows):
        cccd = row.get("Số CCCD")
        if not args.rerun_failed and logger.is_submitted(cccd):
            skipped = index + 1
            continue
        rows_to_process.append((index, row))
    
    total = len(rows_to_process)
    if total == 0:
        print("No rows to process (all already submitted or no data)")
        return
    
    # Rerun mode: Load failures and use as data source
    if args.rerun_failed:
        failed_records = logger._load_failures()
        if not failed_records:
            print("No failed records found to rerun.")
            return
        print(f"Rerunning {len(failed_records)} failed records...")
        # Map back to row data and fix addresses using API
        normalized_rows = []
        for r in failed_records:
            row_data = r.get("row_data")
            if not row_data:
                continue
            
            # Fix "Xã/ Phường" using address API if "Vui lòng nhập phường, xã" error
            if "Vui lòng nhập phường, xã" in r.get("error", []):
                full_address = row_data.get("Chỗ ở hiện tại ở TP.HCM")
                print(f"  Debug: Processing address for {row_data.get('Họ và tên')}: '{full_address}'")
                if full_address:
                    extracted_commune = extract_commune_from_address(full_address)
                    if extracted_commune:
                        original_commune = row_data.get("Xã/ Phường")
                        row_data["Xã/ Phường"] = extracted_commune
                        print(f"  Fixed address: '{original_commune}' → '{extracted_commune}' (from: {full_address[:50]}...)")
                    else:
                        print(f"  Warning: Could not extract commune from address: '{full_address[:50]}...'")
                else:
                    print(f"  Warning: No address found for row")
            else:
                print(f"  Debug: Skipping row {row_data.get('Họ và tên')} - error is not 'Vui lòng nhập phường, xã'")
            
            normalized_rows.append(row_data)
        rows_to_process = [(i, row) for i, row in enumerate(normalized_rows)]
        total = len(rows_to_process)

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-setuid-sandbox'
            ]
        )

        try:
            if args.dry_run:
                context = await browser.new_context(
                    storage_state=storage_state,
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                page = await context.new_page()
                await ensure_authenticated(context, page)
                await navigate_to_bdc_form(page)
                await dry_run_discover(page)
                await context.close()
                return

            # Worker function for parallel execution
            async def worker(worker_id, rows_subset):
                """Process a subset of rows in a separate browser context."""
                context = await browser.new_context(
                    storage_state=storage_state,
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                page = await context.new_page()
                
                # Authenticate and navigate to BDC form
                await ensure_authenticated(context, page)
                await navigate_to_bdc_form(page)
                
                success_count = 0
                failed_count = 0
                
                for index, row in rows_subset:
                    row_num = index + 1
                    cccd = row.get("Số CCCD")
                    patient_name = row.get("Họ và tên", "Unknown")
                    
                    print(f"[Worker {worker_id}] [{row_num}/{total}] Processing: {patient_name} (CCCD: {cccd})...")
                    
                    try:
                        # Fill all mapped fields with retry
                        await execute_with_retry(lambda: fill_form_from_excel(page, row, FIELD_MAP))
                        
                        # Save record (always use save_and_create_new for parallel mode)
                        success, errors = await execute_with_retry(lambda: save_and_create_new(page))
                        
                        if success:
                            print(f"[Worker {worker_id}] [{row_num}/{total}] Row saved ✓")
                            logger.log_success(cccd)
                            success_count += 1
                        else:
                            screenshot_path = await capture_failure_screenshot(page, index, cccd)
                            logger.log_failure(
                                index,
                                patient_name,
                                cccd,
                                errors,
                                error_type="Validation Error",
                                screenshot=screenshot_path,
                                row_data=row
                            )
                            print(f"[Worker {worker_id}] [{row_num}/{total}] Validation Error: {'; '.join(errors)}")
                            failed_count += 1
                            
                            # Clear form for next row
                            await page.get_by_role("button", name="Thêm mới phiếu").click()
                            await page.wait_for_load_state("networkidle")
                            await HumanBehaviorSimulator.random_delay(500, 1000)
                            
                    except Exception as e:
                        screenshot_path = await capture_failure_screenshot(page, index, cccd)
                        logger.log_failure(
                            index, 
                            patient_name, 
                            cccd,
                            str(e), 
                            error_type="Automation Error", 
                            screenshot=screenshot_path,
                            row_data=row
                        )
                        print(f"[Worker {worker_id}] [{row_num}/{total}] AUTOMATION ERROR: {e}")
                        failed_count += 1
                        
                        # Try to recover
                        try:
                            await navigate_to_bdc_form(page)
                        except:
                            break
                
                await context.close()
                return success_count, failed_count
            
            # Sequential execution (default)
            if args.parallel == 1:
                context = await browser.new_context(
                    storage_state=storage_state,
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                page = await context.new_page()
                
                # Authenticate and navigate to BDC form
                await ensure_authenticated(context, page)
                await navigate_to_bdc_form(page)
                
                success_count = 0
                failed_count = 0
                
                for index, row in rows_to_process:
                    row_num = index + 1
                    cccd = row.get("Số CCCD")
                    patient_name = row.get("Họ và tên", "Unknown")
                    
                    print(f"\n[{row_num}/{total}] Processing row: {patient_name} (CCCD: {cccd})...")

                    try:
                        # Fill all mapped fields with retry
                        await execute_with_retry(lambda: fill_form_from_excel(page, row, FIELD_MAP))

                        # Save record
                        if row_num < total:
                            # Save and create new blank form with retry
                            success, errors = await execute_with_retry(lambda: save_and_create_new(page))
                            
                            if success:
                                print(f"[{row_num}/{total}] Row saved ✓")
                                logger.log_success(cccd)
                                success_count += 1
                            else:
                                # Validation Error
                                screenshot_path = await capture_failure_screenshot(page, index, cccd)
                                logger.log_failure(
                                    index,
                                    patient_name,
                                    cccd,
                                    errors,
                                    error_type="Validation Error",
                                    screenshot=screenshot_path,
                                    row_data=row
                                )
                                print(f"[{row_num}/{total}] Validation Error: {'; '.join(errors)}")
                                failed_count += 1
                                
                                # Clear form for next row
                                await page.get_by_role("button", name="Thêm mới phiếu").click()
                                await page.wait_for_load_state("networkidle")
                                await HumanBehaviorSimulator.random_delay(500, 1000)
                        else:
                            # Last row: save only
                            async def last_row_save():
                                await page.get_by_role("button", name="Lưu thay đổi").click()
                                await page.wait_for_load_state("networkidle")
                                await HumanBehaviorSimulator.random_delay(1000, 2000)
                                try:
                                    await page.wait_for_selector('.dx-loadpanel, .dx-overlay, .loading', state='hidden', timeout=5000)
                                except: pass
                                return await check_validation_errors(page)

                            has_errors, errors = await execute_with_retry(last_row_save)
                            
                            if has_errors:
                                screenshot_path = await capture_failure_screenshot(page, index, cccd)
                                logger.log_failure(
                                    index,
                                    patient_name,
                                    cccd,
                                    errors,
                                    error_type="Validation Error",
                                    screenshot=screenshot_path,
                                    row_data=row
                                )
                                print(f"[{row_num}/{total}] Last row Validation Error: {'; '.join(errors)}")
                                failed_count += 1
                            else:
                                print(f"[{row_num}/{total}] Last row saved ✓")
                                logger.log_success(cccd)
                                success_count += 1
                            
                            print("  Waiting to verify last save...")
                            await HumanBehaviorSimulator.random_delay(2000, 3000)
                        
                    except Exception as e:
                        # Re-authentication logic
                        is_logged_out = "/account/login" in page.url
                        if is_logged_out or "Not logged in" in str(e) or "Redirected to login" in str(e):
                            print(f"  Authentication failure. Re-authenticating...")
                            await ensure_authenticated(context, page)
                            await navigate_to_bdc_form(page)
                            continue
                            
                        # Non-auth automation error
                        screenshot_path = await capture_failure_screenshot(page, index, cccd)
                        logger.log_failure(
                            index, 
                            patient_name, 
                            cccd,
                            str(e), 
                            error_type="Automation Error", 
                            screenshot=screenshot_path,
                            row_data=row
                        )
                        
                        print(f"[{row_num}/{total}] AUTOMATION ERROR: {e}")
                        
                        if "target closed" in str(e).lower() or "browser has been closed" in str(e).lower():
                            raise e
                        
                        try:
                            print("Attempting to recover...")
                            await navigate_to_bdc_form(page)
                        except: raise e
                
                await context.close()
                
                print(f"\nProcessing complete! Success: {success_count}, Failed: {failed_count}")
                if failed_count > 0:
                    print(f"  Failures logged to: {logger.FAILURES_FILE}")
            
            # Parallel execution
            else:
                # Split rows among workers
                chunk_size = (total + args.parallel - 1) // args.parallel
                row_chunks = []
                for i in range(0, total, chunk_size):
                    row_chunks.append(rows_to_process[i:i + chunk_size])
                
                print(f"Running {args.parallel} parallel workers (chunk size: {chunk_size})")
                
                # Create worker tasks
                worker_tasks = []
                for i, chunk in enumerate(row_chunks):
                    worker_tasks.append(worker(i + 1, chunk))
                
                # Run workers in parallel
                results = await asyncio.gather(*worker_tasks, return_exceptions=True)
                
                # Aggregate results
                total_success = 0
                total_failed = 0
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        print(f"Worker {i + 1} crashed: {result}")
                        total_failed += len(row_chunks[i])
                    else:
                        success, failed = result
                        total_success += success
                        total_failed += failed
                
                print(f"\nParallel processing complete! Success: {total_success}, Failed: {total_failed}")
                if total_failed > 0:
                    print(f"  Failures logged to: {logger.FAILURES_FILE}")

        except Exception as e:
            print(f"Error during automation: {e}")

        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
