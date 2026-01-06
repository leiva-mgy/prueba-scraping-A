
from playwright.sync_api import sync_playwright
from config import Config
from parser import Parser

def scan_patterns():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        base_url = f"{Config.BASE_URL}/tv/n2_58/"
        
        print("Getting baseline...")
        page.goto(base_url)
        page.wait_for_timeout(3000)
        base_links = Parser.extract_product_links(page)
        first_prod = base_links[0] if base_links else None
        print(f"Baseline first product: {first_prod}")
        
        patterns = [
            "?pag=2",
            "?page=2",
            "?p=2",
            "/p/2", # This might result in 404, handle safely
            "/2",
            "?start=20",
            "?limit=20&start=20"
        ]
        
        for pat in patterns:
            try:
                if pat.startswith("/"):
                    # path append
                    if base_url.endswith("/"):
                        test_url = base_url.rstrip("/") + pat
                    else:
                        test_url = base_url + pat
                else:
                    # query append
                    if base_url.endswith("/"):
                         test_url = base_url.rstrip("/") + "/" + pat
                    else:
                         test_url = base_url + pat
                         
                print(f"Testing {test_url} ...")
                page.goto(test_url)
                page.wait_for_timeout(3000)
                
                links = Parser.extract_product_links(page)
                curr_first = links[0] if links else None
                
                if curr_first and curr_first != first_prod:
                    print(f"!!! MATCH FOUND !!! Pattern '{pat}' changed the content!")
                    print(f"New first product: {curr_first}")
                    break
                else:
                    print(f"Pattern '{pat}' resulted in identical content.")
                    
            except Exception as e:
                print(f"Error testing {pat}: {e}")

        browser.close()

if __name__ == "__main__":
    scan_patterns()
