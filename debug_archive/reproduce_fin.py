from playwright.sync_api import sync_playwright
import time

url = "https://www.laanonima.com.ar/auricular-gamer-jbl-quantum-100m2-negro/art_3376412/"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto(url)
    
    fin_span = page.query_selector(".financiacion-img")
    if fin_span:
        img = fin_span.query_selector("img")
        src = img.get_attribute("src") if img else "No img tag"
        alt = img.get_attribute("alt") if img else "No alt text"
        print(f"SRC: {src}")
        print(f"ALT: {alt}")
    else:
        print("No financing span found")
        
    browser.close()
