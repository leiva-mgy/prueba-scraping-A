from playwright.sync_api import sync_playwright
from parser import Parser
from browser_factory import BrowserFactory

def run():
    url = "https://www.laanonima.com.ar/auricular-gamer-jbl-quantum-100m2-negro/art_3376412/"
    
    with sync_playwright() as p:
        browser, context = BrowserFactory.create_browser(p, headless=True)
        page = context.new_page()
        
        print(f"Navigating to {url}")
        page.goto(url)
        
        # Debug financing image
        fin_span = page.query_selector(".financiacion-img")
        if fin_span:
            img = fin_span.query_selector("img")
            src = img.get_attribute("src") if img else "No img tag"
            alt = img.get_attribute("alt") if img else "No alt tag"
            print(f"Image Source: {src}")
            print(f"Image Alt: {alt}")
        else:
            print("No .financiacion-img found")
            
        print("Extracting details...")
        details = Parser.extract_product_details(page, url)
        print("Parsed Financing:", details.get('financiacion'))
        
        browser.close()

if __name__ == "__main__":
    run()
