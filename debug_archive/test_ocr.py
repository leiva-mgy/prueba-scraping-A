"""
Script de prueba para verificar la funcionalidad de OCR
"""
from ocr_helper import OCRHelper

def test_ocr_helper():
    print("=" * 60)
    print("PRUEBA DE OCR HELPER")
    print("=" * 60)
    
    # Inicializar helper
    helper = OCRHelper()
    
    # Verificar estado
    if helper.ocr_available:
        print(f"✅ OCR disponible (Engine: {helper.engine_type})")
        print("\nEl scraper usará OCR como fallback cuando sea necesario.")
    else:
        print("⚠️  OCR no disponible")
        print("\nEl scraper funcionará normalmente, pero algunos precios")
        print("pueden quedar como 'N/A' si la estructura HTML es inusual.")
        print("\nPara habilitar OCR, ejecuta:")
        print("  .\\install_ocr.ps1")
        print("o manualmente:")
        print("  pip install easyocr Pillow")
    
    print("=" * 60)

if __name__ == "__main__":
    test_ocr_helper()
