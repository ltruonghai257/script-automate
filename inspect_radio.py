"""
Temporary script to inspect DOM for "Có CCCD không?" radio buttons.
"""
import asyncio
import os
from playwright.async_api import async_playwright
from dotenv import load_dotenv

load_dotenv()

SESSION_FILE = ".session/medinet_session.json"
LOGIN_URL = "https://quanlyskcd.medinet.org.vn/account/login"

async def inspect_radio_buttons():
    """Navigate to form and inspect radio button DOM structure."""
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

        # Navigate to BDC form (reuse existing navigation logic)
        await page.get_by_role("menuitem", name="KHÁM SỨC KHỎE ĐỊNH KỲ").click()
        await page.wait_for_load_state("networkidle")

        await page.get_by_role("link", name="Danh Sách Khám Sức Khỏe Định Kỳ").click()
        await page.wait_for_load_state("networkidle")

        await page.get_by_role("button", name="Nhập phiếu").click()
        await asyncio.sleep(0.5)

        await page.get_by_role("link", name="Khám sức khỏe định kỳ").nth(1).click()
        await page.wait_for_load_state("networkidle")

        print("\n=== INSPECTING RADIO BUTTONS ===\n")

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

        # Try to find radio buttons near "Có CCCD không?" text
        print("\n=== SEARCHING FOR 'Có CCCD không?' CONTEXT ===\n")
        
        # Find all elements containing the text
        elements = await page.query_selector_all("*")
        for el in elements:
            text = await el.evaluate("el => el.textContent")
            if text and "Có CCCD không?" in text:
                print(f"Found element with 'Có CCCD không?':")
                print(f"    tag: {await el.evaluate('el => el.tagName')}")
                print(f"    text: '{text[:200]}'")
                
                # Find radio buttons nearby
                radios_nearby = await el.query_selector_all("input[type='radio']")
                print(f"    nearby radios: {len(radios_nearby)}")
                for j, r in enumerate(radios_nearby):
                    r_value = await r.get_attribute("value") or ""
                    r_name = await r.get_attribute("name") or ""
                    print(f"      radio {j+1}: name='{r_name}', value='{r_value}'")
                print()

        print("\n=== PRESS ENTER TO CLOSE BROWSER ===")
        input()

        await browser.close()

if __name__ == "__main__":
    asyncio.run(inspect_radio_buttons())
