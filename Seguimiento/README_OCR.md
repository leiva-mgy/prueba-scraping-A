# OCR Fallback para Extracción de Precios

## ¿Qué es esto?

El scraper ahora incluye un sistema de **fallback con OCR** (Reconocimiento Óptico de Caracteres) que se activa automáticamente cuando los selectores HTML normales no pueden extraer el precio de las cuotas.

## ¿Cómo funciona?

1. **Intento normal**: El scraper intenta extraer el precio usando selectores HTML y expresiones regulares.
2. **Fallback con OCR**: Si falla, toma una captura de pantalla del elemento y usa OCR para leer el precio de la imagen.

## Instalación

### Opción 1: Instalación automática (Recomendado)

```powershell
.\install_ocr.ps1
```

### Opción 2: Instalación manual

```bash
pip install easyocr Pillow
```

## Uso

No necesitas hacer nada especial. El OCR se activa automáticamente cuando es necesario:

```bash
python corregir.py
```

Si ves mensajes como:
- `DEBUG: EasyOCR initialized successfully` → OCR está disponible
- `DEBUG: OCR not available` → OCR no está instalado (opcional)
- `DEBUG: Found price via OCR for p_visa_12: $ 1.234,56` → OCR extrajo el precio exitosamente

## Ventajas

✅ **Sin configuración externa**: EasyOCR no requiere instalar Tesseract
✅ **Automático**: Se activa solo cuando es necesario
✅ **Robusto**: Funciona incluso con estructuras HTML complejas
✅ **Multiidioma**: Soporta español e inglés

## Notas

- **Primera ejecución**: EasyOCR descargará modelos de reconocimiento (~100MB). Esto solo ocurre una vez.
- **Rendimiento**: OCR es más lento que la extracción HTML, pero solo se usa cuando es necesario.
- **Opcional**: El scraper funciona sin OCR, pero algunos precios pueden quedar como "N/A".

## Solución de problemas

### "OCR not available"
Instala las dependencias:
```bash
pip install easyocr Pillow
```

### OCR muy lento
Es normal en la primera ejecución. Los modelos se descargan una sola vez.

### OCR no encuentra el precio
El OCR busca patrones como:
- `$ 1.234,56`
- `1.234,56`
- `$1234,56`

Si el formato es muy diferente, puede fallar.
