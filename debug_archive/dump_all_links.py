
from playwright.sync_api import sync_playwright
from config import Config

def dump_links():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(f"{Config.BASE_URL}/tv/n2_58/")
        page.wait_for_timeout(5000)
        
        candidates = page.query_selector_all("a, button, span, div")
        
        with open("all_elements.txt", "w", encoding="utf-8") as f:
            for el in candidates:
                try:
                    txt = el.inner_text().strip().replace("\n", " ")
                    if len(txt) > 0 and len(txt) < 30: # Short text
                        # filter out big divs
                        tag = el.evaluate("el => el.tagName")
                        cls = el.get_attribute("class") or ""
                        f.write(f"{tag} | {txt} | {cls}\n")
                except:
                    pass
        print("Done.")
        browser.close()

if __name__ == "__main__":
    dump_links()
