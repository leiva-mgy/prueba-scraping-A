
from playwright.sync_api import sync_playwright
from config import Config
from fetcher import Fetcher
from parser import Parser
from browser_factory import BrowserFactory

def verify_scroll():
    with sync_playwright() as p:
        browser, context = BrowserFactory.create_browser(p, headless=False)
        page = context.new_page()
        fetcher = Fetcher(page)
        
        # Use a category known to have many items
        url = f"{Config.BASE_URL}/tv/n2_58/"
        print(f"Navigating to {url}")
        
        fetcher.navigate(url)
        page.wait_for_timeout(2000)
        
        # Initial count
        initial_links = Parser.extract_product_links(page)
        print(f"Initial product count (before scroll): {len(initial_links)}")
        
        # Scroll
        print("Scraping with infinite scroll...")
        # Increase scroll count and verify height changes
        fetcher.scroll_until_loaded(max_scrolls=20, timeout_per_scroll=3000) 
        
        # Take screenshot to verify
        page.screenshot(path="verify_scroll_end.png", full_page=True)
        
        # Final count
        final_links = Parser.extract_product_links(page)
        print(f"Final product count (after scroll): {len(final_links)}")
        
        if len(final_links) > len(initial_links):
            print("SUCCESS: Infinite scroll loaded more products!")
        elif len(final_links) == len(initial_links):
             print("WARNING: Count didn't increase. Either category is small or scroll failed.")
        else:
            print("ERROR: Something went wrong, count decreased.")
            
        browser.close()

if __name__ == "__main__":
    verify_scroll()
