import re
from ocr_helper import OCRHelper

class Parser:
    @staticmethod
    def extract_product_details(page, url):
        details = {
            "nombre": "N/A",
            "url": url,
            "categoría": "N/A",
            "precio": "N/A",
            "precio_oferta": "N/A",
            "garantia_legal": "N/A",
            "garantia_fabricante": "N/A",
            "financiacion": "N/A",
            "marca": "N/A"
        }

        try:
            # 1. Name
            name_el = page.query_selector("h1")
            if name_el:
                details["nombre"] = name_el.inner_text().strip()

            # 2. Prices - Mejorado para detectar correctamente ofertas
            # Buscar precio tachado (precio original antes de oferta)
            orig_price_el = page.query_selector(".precio-anterior .tachado")
            
            # Buscar precio actual (puede ser normal o en oferta)
            current_price_el = page.query_selector(".precio")
            
            if orig_price_el and current_price_el:
                # HAY OFERTA: precio tachado existe
                details["precio"] = orig_price_el.inner_text().strip()
                price_text = current_price_el.inner_text().strip()
                details["precio_oferta"] = " ".join(price_text.split())
            elif current_price_el:
                # NO HAY OFERTA: solo precio normal
                price_text = current_price_el.inner_text().strip()
                details["precio"] = " ".join(price_text.split())
                details["precio_oferta"] = "N/A"
            else:
                # No se encontró ningún precio
                details["precio"] = "N/A"
                details["precio_oferta"] = "N/A"

            # 3. Financing
            # Check for financing image and extract from SRC filename (more reliable than classes)
            fin_span = page.query_selector(".financiacion-img")
            if fin_span:
                img = fin_span.query_selector("img")
                src = img.get_attribute("src") if img else ""
                alt_text = img.get_attribute("alt") if img else ""
                
                # src example: /imagenes/svg/financiacion4/icono-c-12_15-tla_20.svg
                # We need to extract the part after 'icono-' and before '.svg'
                if "icono-" in src:
                    filename = src.split("icono-")[-1].split(".")[0]
                    # filename example: c-12_15-tla_20
                    # user example: c-3_6-tla_5
                    segments = filename.split("_")
                    parts = []
                    
                    for seg in segments:
                        seg = seg.strip()
                        if not seg: continue
                        
                        found_any = False

                        # Robust patterns - check all of them independently
                        seg_lower = seg.lower()
                        
                        if "csi" in seg_lower:
                            # e.g. a-3-csi
                            d = re.search(r'(\d+)\s*-?csi', seg_lower) or re.search(r'csi-?(\d+)', seg_lower) or re.search(r'\d+', seg)
                            if d:
                                parts.append(f"{d.group(1) if len(d.groups())>0 else d.group(0)} cuotas sin interés")
                                found_any = True
                        
                        # Handle 'c-' prefix (e.g., c-3) which stands for cuotas
                        elif re.search(r'(?:^|-)c-?(\d+)', seg_lower):
                            d = re.search(r'(?:^|-)c-?(\d+)', seg_lower)
                            if d:
                                parts.append(f"{d.group(1)} cuotas sin interés")
                                found_any = True

                        if "tla" in seg_lower:
                            # e.g. tla-4 or 4-tla
                            d = re.search(r'(\d+)\s*-?tla', seg_lower) or re.search(r'tla-?(\d+)', seg_lower) or re.search(r'\d+', seg)
                            if d:
                                parts.append(f"{d.group(1) if len(d.groups())>0 else d.group(0)} Exclusivo Tarjeta La Anónima")
                                found_any = True
                                
                        if "ahora" in seg_lower:
                            d = re.search(r'ahora-?(\d+)', seg_lower) or re.search(r'\d+', seg)
                            if d:
                                parts.append(f"Ahora {d.group(1) if len(d.groups())>0 else d.group(0)}")
                                found_any = True
                                
                        if not found_any and seg.isdigit():
                            # Fallback for plain digits
                            val = int(seg)
                            # Common installment plans: 3, 6, 9, 12, 18, 24
                            # Common discounts: 5, 10, 15, 20...
                            
                            # If it's a small number like 5, assume discount unless it's a known installment number
                            # 5 is ambiguous but usually discount in this context
                            # 1 is unlikely to be helpful alone, maybe ignore?
                            
                            known_installments = [3, 6, 9, 12, 18, 24]
                            
                            if val in known_installments: 
                                parts.append(f"{val} cuotas sin interés")
                            else:
                                parts.append(f"{seg}% OFF en efectivo")
                    
                    if parts:
                        details["financiacion"] = " | ".join(parts)
                    else:
                        details["financiacion"] = alt_text if alt_text else f"IMG: {filename}"
                else:
                    details["financiacion"] = alt_text
            else:
                 details["financiacion"] = "No especificada"

            # 4. Brand and Warranties (Direct IDs)
            # In Playwright, we can use CSS escape for spaces or just get_by_id (not in query_selector)
            # We'll use a safer approach with evaluate
            for field, element_id in [("marca", "Marca"), 
                                     ("garantia_legal", "Garantía legal"), 
                                     ("garantia_fabricante", "Garantía del fabricante")]:
                val = page.evaluate(f"id => document.getElementById(id)?.innerText", element_id)
                if val:
                    details[field] = val.strip()

            # 5. Category (from Breadcrumbs)
            # Structure: <ul><li.volver><li.home><li.cat1><li.cat2>
            # The last one is actually the category, not the product name.
            breadcrumb_items = page.query_selector_all("ul.breadcrumbs li:not(.volver-al-listado)")
            if breadcrumb_items:
                texts = [el.inner_text().strip() for el in breadcrumb_items]
                # texts: ['Home', 'TV, Audio y Video', 'Smart TV']
                if len(texts) > 1:
                    # Join everything after 'Home'
                    details["categoría"] = " > ".join(texts[1:])
                else:
                    details["categoría"] = texts[0]

            # 6. Installment Prices (Interactive extraction)
            installments = Parser.extract_installment_prices(page)
            details.update(installments)

        except Exception as e:
            print(f"Error parsing product {url}: {e}")

        return details

    @staticmethod
    def extract_installment_prices(page):
        print("DEBUG: Starting extract_installment_prices")
        prices = {
            "p_visa_12": "N/A",
            "p_master_12": "N/A",
            "p_naranja_12": "N/A",
            "p_la_anonima_12": "N/A"
        }
        
        # Initialize OCR helper for fallback
        ocr_helper = OCRHelper()
        
        try:
            # PASO 0: Manejar modal de código postal si aparece
            print("DEBUG: Verificando si hay modal de código postal...")
            page.wait_for_timeout(500)  # Reducido de 2000
            
            try:
                # Buscar el modal de código postal
                postal_modal = page.query_selector("text=Ingresá tu código postal")
                if postal_modal and postal_modal.is_visible():
                    print("DEBUG: ¡Modal de código postal detectado! Completando RÁPIDO con 7600...")
                    
                    # NO esperar - completar inmediatamente
                    page.wait_for_timeout(300)  # Reducido de 1500
                    
                    # Buscar input RÁPIDO - solo los selectores más comunes
                    postal_input = None
                    try:
                        postal_input = page.wait_for_selector("input[type='text']", timeout=1000, state="visible")
                        print("DEBUG: Input encontrado")
                    except:
                        try:
                            postal_input = page.wait_for_selector("input[placeholder*='código postal']", timeout=1000, state="visible")
                        except:
                            pass
                    
                    if postal_input:
                        # Completar INMEDIATAMENTE con el método más rápido
                        try:
                            # Método directo JS - el más rápido
                            postal_input.evaluate("el => el.value = '7600'")
                            postal_input.evaluate("el => el.dispatchEvent(new Event('input', { bubbles: true }))")
                            print("DEBUG: Código postal ingresado: 7600")
                            page.wait_for_timeout(800)
                        except Exception as e:
                            print(f"DEBUG: Error completando código postal: {e}")
                        
                        # IMPORTANTE: Confirmar con el botón (NO usar ESC)
                        confirmed = False
                        try:
                            # Buscar botón Confirmar
                            confirm_btn = page.query_selector("button:has-text('Confirmar')")
                            if confirm_btn and confirm_btn.is_visible():
                                confirm_btn.click()
                                page.wait_for_timeout(2000)  # Esperar a que se guarde
                                print("DEBUG: Código postal confirmado con botón")
                                confirmed = True
                        except Exception as e:
                            print(f"DEBUG: Error confirmando: {e}")
                        
                        # Si no encontró el botón, intentar con otros textos
                        if not confirmed:
                            try:
                                for btn_text in ["Aceptar", "Continuar", "OK"]:
                                    btn = page.query_selector(f"button:has-text('{btn_text}')")
                                    if btn and btn.is_visible():
                                        btn.click()
                                        page.wait_for_timeout(2000)
                                        print(f"DEBUG: Código postal confirmado con '{btn_text}'")
                                        confirmed = True
                                        break
                            except:
                                pass
                        
                        # Solo usar ESC si no hay botón
                        if not confirmed:
                            try:
                                page.keyboard.press("Escape")
                                page.wait_for_timeout(1000)
                                print("DEBUG: Modal cerrado con ESC (sin confirmar)")
                            except:
                                pass
                        
                        print("DEBUG: Proceso de código postal completado")
                        
                        # Espera MÁS LARGA para que la página se actualice con el nuevo CP
                        page.wait_for_timeout(3000)
                    else:
                        print("DEBUG: No se encontró input de código postal")
                        page.keyboard.press("Escape")
                        page.wait_for_timeout(500)
                else:
                    print("DEBUG: No hay modal de código postal visible")
            except Exception as e:
                print(f"DEBUG: Error en manejo de código postal: {e}")
                # Intentar cerrar cualquier modal
                try:
                    page.keyboard.press("Escape")
                    page.wait_for_timeout(500)
                except:
                    pass
            
            # Esperar después del código postal
            print("DEBUG: Esperando actualización de página...")
            page.wait_for_timeout(4000)
            
            # Esperar a que la página cargue
            try:
                page.wait_for_load_state("networkidle", timeout=5000)
                print("DEBUG: Página cargada")
            except:
                print("DEBUG: Timeout en networkidle, continuando...")
            
            # Espera adicional
            page.wait_for_timeout(2000)
            
            # Buscar el botón
            print("DEBUG: Buscando botón de opciones de pago...")
            page.wait_for_timeout(1500)
            
            btn = None
            
            # Lista de selectores basados en el inspector
            selectors = [
                "#ver-opciones-pago",  # ID principal
                "a#ver-opciones-pago",  # Link con ID
                "text=Ver más opciones de pago",  # Texto exacto del inspector
                "text=Ver medios de pago",  # Texto alternativo
                "text=opciones de pago",  # Texto parcial
                "[data-open='opciones-de-pago']",  # Atributo data-open
                ".py-3.color4DBE",  # Clases del inspector
                "a[href='#modal-medios-pago']",  # Link al modal
            ]
            
            for selector in selectors:
                try:
                    print(f"DEBUG: Intentando selector: {selector}")
                    
                    if selector.startswith("text="):
                        # Usar locator para texto
                        text = selector.replace("text=", "")
                        btn = page.get_by_text(text, exact=False).first
                        if btn:
                            # Verificar que sea visible
                            if btn.is_visible():
                                print(f"DEBUG: ✓ Botón encontrado con: {selector}")
                                break
                            else:
                                btn = None
                    else:
                        # Usar selector CSS
                        btn = page.wait_for_selector(selector, timeout=3000, state="visible")
                        if btn:
                            print(f"DEBUG: ✓ Botón encontrado con: {selector}")
                            break
                except Exception as e:
                    print(f"DEBUG: Selector {selector} falló: {str(e)[:50]}")
                    btn = None
                    continue
            
            # Si no encontró con selectores, buscar por texto en todos los links
            if not btn:
                print("DEBUG: Buscando en todos los links de la página...")
                try:
                    all_links = page.query_selector_all("a")
                    for link in all_links:
                        try:
                            text = link.inner_text().lower()
                            if "opciones de pago" in text or "medios de pago" in text:
                                if link.is_visible():
                                    btn = link
                                    print(f"DEBUG: ✓ Botón encontrado por búsqueda de texto: '{text}'")
                                    break
                        except:
                            continue
                except Exception as e:
                    print(f"DEBUG: Error en búsqueda de links: {e}")
            
            if not btn:
                print("DEBUG: ✗ Botón no disponible")
                return prices
            
            # Scroll al botón
            print("DEBUG: Scroll al botón...")
            try:
                btn.scroll_into_view_if_needed()
                page.wait_for_timeout(1000)
            except:
                pass
            
            # Espera antes de click
            page.wait_for_timeout(1500)
            
            # Hover
            try:
                btn.hover()
                page.wait_for_timeout(800)
            except:
                pass
            
            # UN SOLO click simple
            print("DEBUG: Haciendo click...")
            modal_opened = False
            
            try:
                btn.click()
                print("DEBUG: Click realizado")
                
                # Espera después del click
                print("DEBUG: Esperando modal (4 segundos)...")
                page.wait_for_timeout(4000)
                
                # Verificar con MÚLTIPLES selectores
                modal_selectors = [
                    "#modal-medios-pago",
                    ".reveal-overlay",
                    "[data-reveal]",
                    "text=Seleccioná una tarjeta",
                    ".modal-content"
                ]
                
                for modal_sel in modal_selectors:
                    try:
                        if modal_sel.startswith("text="):
                            text = modal_sel.replace("text=", "")
                            if page.get_by_text(text, exact=False).first.is_visible():
                                print(f"DEBUG: ✓✓✓ Modal detectado con: {modal_sel}")
                                modal_opened = True
                                break
                        else:
                            elem = page.query_selector(modal_sel)
                            if elem:
                                # Verificar si está visible O si existe en el DOM
                                try:
                                    if elem.is_visible():
                                        print(f"DEBUG: ✓✓✓ Modal detectado (visible) con: {modal_sel}")
                                        modal_opened = True
                                        break
                                except:
                                    # Puede estar en el DOM pero no visible aún
                                    print(f"DEBUG: Modal encontrado con {modal_sel} pero verificando visibilidad...")
                    except:
                        continue
                
                # Si no lo detectó, esperar más y reintentar
                if not modal_opened:
                    print("DEBUG: Primera verificación falló, esperando 3 segundos más...")
                    page.wait_for_timeout(3000)
                    
                    # Reintentar con verificación más simple
                    try:
                        # Buscar cualquier elemento con las clases/IDs del modal
                        if page.query_selector("#modal-medios-pago, .reveal-overlay.is-active, [data-reveal].is-active"):
                            print("DEBUG: ✓✓✓ Modal detectado (segunda verificación)!")
                            modal_opened = True
                        # O buscar las pestañas de tarjetas directamente
                        elif page.query_selector("#tarjeta-1, #tarjeta-15, #tarjeta-24, #tarjeta-61"):
                            print("DEBUG: ✓✓✓ Modal detectado (pestañas de tarjetas visibles)!")
                            modal_opened = True
                    except:
                        pass
                    
            except Exception as e:
                print(f"DEBUG: ✗ Error en click: {e}")
            
            # Si no se detectó el modal automáticamente, retornar N/A
            if not modal_opened:
                print("\n⚠️  No se pudo detectar el modal automáticamente")
                print("Continuando sin datos de cuotas (N/A)...")
                return prices
            
            # Espera para que el modal cargue contenido
            print("DEBUG: Modal abierto, esperando carga de tarjetas (4s)...")
            page.wait_for_timeout(4000)  # Aumentado de 2000 para que las tarjetas carguen


            # 3. Define cards - using text matching AND IDs for maximum robustness
            # Format: (price_key, [list of text keywords OR selectors to find tab])
            cards_map = [
                ("p_visa_12", ["Visa", "#tarjeta-1"]),
                ("p_master_12", ["Mastercard", "Master", "#tarjeta-15"]), 
                ("p_naranja_12", ["Naranja X", "Naranja", "#tarjeta-24"]),
                ("p_la_anonima_12", ["Tarjeta La Anónima", "La Anónima", "#tarjeta-61"]) 
            ]

            for price_key, keywords in cards_map:
                try:
                    # print(f"DEBUG: Processing {price_key}")
                    found_tab = False
                    
                    for keyword in keywords:
                        try:
                            tab = None
                            if keyword.startswith("#") or keyword.startswith("."):
                                # CSS Selector strategy
                                print(f"DEBUG: Looking for tab via selector '{keyword}'")
                                tab = page.query_selector(keyword)
                            else:
                                # Text strategy
                                print(f"DEBUG: Looking for tab via text '{keyword}'")
                                # Scoped to modal first
                                tab = page.locator(f".modal-content >> text={keyword}").first
                                if not tab.is_visible():
                                    # Fallback global text
                                    tab = page.get_by_text(keyword, exact=True).first
                            
                            if tab and tab.is_visible():
                                print(f"DEBUG: Found tab '{keyword}', clicking...")
                                # Scroll and click
                                tab.scroll_into_view_if_needed()
                                tab.click(force=True)
                                found_tab = True
                                break
                        except Exception as e:
                            # print(f"DEBUG: Error searching for {keyword}: {e}")
                            continue
                            
                    if not found_tab:
                        print(f"DEBUG: Tab for {keywords[0]} not found/visible")
                        continue

                    # 4. Extract "12 cuotas"
                    page.wait_for_timeout(1500) 
                    
                    # 4. Extract "12 cuotas"
                    page.wait_for_timeout(2500) 
                    
                    # Use query_selector_all for stable handles instead of dynamic locator indices
                    row_handles = page.query_selector_all("div[id^='cuotas-'], .cuotas")
                    print(f"DEBUG: Found {len(row_handles)} installment row handles")
                    
                    price_found = False
                    for row in row_handles:
                        try:
                            if not row.is_visible():
                                continue
                                
                            text = row.inner_text()
                            # print(f"DEBUG: Row text: {text[:30]}...")
                            
                            # Check if this row is for 12 installments
                            # Debug text to see what regex sees
                            # print(f"DEBUG: Checking row text: '{text}'")
                            
                            if not re.search(r"(?:^|\s|-)12(?:\s+|-|cuotas|pagos|sin|$)", text, re.IGNORECASE):
                                continue

                            print(f"DEBUG: Matched row for 12 installments: '{text}'")

                            # Click the row to verify/reveal price (required for La Anónima behavior)
                            
                            # Scroll into view to be safe
                            row.scroll_into_view_if_needed()
                            
                            # Use coordinate click for row too, as it's more robust against overlays
                            box = row.bounding_box()
                            if box:
                                # Click slightly offset from left to avoid potential bullets/icons
                                click_x = box['x'] + box['width'] * 0.5
                                click_y = box['y'] + box['height'] * 0.5
                                page.mouse.click(click_x, click_y)
                            else:
                                row.evaluate("node => node.click()")
                                
                            page.wait_for_timeout(1000) # Wait for expansion
                            
                            # Re-read text from the SAME handle
                            text = row.inner_text()
                            print(f"DEBUG: Post-click text: '{text}'")
                            
                            # Regex specific for price
                            match = re.search(r'\$\s*([\d\.]+,\d{2})', text)
                            if match:
                                prices[price_key] = match.group(0)
                                print(f"DEBUG: Found price for {price_key}: {match.group(0)}")
                                price_found = True
                                break
                            else:
                                # Fallback: look for price in child elements explicitly if text extraction failed
                                # Sometimes the price is in a span with class 'precio' or 'monto' inside properly
                                price_child = row.query_selector(".precio, .monto, strong, .total")
                                if price_child:
                                    child_text = price_child.inner_text()
                                    match_child = re.search(r'\$\s*([\d\.]+,\d{2})', child_text)
                                    if match_child:
                                        prices[price_key] = match_child.group(0)
                                        print(f"DEBUG: Found price (child scan) for {price_key}: {match_child.group(0)}")
                                        price_found = True
                                        break
                                else:
                                    print("DEBUG: Price regex failed and no price child found. Trying OCR...")
                                    # FALLBACK: Use OCR to extract price from screenshot
                                    if ocr_helper.ocr_available:
                                        try:
                                            ocr_price = ocr_helper.extract_price_from_element(page, row)
                                            if ocr_price:
                                                prices[price_key] = ocr_price
                                                print(f"DEBUG: Found price via OCR for {price_key}: {ocr_price}")
                                                price_found = True
                                                break
                                            else:
                                                print("DEBUG: OCR failed to extract price")
                                        except Exception as ocr_err:
                                            print(f"DEBUG: OCR extraction error: {ocr_err}")
                                    else:
                                        print("DEBUG: OCR not available")
                                
                        except Exception as row_err:
                            print(f"DEBUG: Error iterating row: {row_err}")
                            continue

                    if not price_found:
                         print(f"DEBUG: Price not found for {price_key}. Available rows:")
                         # Re-query to be sure
                         debug_rows = page.query_selector_all("div[id^='cuotas-'], .cuotas")
                         for dr in debug_rows:
                             try:
                                print(f"   -> {dr.inner_text().strip()}")
                             except:
                                pass

                except Exception as e:
                    print(f"DEBUG: Error processing card {keywords[0]}: {e}")
                    pass

            # Close modal
            close_btn = page.query_selector(".close-button, .cerrar-modal, button[aria-label='Cerrar']")
            if close_btn and close_btn.is_visible():
                close_btn.click()
            else:
                page.keyboard.press("Escape")

        except Exception as e:
            print(f"DEBUG: Error in installment extraction: {e}")
            pass
            
        return prices

    @staticmethod
    def extract_product_links(page):
        links = []
        try:
            # Selectors for product cards
            product_els = page.query_selector_all(".producto-item a[href*='/art_']")
            for el in product_els:
                href = el.get_attribute("href")
                if href:
                    if not href.startswith("http"):
                        from config import Config
                        href = Config.BASE_URL + href
                    if href not in links:
                        links.append(href)
        except Exception as e:
            print(f"Error extracting links: {e}")
        return links
