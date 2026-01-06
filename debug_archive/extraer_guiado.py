"""
Script que usa una estrategia diferente: abre el navegador y te muestra
exactamente QUÉ hacer, luego espera a que lo hagas y extrae los datos.

Esto es 100% confiable porque VOS controlás la apertura del modal.
"""

import pandas as pd
from playwright.sync_api import sync_playwright
import re
from config import Config

def extract_with_guidance():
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
    print(f"Se procesarán {len(rows_to_update)} productos")
    print(f"{'='*70}\n")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()
        
        for i, idx in enumerate(rows_to_update):
            url = df.at[idx, 'url']
            nombre = df.at[idx, 'nombre']
            
            print(f"\n{'='*70}")
            print(f"[{i+1}/{len(rows_to_update)}] {nombre}")
            print(f"{'='*70}")
            
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
            
            print("\n📋 INSTRUCCIONES:")
            print("1. Mirá el navegador que se abrió")
            print("2. Hacé click en el botón 'Ver medios de pago'")
            print("3. Esperá a que se abra el pop-up con las tarjetas")
            print("4. Volvé acá y presioná ENTER\n")
            
            input("Presioná ENTER cuando el pop-up esté abierto... ")
            
            # Esperar a que el contenido del modal cargue
            print("\n⏳ Esperando a que cargue el contenido del modal...")
            page.wait_for_timeout(10000)  # 10 segundos
            
            # Verificar que las pestañas estén cargadas
            print("🔍 Verificando que las pestañas estén disponibles...")
            tabs_loaded = False
            for attempt in range(5):
                try:
                    # Buscar cualquier pestaña de tarjeta
                    if page.query_selector("#tarjeta-1") or page.query_selector("text=Visa"):
                        tabs_loaded = True
                        print("✓ Pestañas detectadas!")
                        break
                except:
                    pass
                
                print(f"  Esperando... (intento {attempt + 1}/5)")
                page.wait_for_timeout(3000)
            
            if not tabs_loaded:
                print("\n⚠️  PROBLEMA: El modal está abierto pero las pestañas no cargaron")
                print("Esto puede pasar si:")
                print("  - El sitio detectó automatización")
                print("  - Hay un problema de red")
                print("  - JavaScript está bloqueado")
                print("\n¿Ves las pestañas de tarjetas (Visa, Mastercard, etc) en el navegador?")
                respuesta = input("Escribí 'si' si las ves, o 'no' si no: ").lower()
                
                if respuesta != 'si':
                    print("✗ Saltando este producto...")
                    continue
                else:
                    print("✓ Continuando con la extracción...")
            
            # Ahora el modal está abierto, extraer datos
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
                            print(f"  → Procesando {price_key.replace('p_', '').replace('_12', '')}...", end=" ")
                            tab.click()
                            found_tab = True
                            page.wait_for_timeout(1000)
                            break
                    except:
                        continue
                
                if not found_tab:
                    print(f"  ✗ No se encontró pestaña para {price_key}")
                    continue
                
                # Buscar la fila de 12 cuotas
                try:
                    row_handles = page.query_selector_all("div[id^='cuotas-'], .cuotas")
                    
                    for row in row_handles:
                        if not row.is_visible():
                            continue
                        
                        text = row.inner_text()
                        
                        # Verificar si es la fila de 12 cuotas
                        if not re.search(r"(?:^|\s|-)12(?:\s+|-|cuotas|pagos|sin|$)", text, re.IGNORECASE):
                            continue
                        
                        # Hacer click para expandir
                        try:
                            row.click()
                            page.wait_for_timeout(500)
                            text = row.inner_text()
                        except:
                            pass
                        
                        # Buscar precio
                        match = re.search(r'\$\s*([\d\.]+,\d{2})', text)
                        if match:
                            precio = match.group(0)
                            df.at[idx, price_key] = precio
                            print(f"✓ {precio}")
                            break
                        else:
                            # Buscar en elementos hijos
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
                        print(f"✗ No se encontró precio")
                        
                except Exception as e:
                    print(f"✗ Error: {e}")
            
            # Cerrar modal
            try:
                page.keyboard.press("Escape")
                page.wait_for_timeout(500)
            except:
                pass
        
        browser.close()
    
    # Guardar
    print(f"\n{'='*70}")
    print("💾 Guardando resultados...")
    df.to_excel(input_file, index=False)
    print(f"✓ Archivo actualizado: {input_file}")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    extract_with_guidance()
