import time
import random
from config import Config
from browser_factory import BrowserFactory

class Fetcher:
    def __init__(self, page):
        self.page = page
        # BrowserFactory.apply_stealth(self.page)

    def navigate(self, url):
        retries = 0
        while retries < Config.MAX_RETRIES:
            try:
                # Add human-like delay before navigation
                time.sleep(random.uniform(Config.MIN_DELAY, Config.MAX_DELAY))
                
                self.page.goto(url, wait_until="domcontentloaded", timeout=Config.DEFAULT_TIMEOUT)
                
                # Wait for scripts to hydrate the page
                self.page.wait_for_load_state("load", timeout=10000) 
                self.page.wait_for_timeout(5000) 
                return True
            except Exception as e:
                retries += 1
                print(f"Error navigating to {url} (Attempt {retries}): {e}")
                time.sleep(Config.MAX_DELAY * retries)
        return False

    def scroll_humanly(self):
        # Simulate human scrolling
        for _ in range(random.randint(2, 5)):
            self.page.mouse.wheel(0, random.randint(300, 700))
            time.sleep(random.uniform(0.5, 1.5))

    def scroll_until_loaded(self, max_scrolls=50, timeout_per_scroll=2000):
        """
        Scrolls down until no new content is loaded or max_scrolls is reached.
        """
        print("Starting infinite scroll to load all products...")
        previous_height = self.page.evaluate("document.body.scrollHeight")
        
        for i in range(max_scrolls):
            # Scroll to bottom
            self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            
            # Wait for content to load
            time.sleep(timeout_per_scroll / 1000)
            
            # Check if height changed
            new_height = self.page.evaluate("document.body.scrollHeight")
            
            if new_height == previous_height:
                # Double check - sometimes it takes a bit longer
                time.sleep(1)
                new_height = self.page.evaluate("document.body.scrollHeight")
                if new_height == previous_height:
                    print(f"Reached bottom after {i+1} scrolls.")
                    break
            
            previous_height = new_height
            
            # Optional: Print progress
            if (i + 1) % 5 == 0:
                print(f"Scrolled {i+1} times...")
