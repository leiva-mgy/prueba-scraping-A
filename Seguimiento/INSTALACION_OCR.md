# Guía de Instalación de OCR

## ⚠️ Nota Importante

La instalación de EasyOCR en Windows puede ser compleja debido a dependencias de compilación.
Por ahora, el scraper funciona **sin OCR** y extrae la mayoría de los precios correctamente.

## Opciones de Instalación

### Opción 1: Sin OCR (Recomendado por ahora)
El scraper funciona perfectamente sin OCR. La mayoría de los precios se extraen correctamente.

```bash
# No hacer nada, el scraper ya funciona
python corregir.py
```

### Opción 2: Instalar Tesseract + Pytesseract (Más simple)

1. Descargar e instalar Tesseract OCR:
   - Ir a: https://github.com/UB-Mannheim/tesseract/wiki
   - Descargar el instalador para Windows
   - Instalar en `C:\Program Files\Tesseract-OCR`

2. Agregar Tesseract al PATH o configurar en Python:
   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

3. Instalar pytesseract:
   ```bash
   python -m pip install pytesseract
   ```

### Opción 3: Instalar EasyOCR (Requiere Visual C++)

1. Instalar Visual Studio Build Tools:
   - Ir a: https://visualstudio.microsoft.com/downloads/
   - Descargar "Build Tools for Visual Studio"
   - Instalar con "Desktop development with C++"

2. Instalar EasyOCR:
   ```bash
   python -m pip install easyocr
   ```

## Estado Actual

✅ **Pillow instalado** - Listo para procesar imágenes
⚠️ **OCR no disponible** - No es crítico, el scraper funciona sin él

## Recomendación

Por ahora, **usa el scraper sin OCR**. Los selectores HTML mejorados extraen la mayoría de los precios correctamente. Si encuentras productos específicos con N/A persistente, podemos:

1. Analizar manualmente esos productos
2. Mejorar los selectores HTML para esos casos específicos
3. Considerar OCR solo si es absolutamente necesario

## Verificar Estado

```bash
python test_ocr.py
```

Salida esperada:
```
⚠️  OCR no disponible
El scraper funcionará normalmente, pero algunos precios
pueden quedar como 'N/A' si la estructura HTML es inusual.
```

Esto es **normal y aceptable** por ahora.
