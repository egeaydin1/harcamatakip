#!/bin/bash

# Veritabanı kontrolü ve oluşturma
if [ ! -f /app/data/harcama_takip.db ]; then
    echo "Veritabanı oluşturuluyor..."
    python -c "from database.db import init_db; init_db()"
fi

# Receipts klasörü kontrolü
mkdir -p /app/receipts

# Uygulamayı başlat
echo "Uygulama başlatılıyor..."
exec "$@"
