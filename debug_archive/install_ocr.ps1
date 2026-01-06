# Instalación de dependencias OCR para el scraper

Write-Host "Instalando dependencias de OCR..." -ForegroundColor Green

# Instalar EasyOCR y Pillow
pip install easyocr Pillow

Write-Host "`nInstalación completada!" -ForegroundColor Green
Write-Host "El scraper ahora puede usar OCR como fallback cuando los selectores HTML fallen." -ForegroundColor Cyan
Write-Host "`nNota: La primera vez que uses OCR, EasyOCR descargará modelos (~100MB)." -ForegroundColor Yellow
