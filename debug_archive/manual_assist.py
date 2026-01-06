"""
Script de asistencia manual para extraer precios de cuotas.
Este script abre el navegador y ESPERA a que TÚ hagas click en 'Ver medios de pago'.
Luego extrae automáticamente los datos.
"""

import pandas as pd
from playwright.sync_api import sync_playwright
from parser import Parser
from config import Config
import time

def manual_assist():
    input_file = Config.OUTPUT_FILE
    
    print(f"Leyendo archivo: {input_file}")
    df = pd.read_excel(input_file)
    
    # Identificar filas con datos faltantes
    rows_to_update = []
    for index, row in df.iterrows():
        if pd.isna(row.get('p_la_anonima_12')) or pd.isna(row.get('p_visa_12')):
            rows_to_update.append(index)
    
    if not rows_to_update:
        print("No hay filas para actualizar.")
        return
    
    print(f"\nSe procesarán {len(rows_to_update)} productos.")
    print("\n" + "="*60)
    print("MODO ASISTIDO MANUAL")
    print("="*60)
    print("El navegador se abrirá y navegará a cada producto.")
    print("CUANDO VEAS LA PÁGINA, HACE CLICK EN 'VER MEDIOS DE PAGO'")
    print("El script detectará cuando el modal esté abierto y extraerá los datos.")
    print("="*60 + "\n")
    
    input("Presioná ENTER para comenzar...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080}
        )
        page = context.new_page()
        
        for i, idx in enumerate(rows_to_update):
            url = df.at[idx, 'url']
            print(f"\n[{i+1}/{len(rows_to_update)}] Navegando a: {url}")
            
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(2000)
            
            print("\n" + "!"*60)
            print("AHORA: Hace click en 'Ver medios de pago' en el navegador")
            print("!"*60)
            
            # Esperar a que el modal se abra (detectar por presencia visible)
            modal_opened = False
            for attempt in range(60):  # 60 segundos máximo
                try:
                    modal = page.query_selector("#modal-medios-pago")
                    if modal and modal.is_visible():
                        print("\n✓ Modal detectado!")
                        modal_opened = True
                        page.wait_for_timeout(2000)  # Esperar a que cargue completamente
                        break
                except:
                    pass
                
                if attempt % 5 == 0:
                    print(f"Esperando... ({60-attempt}s restantes)")
                page.wait_for_timeout(1000)
            
            if not modal_opened:
                print("✗ No se detectó el modal. Saltando este producto.")
                continue
            
            # Ahora extraer los datos con el modal abierto
            print("Extrayendo datos de cuotas...")
            
            # Definir tarjetas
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
                            tab = page.locator(f"text={keyword}").first
                        
                        if tab and tab.is_visible():
                            print(f"  Procesando {price_key}...")
                            tab.click()
                            found_tab = True
                            page.wait_for_timeout(1500)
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
                        import re
                        match = re.search(r'\$\s*([\d\.]+,\d{2})', text)
                        if match:
                            precio = match.group(0)
                            df.at[idx, price_key] = precio
                            print(f"  ✓ {price_key}: {precio}")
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
                                    print(f"  ✓ {price_key}: {precio}")
                                    break
                except Exception as e:
                    print(f"  ✗ Error extrayendo {price_key}: {e}")
            
            # Cerrar modal
            try:
                page.keyboard.press("Escape")
                page.wait_for_timeout(500)
            except:
                pass
            
            print(f"✓ Producto {i+1} completado")
        
        browser.close()
    
    # Guardar
    print("\nGuardando resultados...")
    df.to_excel(input_file, index=False)
    print(f"✓ Archivo actualizado: {input_file}")
    print("\nProceso completado!")

if __name__ == "__main__":
    manual_assist()
