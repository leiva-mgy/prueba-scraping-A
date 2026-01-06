
from playwright.sync_api import sync_playwright
from config import Config
from parser import Parser

def verify_url_pagination():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        # 1. Page 1
        url1 = f"{Config.BASE_URL}/tv/n2_58/"
        print(f"Navigating to Page 1: {url1}")
        page.goto(url1)
        page.wait_for_timeout(4000)
        links1 = Parser.extract_product_links(page)
        print(f"Page 1 has {len(links1)} products. First: {links1[0] if links1 else 'None'}")
        
        print(f"Page 1 has {len(links1)} products. First: {links1[0] if links1 else 'None'}")
        
        # Save HTML
        with open("page_dump.html", "w", encoding="utf-8") as f:
            f.write(page.content())
            
        print("Saved page_dump.html")
        browser.close()

if __name__ == "__main__":
    verify_url_pagination()
