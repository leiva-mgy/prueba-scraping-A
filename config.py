import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # URL configurations
    BASE_URL = "https://www.laanonima.com.ar"
    
    # Proxy configurations
    # Format: http://user:pass@host:port or http://host:port
    PROXY_SERVER = os.getenv("SCRAPER_PROXY_SERVER")
    
    # Storage paths
    OUTPUT_FILE = "resultados_anonima.xlsx"
    PROGRESS_FILE = "progress.json"
    
    # Safety settings
    MIN_DELAY = 2  # seconds
    MAX_DELAY = 5  # seconds
    MAX_RETRIES = 3
    
    # Scraper settings
    DEFAULT_TIMEOUT = 30000  # ms
