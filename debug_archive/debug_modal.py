from playwright.sync_api import sync_playwright
from browser_factory import BrowserFactory
from parser import Parser
import time

def debug_modal():
    with sync_playwright() as p:
        # TEST HEADLESS FALSE TO SEE IT
        browser, context = BrowserFactory.create_browser(p, headless=False)
        page = context.new_page()
        # Use a live product URL
        url = "https://www.laanonima.com.ar/tv/n2_58/"
        
        print("Navigating to category...")
        page.goto(url)
        
        # Navigate to first product
        link = page.query_selector(".producto-item a[href*='/art_']").get_attribute("href")
        if not link.startswith("http"):
            from config import Config
            link = Config.BASE_URL + link
            
        print(f"Navigating to product: {link}")
        page.goto(link)
        
        print("Testing Parser.extract_installment_prices...")
        prices = Parser.extract_installment_prices(page)
        
        print("--- EXTRACTED PRICES ---")
        for k, v in prices.items():
            print(f"{k}: {v}")
        print("------------------------")

        browser.close()

debug_modal()
