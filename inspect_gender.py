"""
Script to inspect DOM for "Giới tính" (gender) radio buttons.
"""
import asyncio
import os
from playwright.async_api import async_playwright
from dotenv import load_dotenv

load_dotenv()

SESSION_FILE = ".session/medinet_session.json"
LOGIN_URL = "https://quanlyskcd.medinet.org.vn/account/login"

async def inspect_gender_radio():
    """Navigate to form and inspect gender radio button DOM structure."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            storage_state=SESSION_FILE if os.path.exists(SESSION_FILE) else None,
            viewport={'width': 1920, 'height': 1080}
        )
        page = await context.new_page()

        # Navigate to login to check session
        await page.goto(LOGIN_URL)
        await page.wait_for_load_state("networkidle")

        if "/account/login" in page.url:
            print("Please log in manually in the browser...")
            print("Press Enter in terminal after login is complete")
            input()
            await context.storage_state(path=SESSION_FILE)

        # Navigate to BDC form
        await page.get_by_role("menuitem", name="KHÁM SỨC KHỎE ĐỊNH KỲ").click()
        await page.wait_for_load_state("networkidle")

        await page.get_by_role("link", name="Danh Sách Khám Sức Khỏe Định Kỳ").click()
        await page.wait_for_load_state("networkidle")

        await page.get_by_role("button", name="Nhập phiếu").click()
        await asyncio.sleep(0.5)

        await page.get_by_role("link", name="Khám sức khỏe định kỳ").nth(1).click()
        await page.wait_for_load_state("networkidle")

        print("\n=== INSPECTING GENDER RADIO BUTTONS ===\n")

        # Find all radio buttons
        radios = await page.query_selector_all('input[type="radio"]')
        print(f"Found {len(radios)} radio buttons:\n")

        for i, radio in enumerate(radios):
            name = await radio.get_attribute("name") or ""
            value = await radio.get_attribute("value") or ""
            id_attr = await radio.get_attribute("id") or ""
            checked = await radio.is_checked()
            parent_text = await radio.evaluate("el => el.parentElement ? el.parentElement.textContent.trim() : ''")
            
            print(f"[{i+1}] Radio button:")
            print(f"    name: '{name}'")
            print(f"    value: '{value}'")
            print(f"    id: '{id_attr}'")
            print(f"    checked: {checked}")
            print(f"    parent text: '{parent_text[:100]}'")
            print()

        # Try to find radio buttons near "Giới tính" text
        print("\n=== SEARCHING FOR 'Giới tính' CONTEXT ===\n")
        
        # Find all elements containing the text
        elements = await page.query_selector_all("*")
        for el in elements:
            text = await el.evaluate("el => el.textContent")
            if text and "Giới tính" in text:
                print(f"Found element with 'Giới tính':")
                print(f"    tag: {await el.evaluate('el => el.tagName')}")
                print(f"    text: '{text[:200]}'")
                
                # Find radio buttons nearby
                radios_nearby = await el.query_selector_all("input[type='radio']")
                print(f"    nearby radios: {len(radios_nearby)}")
                for j, r in enumerate(radios_nearby):
                    r_value = await r.get_attribute("value") or ""
                    r_name = await r.get_attribute("name") or ""
                    r_id = await r.get_attribute("id") or ""
                    r_checked = await r.is_checked()
                    r_parent = await r.evaluate("el => el.parentElement ? el.parentElement.textContent.trim() : ''")
                    print(f"      radio {j+1}: name='{r_name}', value='{r_value}', id='{r_id}', checked={r_checked}")
                    print(f"        parent text: '{r_parent[:100]}'")
                print()

        # Try to click using Playwright's get_by_role with different values
        print("\n=== TESTING PLAYWRIGHT SELECTORS ===\n")
        
        test_values = ["Nam", "Nữ", "Male", "Female", "Nam giới", "Nữ giới"]
        for test_val in test_values:
            try:
                radio = page.get_by_role("radio", name=test_val)
                count = await radio.count()
                print(f"  get_by_role('radio', name='{test_val}'): {count} found")
                if count > 0:
                    for idx in range(count):
                        is_visible = await radio.nth(idx).is_visible()
                        is_checked = await radio.nth(idx).is_checked()
                        print(f"    [{idx}] visible: {is_visible}, checked: {is_checked}")
            except Exception as e:
                print(f"  get_by_role('radio', name='{test_val}'): Error - {e}")

        print("\n=== TESTING ACTUAL CLICKS ===\n")
        
        # Try clicking "Nam" radio
        print("Clicking 'Nam' radio...")
        try:
            radio_nam = page.get_by_role("radio", name="Nam")
            await radio_nam.click()
            await asyncio.sleep(1)
            is_checked_after = await radio_nam.is_checked()
            print(f"  After click: 'Nam' radio checked = {is_checked_after}")
        except Exception as e:
            print(f"  Error clicking 'Nam': {e}")

        # Try clicking "Nữ" radio
        print("\nClicking 'Nữ' radio...")
        try:
            radio_nu = page.get_by_role("radio", name="Nữ")
            await radio_nu.click()
            await asyncio.sleep(1)
            is_checked_after = await radio_nu.is_checked()
            print(f"  After click: 'Nữ' radio checked = {is_checked_after}")
        except Exception as e:
            print(f"  Error clicking 'Nữ': {e}")

        # Check final state
        print("\n=== FINAL STATE ===\n")
        radio_nam = page.get_by_role("radio", name="Nam")
        radio_nu = page.get_by_role("radio", name="Nữ")
        print(f"'Nam' checked: {await radio_nam.is_checked()}")
        print(f"'Nữ' checked: {await radio_nu.is_checked()}")

        print("\n=== PRESS ENTER TO CLOSE BROWSER ===")
        input()

        await browser.close()

if __name__ == "__main__":
    asyncio.run(inspect_gender_radio())
