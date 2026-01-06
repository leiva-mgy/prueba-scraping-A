import sys
from playwright.sync_api import sync_playwright
from browser_factory import BrowserFactory
from fetcher import Fetcher
from parser import Parser
from storage import Storage
from config import Config

def run_scraper(mode="test1"):
    print(f"Starting scraper in mode: {mode}")
    
    # Category URLs
    CATEGORIES = {
        "tv": f"{Config.BASE_URL}/tv/n2_58/",
        "celulares": f"{Config.BASE_URL}/telefonia/n2_57/",
        "moda": f"{Config.BASE_URL}/indumentaria-calzado-y-marroquineria/n1_7/"
    }

    with sync_playwright() as p:
        browser, context = BrowserFactory.create_browser(p, headless=False)
        page = context.new_page()
        fetcher = Fetcher(page)
        
        # Manejar código postal al inicio (aparece al abrir el navegador)
        print("Navegando a la página principal para manejar código postal...")
        try:
            page.goto(Config.BASE_URL, wait_until="domcontentloaded")
            page.wait_for_timeout(2000)
            
            # Buscar y completar modal de código postal si aparece
            try:
                postal_modal = page.query_selector("text=Ingresá tu código postal")
                if postal_modal and postal_modal.is_visible():
                    print("✓ Modal de código postal detectado - Completando con 7600...")
                    page.wait_for_timeout(300)
                    
                    # Buscar input y completar rápido
                    postal_input = None
                    try:
                        postal_input = page.wait_for_selector("input[type='text']", timeout=1000, state="visible")
                    except:
                        try:
                            postal_input = page.wait_for_selector("input[placeholder*='código']", timeout=1000, state="visible")
                        except:
                            pass
                    
                    if postal_input:
                        # Completar con JS (más rápido)
                        postal_input.evaluate("el => el.value = '7600'")
                        postal_input.evaluate("el => el.dispatchEvent(new Event('input', { bubbles: true }))")
                        print("✓ Código postal 7600 ingresado")
                        page.wait_for_timeout(500)
                        
                        # Cerrar modal
                        try:
                            page.keyboard.press("Escape")
                            page.wait_for_timeout(500)
                            print("✓ Modal cerrado")
                        except:
                            try:
                                btn = page.query_selector("button:has-text('Confirmar')")
                                if btn:
                                    btn.click()
                                    page.wait_for_timeout(1000)
                            except:
                                pass
                        
                        page.wait_for_timeout(1000)
                        print("✓ Código postal configurado correctamente")
                else:
                    print("✓ No hay modal de código postal (ya configurado)")
            except Exception as e:
                print(f"⚠️  Error manejando código postal: {e}")
                try:
                    page.keyboard.press("Escape")
                except:
                    pass
        except Exception as e:
            print(f"⚠️  Error navegando a página principal: {e}")
        
        
        # Cargar datos existentes si no es modo reset
        processed_data = Storage.load_from_excel() if mode != "reset" else []
        print(f"Loaded {len(processed_data)} existing products from Excel.")
        processed_urls = Storage.load_progress() if mode != "reset" else set()
        
        # Sync processed_urls with data loaded from Excel to avoid duplicates
        if processed_data:
            for item in processed_data:
                if 'url' in item and item['url']:
                    processed_urls.add(item['url'])
        
        if mode == "reset":
            Storage.clear_progress()
            print("Progress cleared.")
            return


        tasks = []
        if mode == "test1":
            tasks = [("tv", 1)]
        elif mode == "test2":
            tasks = [("tv", 2), ("celulares", 3), ("moda", 1)]
        elif mode == "test3":
            # 10 productos mixtos: 4 TV, 3 Celulares, 3 Moda
            tasks = [("tv", 4), ("celulares", 3), ("moda", 3)]
        elif mode == "prod":
            # 15 productos mixtos: 5 TV, 5 Celulares, 5 Moda
            tasks = [("tv", 5), ("celulares", 5), ("moda", 5)]
        elif mode == "full":
            # High limit to try and get everything (limited by pagination for now)
            tasks = [("tv", 9999), ("celulares", 9999), ("moda", 9999)]
        elif mode == "excel":
            excel_cats = Storage.load_categories_to_scrape()
            if not excel_cats:
                print("No categories found in Excel. Exiting.")
                return
            print(f"Loaded {len(excel_cats)} categories from Excel.")
            CATEGORIES.update(excel_cats)
            # Create tasks for all loaded categories with high limit
            tasks = [(cat, 9999) for cat in excel_cats.keys()]
        else:
            # Full run - placeholder for now
            tasks = [("tv", 10), ("celulares", 10), ("moda", 10)]

        # Load category status
        cat_status = Storage.load_category_status()

        for cat_name, limit in tasks:
            cat_url = CATEGORIES.get(cat_name)
            if not cat_url: continue
            
            # CHECK RESUMABLE STATUS
            if cat_status.get(cat_name) == "completed":
                print(f"✓ Skipping category '{cat_name}' (marked as completed).")
                continue

            print(f"Processing category: {cat_name} (Limit: {limit})")
            
            try:
                if fetcher.navigate(cat_url):
                    # Scroll to load all products (Infinite Scroll)
                    fetcher.scroll_until_loaded()
                    
                    product_links = Parser.extract_product_links(page)
                    
                    count = 0
                    products_scraped_in_this_cat = 0
                    
                    for link in product_links:
                        if count >= limit: break
                        if link in processed_urls: 
                            # If we are resuming, we might have scraped some files from this category but not finished it
                            # Or they might be from another run. 
                            # We'll skip individual links if they are already done.
                            continue
                        
                        print(f"Scraping product: {link}")
                        try:
                            if fetcher.navigate(link):
                                details = Parser.extract_product_details(page, link)
                                processed_data.append(details)
                                processed_urls.add(link)
                                Storage.save_progress(processed_urls)
                                Storage.save_to_excel(processed_data)
                                count += 1
                                products_scraped_in_this_cat += 1
                        except Exception as e:
                            print(f"✗ Error scraping {link}: {e}")
                            print("Continuando con el siguiente producto...")
                            continue
                    
                    # If we finished the loop naturally (or hit limit) and found no errors 
                    # causing early exit (not implemented yet), mark as done.
                    # For now, if we processed what we found, we mark as done.
                    
                    # Only mark as done if we actually attempted to scrape. 
                    # If limit was small (test mode), we probably shouldn't fully mark 'completed' 
                    # unless user intention is clear. But for now, let's assume if it finishes the loop, it's done for this run.
                    
                    print(f"Finished category '{cat_name}'. Scraped {products_scraped_in_this_cat} new products.")
                    cat_status[cat_name] = "completed"
                    Storage.save_category_status(cat_status)

            except Exception as e:
                print(f"Error processing category {cat_name}: {e}")

        Storage.save_to_excel(processed_data)
        browser.close()
        print("Scraping finished.")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "test1"
    run_scraper(mode)
