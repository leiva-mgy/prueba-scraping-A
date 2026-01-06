"""
Script que usa CDP (Chrome DevTools Protocol) para conectarse a tu navegador REAL.
Esto evita completamente la detección de automatización.
"""

import pandas as pd
from playwright.sync_api import sync_playwright
import re
from config import Config
import subprocess
import time

def extract_with_real_browser():
    input_file = Config.OUTPUT_FILE
    
    print(f"Leyendo archivo: {input_file}")
    df = pd.read_excel(input_file)
    
    # Identificar filas con datos faltantes
    rows_to_update = []
    for index, row in df.iterrows():
        if pd.isna(row.get('p_la_anonima_12')) or pd.isna(row.get('p_visa_12')):
            rows_to_update.append(index)
    
    if not rows_to_update:
        print("✓ Todos los productos tienen datos completos!")
        return
    
    print(f"\n{'='*70}")
    print("MODO: Usando tu navegador Chrome/Edge REAL")
    print(f"{'='*70}")
    print("\n📋 PASOS:")
    print("1. Vamos a abrir Chrome en modo depuración")
    print("2. Navegá manualmente a la página del producto")
    print("3. Hacé click en 'Ver medios de pago'")
    print("4. El script extraerá los datos automáticamente")
    print(f"\n{'='*70}\n")
    
    # Buscar Chrome
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    
    chrome_path = None
    for path in chrome_paths:
        import os
        if os.path.exists(path):
            chrome_path = path
            break
    
    if not chrome_path:
        print("✗ No se encontró Chrome o Edge instalado")
        print("Por favor instalá Chrome o Edge")
        return
    
    print(f"✓ Usando: {chrome_path}\n")
    
    # Lanzar Chrome en modo debug
    print("Abriendo navegador en modo depuración...")
    user_data_dir = r"C:\temp\chrome-debug"
    
    chrome_process = subprocess.Popen([
        chrome_path,
        f"--remote-debugging-port=9222",
        f"--user-data-dir={user_data_dir}",
        "--no-first-run",
        "--no-default-browser-check"
    ])
    
    time.sleep(3)
    
    with sync_playwright() as p:
        try:
            # Conectar al Chrome existente
            browser = p.chromium.connect_over_cdp("http://localhost:9222")
            context = browser.contexts[0]
            page = context.pages[0] if context.pages else context.new_page()
            
            for i, idx in enumerate(rows_to_update):
                url = df.at[idx, 'url']
                nombre = df.at[idx, 'nombre']
                
                print(f"\n{'='*70}")
                print(f"[{i+1}/{len(rows_to_update)}] {nombre}")
                print(f"{'='*70}")
                print(f"\n🌐 URL: {url}")
                print("\n📋 AHORA:")
                print("1. En el navegador que se abrió, navegá a la URL de arriba")
                print("2. Hacé click en 'Ver medios de pago'")
                print("3. Esperá a que se abran las pestañas de tarjetas")
                print("4. Volvé acá y presioná ENTER\n")
                
                input("Presioná ENTER cuando el modal esté abierto y cargado... ")
                
                # Esperar un poco más
                page.wait_for_timeout(2000)
                
                # Extraer datos
                print("\n🔍 Extrayendo datos...")
                
                cards_map = [
                    ("p_visa_12", ["Visa", "#tarjeta-1"]),
                    ("p_master_12", ["Mastercard", "Master", "#tarjeta-15"]), 
                    ("p_naranja_12", ["Naranja X", "Naranja", "#tarjeta-24"]),
                    ("p_la_anonima_12", ["Tarjeta La Anónima", "La Anónima", "#tarjeta-61"]) 
                ]
                
                for price_key, keywords in cards_map:
                    found_tab = False
                    
                    # Buscar y hacer click en la pestaña
                    for keyword in keywords:
                        try:
                            tab = None
                            if keyword.startswith("#"):
                                tab = page.query_selector(keyword)
                            else:
                                try:
                                    tab = page.locator(f"text={keyword}").first
                                except:
                                    pass
                            
                            if tab and tab.is_visible():
                                print(f"  → {price_key.replace('p_', '').replace('_12', '')}...", end=" ")
                                tab.click()
                                found_tab = True
                                page.wait_for_timeout(1500)
                                break
                        except:
                            continue
                    
                    if not found_tab:
                        print(f"  ✗ No encontrado")
                        continue
                    
                    # Buscar la fila de 12 cuotas
                    try:
                        row_handles = page.query_selector_all("div[id^='cuotas-'], .cuotas")
                        
                        for row in row_handles:
                            if not row.is_visible():
                                continue
                            
                            text = row.inner_text()
                            
                            if not re.search(r"(?:^|\s|-)12(?:\s+|-|cuotas|pagos|sin|$)", text, re.IGNORECASE):
                                continue
                            
                            try:
                                row.click()
                                page.wait_for_timeout(500)
                                text = row.inner_text()
                            except:
                                pass
                            
                            match = re.search(r'\$\s*([\d\.]+,\d{2})', text)
                            if match:
                                precio = match.group(0)
                                df.at[idx, price_key] = precio
                                print(f"✓ {precio}")
                                break
                            else:
                                price_child = row.query_selector(".precio, .monto, strong")
                                if price_child:
                                    child_text = price_child.inner_text()
                                    match_child = re.search(r'\$\s*([\d\.]+,\d{2})', child_text)
                                    if match_child:
                                        precio = match_child.group(0)
                                        df.at[idx, price_key] = precio
                                        print(f"✓ {precio}")
                                        break
                        else:
                            print(f"✗ No encontrado")
                            
                    except Exception as e:
                        print(f"✗ Error: {e}")
                
                # Cerrar modal
                try:
                    page.keyboard.press("Escape")
                    page.wait_for_timeout(500)
                except:
                    pass
            
            browser.close()
            
        except Exception as e:
            print(f"\n✗ Error: {e}")
            print("\nAsegurate de que Chrome/Edge esté cerrado antes de correr este script")
        
        finally:
            # Cerrar Chrome
            try:
                chrome_process.terminate()
            except:
                pass
    
    # Guardar
    print(f"\n{'='*70}")
    print("💾 Guardando resultados...")
    df.to_excel(input_file, index=False)
    print(f"✓ Archivo actualizado: {input_file}")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    extract_with_real_browser()
