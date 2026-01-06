
from playwright.sync_api import sync_playwright
from config import Config
from parser import Parser

def check_counts():
    CATS = {
        "tv": f"{Config.BASE_URL}/tv/n2_58/",
        "celulares": f"{Config.BASE_URL}/telefonia/n2_57/",
        "moda": f"{Config.BASE_URL}/indumentaria-calzado-y-marroquineria/n1_7/"
    }
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        for name, url in CATS.items():
            try:
                print(f"Checking {name}...", end=" ", flush=True)
                page.goto(url)
                page.wait_for_timeout(4000)
                links = Parser.extract_product_links(page)
                print(f"Found {len(links)} products.")
            except Exception as e:
                print(f"Error: {e}")
                
        browser.close()

if __name__ == "__main__":
    check_counts()
