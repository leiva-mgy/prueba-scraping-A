import pandas as pd
from playwright.sync_api import sync_playwright
from browser_factory import BrowserFactory
from fetcher import Fetcher
from parser import Parser
from storage import Storage
from config import Config
import os
import sys
import time

def corregir_datos():
    input_file = Config.OUTPUT_FILE # resultados_anonima.xlsx
    
    if not os.path.exists(input_file):
        print(f"Error: No se encontró el archivo {input_file}")
        return

    print(f"Leyendo archivo: {input_file}")
    df = pd.read_excel(input_file)
    
    # Normalizar valores N/A
    df.replace(['N/A', 'nan', 'NaN'], pd.NA, inplace=True)
    
    # Identificar filas a corregir
    rows_to_update = []
    
    print("Analizando filas para corregir...")
    for index, row in df.iterrows():
        needs_correction = False
        
        # Check for N/A in any of the price columns
        if pd.isna(row.get('p_visa_12')) or str(row.get('p_visa_12')) in ['N/A', 'nan']:
             needs_correction = True
        if pd.isna(row.get('p_master_12')) or str(row.get('p_master_12')) in ['N/A', 'nan']:
             needs_correction = True
        if pd.isna(row.get('p_naranja_12')) or str(row.get('p_naranja_12')) in ['N/A', 'nan']:
             needs_correction = True
        if pd.isna(row.get('p_la_anonima_12')) or str(row.get('p_la_anonima_12')) in ['N/A', 'nan']:
             needs_correction = True
            
        if needs_correction:
             rows_to_update.append(index)
            
    if not rows_to_update:
        print("\n¡Excelentes noticias! Todos los productos tienen sus datos de financiación completos.")
        print("No se requiere ninguna corrección.")
        return

    print(f"\nSe procesarán {len(rows_to_update)} productos.")
    
    # Shuffle processing order to avoid hitting the same URL repeatedly
    import random
    random.shuffle(rows_to_update)
    print("Orden de procesamiento aleatorizado.")

    print("Iniciando navegador (Chromium)...")
    
    with sync_playwright() as p:
        browser, _ = BrowserFactory.create_browser(p, headless=False)
        _.close() # Close initial context
        
        corrected_count = 0
        MAX_RETRIES = 3  # Reintentar hasta 3 veces por producto
        
        try:
            for i, idx in enumerate(rows_to_update):
                url = df.at[idx, 'url']
                print(f"\n[{i+1}/{len(rows_to_update)}] Procesando: {url}")
                
                success = False
                retry_count = 0
                
                while not success and retry_count < MAX_RETRIES:
                    if retry_count > 0:
                        print(f"   ⟳ Reintento {retry_count}/{MAX_RETRIES}...")
                        time.sleep(2)  # Espera entre reintentos
                    
                    # Create a fresh context for EACH attempt
                    context = browser.new_context(
                        viewport={"width": 1366, "height": 768}
                    )
                    
                    context.clear_cookies()
                    page = context.new_page()
                    fetcher = Fetcher(page)
                    
                    try:
                        if fetcher.navigate(url):
                            # Extraer detalles nuevamente
                            details = Parser.extract_product_details(page, url)
                            
                            # Verificar si obtuvimos datos válidos
                            got_valid_data = False
                            
                            # Check if we got at least some valid prices
                            for key in ['p_visa_12', 'p_master_12', 'p_naranja_12', 'p_la_anonima_12']:
                                if details.get(key) and details.get(key) != 'N/A':
                                    got_valid_data = True
                                    break
                            
                            if got_valid_data or retry_count == MAX_RETRIES - 1:
                                # Update DataFrame with whatever we got
                                for key, val in details.items():
                                    # Only update if we got a non-N/A value OR it's the last retry
                                    if val != 'N/A' or retry_count == MAX_RETRIES - 1:
                                        df.at[idx, key] = val
                                
                                # Log what we found
                                print(f"   → Financiación: {details.get('financiacion')}")
                                print(f"   → Visa 12: {details.get('p_visa_12')}")
                                print(f"   → Master 12: {details.get('p_master_12')}")
                                print(f"   → Naranja 12: {details.get('p_naranja_12')}")
                                print(f"   → La Anónima 12: {details.get('p_la_anonima_12')}")
                                
                                corrected_count += 1
                                success = True
                            else:
                                print(f"   ⚠ No se obtuvieron datos válidos, reintentando...")
                                retry_count += 1
                        else:
                            print(f"   ✗ No se pudo navegar a {url}")
                            retry_count += 1
                            
                    except Exception as e_inner:
                        print(f"   ✗ Error procesando URL {url}: {e_inner}")
                        retry_count += 1
                    finally:
                        context.close()
                
                # Guardado parcial cada 3 productos
                if corrected_count % 3 == 0 and corrected_count > 0:
                    print("   💾 Guardando cambios parciales...")
                    try:
                        Storage.save_to_excel(df.to_dict('records'), filename=input_file)
                    except PermissionError:
                        print(f"   ⚠ No se pudo guardar. Cierre {input_file} si está abierto.")

        except KeyboardInterrupt:
            print("\n⚠ Interrupción de usuario. Guardando progreso...")
        except Exception as e:
            print(f"\n✗ Error inesperado: {e}")
            import traceback
            traceback.print_exc()
        finally:
            # Guardado final
            print("\n💾 Guardando archivo final...")
            try:
                Storage.save_to_excel(df.to_dict('records'), filename=input_file)
                print(f"✅ ¡Listo! Archivo actualizado: {input_file}")
                print("Por favor revise el archivo Excel.")
            except PermissionError:
                print(f"\n⚠ ERROR: No se pudo escribir en {input_file}.")
                print(" !!! CIERRE EL ARCHIVO EXCEL Y VUELVA A CORRER EL SCRIPT !!!")
                temp_file = input_file.replace(".xlsx", "_recovered.xlsx")
                Storage.save_to_excel(df.to_dict('records'), filename=temp_file)
                print(f" 💾 Datos guardados en '{temp_file}' por seguridad.")

            browser.close()

if __name__ == "__main__":
    corregir_datos()
