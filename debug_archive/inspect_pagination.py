
from playwright.sync_api import sync_playwright
from config import Config

def text_pagination():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        # TV category
        url = f"{Config.BASE_URL}/tv/n2_58/"
        print(f"Navigating to {url}")
        page.goto(url)
        page.wait_for_timeout(3000)
        
        # Screenshot for visual debug
        page.screenshot(path="pagination_view.png", full_page=True)
        
        # Dump all links with relevant text
        candidates = page.query_selector_all("a") # Get all links to be sure
        
        with open("pagination_debug.txt", "w", encoding="utf-8") as f:
            f.write(f"Scanning {len(candidates)} elements...\n")
            
            for el in candidates:
                try:
                    txt = el.inner_text().strip()
                    href = el.get_attribute("href") or ""
                    cls = el.get_attribute("class") or ""
                    
                    # Log potentially relevant ones
                    if any(k in txt.lower() for k in ["siguiente", "próxima", "ver más", "cargar más", ">", "1", "2", "3"]) or \
                       any(k in cls.lower() for k in ["next", "pagin", "sig", "active"]) or \
                       any(k in href.lower() for k in ["pag=", "page=", "p="]):
                        
                        line = f"Candidate: Text='{txt}' Href='{href}' Class='{cls}'\n"
                        f.write(line)
                except:
                    pass
        
        browser.close()

if __name__ == "__main__":
    text_pagination()
