from playwright.sync_api import sync_playwright
from parser import Parser
import time

url = "https://www.laanonima.com.ar/tv-58-noblex-4k-android-91db58x7550/art_3206737/"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    )
    page = context.new_page()
    
    # Enable console logging
    page.on("console", lambda msg: print(f"BROWSER CONSOLE: {msg.text}"))
    
    print(f"Navigating to {url}")
    page.goto(url, timeout=60000)
    page.wait_for_load_state("domcontentloaded")
    page.wait_for_load_state("networkidle")
    time.sleep(5) 
    
    print("Attempting to run Parser updated logic...")
    installments = Parser.extract_installment_prices(page)
    
    print("--- RESULT ---")
    print(installments)
    print("--------------")
    
    browser.close()
