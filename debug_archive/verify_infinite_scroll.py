
from playwright.sync_api import sync_playwright
from config import Config
from parser import Parser

def verify_scroll():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(f"{Config.BASE_URL}/tv/n2_58/")
        page.wait_for_timeout(4000)
        
        links_start = Parser.extract_product_links(page)
        count_start = len(links_start)
        print(f"Start count: {count_start}")
        
        # Scroll down repeatedly
        for i in range(5):
            print(f"Scrolling {i+1}...")
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(2000)
            
        links_end = Parser.extract_product_links(page)
        count_end = len(links_end)
        print(f"End count: {count_end}")
        
        if count_end > count_start:
            print("SUCCESS: Infinite scroll detected.")
        else:
            print("FAILURE: No new products after scrolling.")
            
        browser.close()

if __name__ == "__main__":
    verify_scroll()
