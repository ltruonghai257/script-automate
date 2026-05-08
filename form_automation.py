"""
Playwright script to read from Excel and fill forms with human-like behavior.
"""

import asyncio
import random
import pandas as pd
from playwright.async_api import async_playwright
import time
import os
from dotenv import load_dotenv
import getpass
from pathlib import Path

# Load environment variables
load_dotenv()

# Configuration constants
LOGIN_URL = "https://quanlyskcd.medinet.org.vn/account/login"
SESSION_FILE = ".session/medinet_session.json"
EXCEL_FILE = "data.xlsx"

def get_credentials():
    """Get credentials from .env or prompt user."""
    username = os.getenv("MEDINET_USERNAME")
    if not username:
        username = input("Medinet username: ")
    
    password = os.getenv("MEDINET_PASSWORD")
    if not password:
        password = getpass.getpass("Medinet password: ")
    
    return username, password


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


async def main():
    # Configuration
    EXCEL_FILE = "data.xlsx"  # Path to your Excel file
    TARGET_URL = "https://example.com/form"  # Your target URL
    
    # Map Excel column names to CSS selectors
    FORM_CONFIG = {
        "name": "#name-input",
        "email": "#email-input",
        "phone": "#phone-input",
        "message": "#message-textarea"
    }
    
    # Read Excel file
    try:
        df = pd.read_excel(EXCEL_FILE)
        print(f"Loaded {len(df)} rows from {EXCEL_FILE}")
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return
    
    async with async_playwright() as p:
        # Launch browser with stealth settings
        browser = await p.chromium.launch(
            headless=False,  # Set to True for headless mode
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-setuid-sandbox'
            ]
        )
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        page = await context.new_page()
        
        try:
            # Navigate to target URL
            await page.goto(TARGET_URL)
            print(f"Navigated to {TARGET_URL}")
            await HumanBehaviorSimulator.random_delay(1000, 3000)
            
            # Process each row from Excel
            for index, row in df.iterrows():
                print(f"\nProcessing row {index + 1}/{len(df)}")
                
                # Fill the form
                await fill_form_from_excel(page, row, FORM_CONFIG)
                
                # Submit form (adjust selector as needed)
                await HumanBehaviorSimulator.human_click(page, 'button[type="submit"]')
                
                # Wait for submission and random delay before next
                await HumanBehaviorSimulator.random_delay(2000, 5000)
                
                # If you need to navigate back or to a new form:
                # await page.goto(TARGET_URL)
                # HumanBehaviorSimulator.random_delay(1000, 3000)
                
                print(f"Completed row {index + 1}")
                
                # Optional: Add longer delay between submissions
                await HumanBehaviorSimulator.random_delay(5000, 10000)
            
            print("\nAll rows processed successfully!")
            
        except Exception as e:
            print(f"Error during automation: {e}")
        
        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
