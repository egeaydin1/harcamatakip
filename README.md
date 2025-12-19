# 💰 Harcama Takip Sistemi

Anneniz için özel geliştirilmiş, Türkçe Telegram bot ve web dashboard ile harcama takip sistemi.

## 🎯 Özellikler

### Telegram Bot
- 📸 Fiş fotoğrafı ile otomatik harcama kaydı (OCR)
- 🤖 AI destekli otomatik kategorizasyon
- 💬 Türkçe kullanıcı dostu arayüz
- 📊 Anlık bütçe durumu kontrolü
- ⚠️ Bütçe aşımı uyarıları
- 📱 Kategori bazlı harcama listeleme

### Web Dashboard
- 📈 İnteraktif grafikler (Chart.js)
- 🗂️ Tüm harcamaları görüntüleme ve filtreleme
- ✏️ Manuel harcama ekleme/düzenleme/silme
- 💼 Kategori bazlı bütçe yönetimi
- 📥 CSV export özelliği
- 📱 Responsive mobil uyumlu tasarım

### Kategoriler
- 🛒 Market
- 🚌 Ulaşım
- 💊 Sağlık
- 👔 Giyim
- 🍕 Yemek
- 📄 Fatura
- 📦 Diğer

## 🚀 Kurulum

> **ÖNERİLEN:** Coolify ile tek tık kurulum için [COOLIFY.md](COOLIFY.md) dosyasına bakın! 🎯

### Kurulum Seçenekleri

1. **🔥 Coolify (Önerilen)** - Tek tık Docker kurulum ([Detaylı Anlatım](COOLIFY.md))
2. **🐳 Docker Compose** - Manuel Docker kurulum
3. **🐍 Python** - Klasik Python kurulum

---

## 🔥 Coolify Kurulum (En Kolay - Önerilen)

**3 Adımda Kurulum:**

1. Coolify'da yeni Docker Compose projesi oluşturun
2. Bu repo'yu bağlayın veya `docker-compose.yml` dosyasını kopyalayın
3. Environment variables ekleyin ve Deploy edin!

**Detaylı anlatım için:** [COOLIFY.md](COOLIFY.md)

---

## 🐳 Docker Compose Kurulum

### 1. Gereksinimler
```bash
Docker & Docker Compose
Telegram Bot Token
```

### 2. Repo'yu Klonlayın
```bash
git clone <your-repo-url>
cd harcamatakip
```

### 3. Environment Dosyası Oluşturun
`.env.example` dosyasını `.env` olarak kopyalayın ve gerekli bilgileri doldurun:

```bash
cp .env.example .env
```

**Gerekli Environment Variables:**
```
TELEGRAM_BOT_TOKEN=your_bot_token_here
ADMIN_CHAT_ID=your_telegram_chat_id
OPENAI_API_KEY=your_openai_key (opsiyonel)
GOOGLE_VISION_KEY=credentials.json (opsiyonel)
DATABASE_URL=sqlite:///harcama_takip.db
PORT=5000
SECRET_KEY=random-secret-key
```

#### Telegram Bot Token Alma:
1. Telegram'da [@BotFather](https://t.me/botfather) ile konuşun
2. `/newbot` komutunu gönderin
3. Bot için isim ve kullanıcı adı belirleyin
4. Aldığınız token'ı `.env` dosyasına ekleyin

#### Chat ID Bulma:
1. [@userinfobot](https://t.me/userinfobot) ile konuşun
2. Size gönderilen ID'yi `.env` dosyasına ekleyin

### 4. Docker Compose ile Başlatın
```bash
docker-compose up -d
```

### 5. Logları Kontrol Edin
```bash
docker-compose logs -f
```

**Web Dashboard:** `http://localhost:5000`

### 6. Durdurma/Yeniden Başlatma
```bash
docker-compose down        # Durdur
docker-compose up -d       # Başlat
docker-compose restart     # Yeniden başlat
```

---

## 🐍 Python Kurulum (Klasik Yöntem)

### 1. Gereksinimler
```bash
Python 3.11+
Telegram Bot Token
```

### 2. Bağımlılıkları Yükle
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
`.env.example` dosyasını `.env` olarak kopyalayın ve gerekli bilgileri doldurun.

### 4. Veritabanını Oluştur
```bash
python -c "from database.db import init_db; init_db()"
```

### 5. Telegram Bot'u Başlat
```bash
python -m bot.bot
```

### 6. Web Dashboard'u Başlat (ayrı terminal)
```bash
python web/app.py
```

Web dashboard: `http://localhost:5000`

## 🔧 OCR Seçenekleri

### Tesseract (Ücretsiz)
```bash
# macOS
brew install tesseract tesseract-lang

# Ubuntu/Debian
sudo apt-get install tesseract-ocr tesseract-ocr-tur

# Windows
# https://github.com/UB-Mannheim/tesseract/wiki adresinden indirin
```

### Google Vision API (Daha iyi sonuçlar)
1. [Google Cloud Console](https://console.cloud.google.com/) hesabı oluşturun
2. Vision API'yi etkinleştirin
3. Service Account oluşturup JSON credential dosyasını indirin
4. `.env` dosyasına credential yolunu ekleyin

## 📱 Telegram Bot Komutları

- `/basla` - Botu başlat ve kayıt ol
- `/butce` - Aylık bütçe durumunu göster
- `/market` - Market harcamalarını listele
- `/ulasim` - Ulaşım harcamalarını listele
- `/saglik` - Sağlık harcamalarını listele
- `/giyim` - Giyim harcamalarını listele
- `/yemek` - Yemek harcamalarını listele
- `/fatura` - Fatura harcamalarını listele
- `/diger` - Diğer harcamaları listele
- `/ozet` - Aylık toplam özet
- `/yardim` - Yardım mesajı

### Fiş Gönderme
Fişin fotoğrafını çekin ve bota gönderin. Bot:
1. Fişi OCR ile okuyacak
2. Tutar ve yer bilgisini çıkaracak
3. AI ile kategoriyi belirleyecek
4. Onayınızı isteyecek
5. Onaylandıktan sonra kaydedecek
6. Kalan bütçeyi bildirecek

## 🌐 Railway Deployment

### 1. Railway Hesabı
[Railway.app](https://railway.app) üzerinden hesap oluşturun.

### 2. Proje Oluştur
```bash
# Railway CLI kur
npm i -g @railway/cli

# Login
railway login

# Proje oluştur
railway init

# Environment variables ekle
railway variables set TELEGRAM_BOT_TOKEN=your_token
railway variables set ADMIN_CHAT_ID=your_chat_id
railway variables set OPENAI_API_KEY=your_key
railway variables set SECRET_KEY=random_secret
railway variables set PORT=5000
```

### 3. Deploy
```bash
git add .
git commit -m "Initial commit"
railway up
```

### 4. Web ve Bot Process
Railway dashboard'da:
- `web` process: Web dashboard
- `bot` process: Telegram bot

Her ikisini de aktif edin.

## 📂 Dosya Yapısı

```
harcamatakip/
├── bot/
│   ├── bot.py              # Telegram bot ana dosyası
│   ├── ocr.py              # OCR modülü
│   └── ai_categorize.py    # AI kategorizasyon
├── web/
│   ├── app.py              # Flask web uygulaması
│   ├── templates/          # HTML şablonları
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── expenses.html
│   │   ├── add_expense.html
│   │   ├── edit_expense.html
│   │   └── budgets.html
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
├── database/
│   ├── models.py           # Veritabanı modelleri
│   └── db.py               # Veritabanı yönetimi
├── config.py               # Konfigürasyon
├── requirements.txt        # Python bağımlılıkları
├── Procfile               # Railway deployment
├── runtime.txt            # Python versiyonu
├── .env.example           # Environment değişkenleri örneği
├── .gitignore
└── README.md
```

## 🛠️ Teknik Detaylar

### Teknolojiler
- **Backend**: Python 3.11
- **Bot Framework**: python-telegram-bot
- **Web Framework**: Flask
- **Database**: SQLite (geliştirme), PostgreSQL (production için önerilebilir)
- **ORM**: SQLAlchemy
- **OCR**: Google Vision API / Tesseract
- **AI**: OpenAI GPT-3.5
- **Charts**: Chart.js
- **Deployment**: Railway

### Veritabanı Yapısı
- `users` - Kullanıcı bilgileri
- `categories` - Harcama kategorileri
- `expenses` - Harcama kayıtları
- `budgets` - Aylık bütçe limitleri

## 🔒 Güvenlik

- Environment variables ile hassas bilgi yönetimi
- `.gitignore` ile credential dosyalarının korunması
- Flask secret key ile oturum güvenliği

## 📝 Notlar

- **OCR Kalitesi**: Fişlerin net ve düz çekilmesi OCR doğruluğunu artırır
- **AI Kategorizasyon**: OpenAI API key olmadan da kural tabanlı sistem çalışır
- **Bütçe**: Her kategori için ayrı aylık bütçe belirlenebilir
- **Çoklu Kullanıcı**: Sistem çoklu kullanıcıyı destekler, her kullanıcı kendi harcamalarını görür

## 🆘 Sorun Giderme

### OCR Çalışmıyor
- Tesseract yüklü mü kontrol edin: `tesseract --version`
- Türkçe dil paketi yüklü mü kontrol edin
- Google Vision kullanıyorsanız credential doğru mu kontrol edin

### Bot Yanıt Vermiyor
- Bot token doğru mu kontrol edin
- Bot başlatıldı mı kontrol edin: `ps aux | grep bot.py`

### Database Hatası
- `init_db()` çalıştırıldı mı kontrol edin
- DATABASE_URL doğru mu kontrol edin

## 📞 Destek

Sorun yaşarsanız veya öneriniz varsa issue açabilirsiniz.

## 📄 Lisans

Bu proje anneniz için özel olarak geliştirilmiştir.

---

**Geliştirici Notu**: Bu sistem özellikle kullanıcı dostu olacak şekilde Türkçe tasarlanmıştır. Fiş fotoğrafı gönderme, otomatik kategorizasyon ve bütçe takibi ile harcama yönetimi çok kolay hale gelmiştir. 🚀
