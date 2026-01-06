import re

class OCRHelper:
    """Helper class for OCR-based price extraction as fallback"""
    
    def __init__(self):
        self.ocr_available = False
        self.ocr_engine = None
        self._init_ocr()
    
    def _init_ocr(self):
        """Initialize OCR engine (try multiple options)"""
        # Try EasyOCR first
        try:
            import easyocr
            self.ocr_engine = easyocr.Reader(['es', 'en'], gpu=False)
            self.ocr_available = True
            self.engine_type = 'easyocr'
            print("DEBUG: EasyOCR initialized successfully")
            return
        except Exception as e:
            print(f"DEBUG: EasyOCR not available: {e}")
        
        # Try Pytesseract
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
            self.ocr_engine = pytesseract
            self.ocr_available = True
            self.engine_type = 'pytesseract'
            print("DEBUG: Pytesseract initialized successfully")
            return
        except Exception as e:
            print(f"DEBUG: Pytesseract not available: {e}")
        
        # Try PaddleOCR
        try:
            from paddleocr import PaddleOCR
            self.ocr_engine = PaddleOCR(use_angle_cls=True, lang='es', show_log=False)
            self.ocr_available = True
            self.engine_type = 'paddleocr'
            print("DEBUG: PaddleOCR initialized successfully")
            return
        except Exception as e:
            print(f"DEBUG: PaddleOCR not available: {e}")
        
        print("DEBUG: No OCR engine available. Install one of: easyocr, pytesseract, paddleocr")
        self.ocr_available = False
    
    def extract_price_from_screenshot(self, screenshot_bytes):
        """
        Extract price from screenshot using OCR
        
        Args:
            screenshot_bytes: bytes of PNG screenshot
            
        Returns:
            str: Extracted price in format "$ X.XXX,XX" or None
        """
        if not self.ocr_available:
            print("DEBUG: OCR not available, skipping")
            return None
        
        try:
            # Import PIL here to avoid errors if not installed
            from PIL import Image
            import io
            
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(screenshot_bytes))
            
            # Extract text using appropriate engine
            if self.engine_type == 'easyocr':
                results = self.ocr_engine.readtext(image)
                text = ' '.join([result[1] for result in results])
            elif self.engine_type == 'pytesseract':
                text = self.ocr_engine.image_to_string(image, lang='spa')
            elif self.engine_type == 'paddleocr':
                results = self.ocr_engine.ocr(screenshot_bytes, cls=True)
                if results and results[0]:
                    text = ' '.join([line[1][0] for line in results[0]])
                else:
                    text = ""
            else:
                return None
            
            print(f"DEBUG: OCR extracted text: {text}")
            
            # Look for price patterns
            patterns = [
                r'\$\s*([\d\.]+,\d{2})',  # $ 1.234,56
                r'([\d\.]+,\d{2})',        # 1.234,56
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    price = match.group(0)
                    if not price.startswith('$'):
                        price = '$ ' + price
                    elif not price.startswith('$ '):
                        price = price.replace('$', '$ ')
                    
                    print(f"DEBUG: OCR found price: {price}")
                    return price
            
            print("DEBUG: No price pattern found in OCR text")
            return None
            
        except Exception as e:
            print(f"DEBUG: Error in OCR extraction: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def extract_price_from_element(self, page, element):
        """
        Take screenshot of element and extract price using OCR
        
        Args:
            page: Playwright page object
            element: Playwright element handle
            
        Returns:
            str: Extracted price or None
        """
        if not self.ocr_available:
            return None
        
        try:
            screenshot_bytes = element.screenshot()
            return self.extract_price_from_screenshot(screenshot_bytes)
        except Exception as e:
            print(f"DEBUG: Error taking element screenshot: {e}")
            return None
