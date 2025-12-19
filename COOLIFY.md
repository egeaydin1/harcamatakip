# 🚀 Coolify ile Tek Tık Kurulum

Bu dosya, harcama takip sistemini Coolify üzerinden kendi sunucunuzda deploy etmeniz için hazırlanmıştır.

## 📋 Ön Hazırlık

### 1. Telegram Bot Token Alın
1. Telegram'da [@BotFather](https://t.me/botfather) ile konuşun
2. `/newbot` komutunu gönderin
3. Bot için isim ve kullanıcı adı belirleyin
4. Aldığınız **token**'ı not edin

### 2. Chat ID'nizi Öğrenin
1. [@userinfobot](https://t.me/userinfobot) ile konuşun
2. Size gönderilen **ID**'yi not edin

## 🎯 Coolify Kurulum (3 Adım)

### Adım 1: Yeni Proje Oluşturun

1. Coolify dashboard'unuza giriş yapın
2. **"+ New Resource"** butonuna tıklayın
3. **"Docker Compose"** seçeneğini seçin
4. Proje ismi: `harcama-takip`

### Adım 2: Docker Compose Yapılandırması

1. **"Docker Compose"** alanına bu repo'nun içindeki `docker-compose.yml` dosyasını kopyalayın
2. Veya Git Repository ile bağlayın:
   - Repository URL'nizi girin
   - Branch: `main`
   - Docker Compose Path: `docker-compose.yml`

### Adım 3: Environment Variables Ekleyin

Coolify'da **Environment** sekmesine gidin ve şu değişkenleri ekleyin:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
ADMIN_CHAT_ID=your_telegram_chat_id_here
SECRET_KEY=random-secret-key-buraya-rastgele-bir-key-girin
OPENAI_API_KEY=                    # Opsiyonel - boş bırakılabilir
GOOGLE_VISION_KEY=                 # Opsiyonel - boş bırakılabilir
```

**ÖNEMLİ:**
- `TELEGRAM_BOT_TOKEN`: BotFather'dan aldığınız token
- `ADMIN_CHAT_ID`: userinfobot'tan aldığınız ID
- `SECRET_KEY`: Rastgele güvenli bir anahtar (örn: `my-super-secret-key-2024`)

### Adım 4: Deploy Edin!

1. **"Save"** butonuna tıklayın
2. **"Deploy"** butonuna tıklayın
3. Coolify otomatik olarak:
   - Docker image'ı build edecek
   - Veritabanını oluşturacak
   - Bot ve Web servislerini başlatacak

## 🌐 Erişim

### Web Dashboard
- Coolify otomatik olarak bir domain oluşturacak
- Veya kendi domain'inizi bağlayabilirsiniz
- Örnek: `https://harcama.yourdomain.com`

### Telegram Bot
- Telegram'da botunuzu bulun
- `/basla` yazın
- Hemen kullanmaya başlayın!

## 📊 Port Ayarları

Coolify'da servisler için port ayarları:

- **Web Service**: Port `5000` (HTTP)
  - Coolify bu portu otomatik olarak reverse proxy ile yönlendirir
  - SSL/HTTPS otomatik olarak eklenir

## 💾 Volume (Kalıcı Depolama)

Docker Compose otomatik olarak şu volume'ları oluşturur:

```yaml
./data:/app/data          # Veritabanı burada
./receipts:/app/receipts  # Fiş fotoğrafları burada
```

Coolify bu volume'ları otomatik yönetir, veri kaybı olmaz.

## 🔧 Alternatif: Manuel Docker Kurulum

Eğer Coolify kullanmak istemezseniz, kendi sunucunuzda şöyle kurabilirsiniz:

### 1. Repo'yu Klonlayın
```bash
git clone <your-repo-url>
cd harcamatakip
```

### 2. .env Dosyası Oluşturun
```bash
cp .env.example .env
nano .env
```

Gerekli değerleri girin:
```env
TELEGRAM_BOT_TOKEN=your_token
ADMIN_CHAT_ID=your_chat_id
SECRET_KEY=random-secret-key
```

### 3. Docker Compose ile Başlatın
```bash
docker-compose up -d
```

### 4. Logları Kontrol Edin
```bash
docker-compose logs -f
```

### 5. Durdurma/Yeniden Başlatma
```bash
docker-compose down        # Durdur
docker-compose up -d       # Başlat
docker-compose restart     # Yeniden başlat
```

## 🔍 Sorun Giderme

### Bot Yanıt Vermiyor
```bash
# Logları kontrol edin
docker-compose logs bot

# Bot container'ını yeniden başlatın
docker-compose restart bot
```

### Web Dashboard Açılmıyor
```bash
# Logları kontrol edin
docker-compose logs web

# Web container'ını yeniden başlatın
docker-compose restart web
```

### Veritabanı Hatası
```bash
# Container içine girin ve veritabanını yeniden oluşturun
docker-compose exec web python -c "from database.db import init_db; init_db()"
```

### Tüm Sistemi Sıfırlama
```bash
docker-compose down -v     # Volume'ları da sil
rm -rf data/ receipts/     # Veri klasörlerini temizle
docker-compose up -d       # Yeniden başlat
```

## 📱 Coolify Özel Ayarlar

### Custom Domain Ekleme
1. Coolify dashboard'da projenize gidin
2. **"Domains"** sekmesine tıklayın
3. **"Add Domain"** butonuna tıklayın
4. Domain'inizi girin (örn: `harcama.example.com`)
5. DNS'inizi Coolify sunucu IP'nize yönlendirin (A kaydı)
6. Coolify otomatik SSL sertifikası ekler

### Healthcheck
Coolify otomatik healthcheck yapar. İsterseniz özel healthcheck ekleyebilirsiniz:

```yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:5000"]
  interval: 30s
  timeout: 10s
  retries: 3
```

### Resource Limits
Coolify'da container'lar için CPU ve RAM limiti ayarlayabilirsiniz:

```yaml
deploy:
  resources:
    limits:
      cpus: '0.5'
      memory: 512M
```

## 🎉 Tamamlandı!

Artık sisteminiz çalışıyor!

- **Web Dashboard**: `https://your-domain.com`
- **Telegram Bot**: Telegram'da botunuzu bulun ve `/basla` yazın

## 💡 İpuçları

1. **Backup**: Coolify otomatik backup yapabilir, etkinleştirmeyi unutmayın
2. **Monitoring**: Coolify üzerinden CPU, RAM kullanımını izleyebilirsiniz
3. **Logs**: Coolify dashboard'dan canlı logları görebilirsiniz
4. **Updates**: Yeni versiyonlar için Coolify'da "Redeploy" butonuna tıklayın

## 🆘 Destek

Sorun yaşarsanız:
1. Coolify loglarını kontrol edin
2. `docker-compose logs` ile detaylı log alın
3. GitHub'da issue açın

---

**Kolay gelsin!** 🚀
