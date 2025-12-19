FROM python:3.11-slim

# Tesseract, curl ve gerekli paketleri kur
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-tur \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Çalışma dizini
WORKDIR /app

# Requirements kopyala ve kur
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Proje dosyalarını kopyala
COPY . .

# Data ve receipts klasörleri
RUN mkdir -p /app/data /app/receipts

# Start script'i kopyala ve izin ver
COPY start.sh /app/start.sh
RUN chmod +x /app/start.sh

# Port
EXPOSE 5000

# Entrypoint
ENTRYPOINT ["/app/start.sh"]

# Varsayılan komut (Coolify'da override edilecek)
CMD ["python", "web/app.py"]
