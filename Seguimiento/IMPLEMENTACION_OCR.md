# Implementación de OCR como Fallback - Resumen

## ✅ Archivos Creados/Modificados

### Nuevos Archivos:
1. **`ocr_helper.py`** - Clase helper para OCR con soporte para EasyOCR y Pytesseract
2. **`install_ocr.ps1`** - Script de instalación de dependencias OCR
3. **`README_OCR.md`** - Documentación completa del sistema OCR
4. **`test_ocr.py`** - Script de prueba para verificar disponibilidad de OCR

### Archivos Modificados:
1. **`parser.py`** - Integración de OCR como fallback en `extract_installment_prices()`
2. **`requirements.txt`** - Agregadas dependencias: `easyocr>=1.7.0` y `Pillow>=10.0.0`

## 🎯 Cómo Funciona

### Flujo de Extracción de Precios:

```
1. Intento con HTML/Texto
   ├─ Buscar precio en texto del elemento
   ├─ Buscar precio en elementos hijos (.precio, .monto, .total, strong)
   └─ Si falla ↓

2. Fallback con OCR (si está disponible)
   ├─ Tomar screenshot del elemento
   ├─ Usar EasyOCR para leer texto de la imagen
   ├─ Buscar patrones de precio ($ X.XXX,XX)
   └─ Retornar precio encontrado o N/A
```

## 📦 Instalación de OCR

### Opción 1: Script automático
```powershell
.\install_ocr.ps1
```

### Opción 2: Manual
```bash
pip install easyocr Pillow
```

## 🧪 Verificar Instalación

```bash
python test_ocr.py
```

Salida esperada:
- **Con OCR**: `✅ OCR disponible (Engine: easyocr)`
- **Sin OCR**: `⚠️ OCR no disponible` (el scraper funciona igual)

## 🚀 Uso

No requiere cambios en tu workflow. Simplemente ejecuta:

```bash
python corregir.py
```

El OCR se activará automáticamente cuando sea necesario.

### Logs de OCR:

```
DEBUG: Price regex failed and no price child found. Trying OCR...
DEBUG: EasyOCR initialized successfully
DEBUG: OCR extracted text: 12 - Cuotas fijas $ 1.234,56
DEBUG: Found price via OCR for p_visa_12: $ 1.234,56
```

## 💡 Ventajas

✅ **Automático** - Se activa solo cuando los selectores HTML fallan
✅ **Sin configuración** - EasyOCR no requiere Tesseract externo
✅ **Opcional** - El scraper funciona sin OCR (algunos precios pueden quedar N/A)
✅ **Robusto** - Maneja estructuras HTML inusuales
✅ **Multiidioma** - Soporta español e inglés

## ⚠️ Consideraciones

- **Primera ejecución**: EasyOCR descarga modelos (~100MB, solo una vez)
- **Rendimiento**: OCR es más lento que HTML parsing (solo se usa cuando es necesario)
- **Precisión**: OCR busca patrones como `$ 1.234,56`, `1.234,56`, `$1234,56`

## 🔧 Solución de Problemas

### OCR no se activa
- Verifica que esté instalado: `python test_ocr.py`
- Instala dependencias: `pip install easyocr Pillow`

### OCR muy lento en primera ejecución
- Normal. EasyOCR descarga modelos la primera vez (~100MB)
- Las siguientes ejecuciones serán más rápidas

### OCR no encuentra el precio
- Verifica el formato del precio en la página
- El OCR busca patrones específicos de precio argentino
- Puedes ver el texto extraído en los logs: `DEBUG: OCR extracted text: ...`

## 📊 Casos de Uso

El OCR es especialmente útil para:
- Productos con HTML dinámico generado por JavaScript
- Elementos con estructura DOM inusual
- Precios renderizados como imágenes (raro pero posible)
- Sitios con anti-scraping que modifican clases CSS

## 🎓 Ejemplo Real

Para el producto problemático (parlante Stromberg):
- **Antes**: `p_visa_12: N/A` (HTML parsing falla)
- **Después**: `p_visa_12: $ 13.169,98` (OCR extrae de screenshot)
