# ⚡ Hızlı Başlangıç - Coolify

## 📋 Ön Hazırlık (2 Dakika)

### 1. Telegram Bot Oluşturun
```
1. Telegram'da @BotFather arayın
2. /newbot yazın
3. Bot ismi: "Anne Harcama Bot"
4. Kullanıcı adı: "anne_harcama_bot" (veya benzeri)
5. Token'ı kopyalayın ve saklayın
```

### 2. Chat ID Bulun
```
1. Telegram'da @userinfobot arayın
2. Start'a basın
3. ID'nizi kopyalayın
```

---

## 🚀 Coolify Kurulum (5 Dakika)

### Adım 1: Proje Oluştur
1. Coolify paneline giriş yapın
2. **"+ New Resource"** → **"Docker Compose"**
3. Proje adı: `harcama-takip`

### Adım 2: Repository Bağlayın
**Seçenek A - Git Repository (Önerilen)**
```
Repository URL: <your-git-repo-url>
Branch: main
```

**Seçenek B - Manuel Docker Compose**
- `docker-compose.yml` dosyasını kopyalayıp yapıştırın

### Adım 3: Environment Variables
Coolify'da **Environment** sekmesine şu değişkenleri ekleyin:

```bash
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
ADMIN_CHAT_ID=123456789
SECRET_KEY=super-gizli-anahtar-buraya-random-yaz
```

### Adım 4: Deploy!
1. **"Save"** butonuna tıklayın
2. **"Deploy"** butonuna tıklayın
3. ☕ Kahve alın, 2-3 dakika sürer

---

## ✅ Tamamlandı!

### Web Dashboard
Coolify size otomatik bir URL verecek:
```
https://harcama-xxxxx.coolify.io
```

### Telegram Bot
1. Telegram'da botunuzu bulun
2. `/basla` yazın
3. 🎉 Kullanmaya başlayın!

---

## 📸 Nasıl Kullanılır?

### Fiş Gönderin
1. Marketten aldığınız fişin fotoğrafını çekin
2. Telegram'da bota gönderin
3. Bot:
   - Tutarı okuyacak
   - Yeri tespit edecek
   - Kategoriyi belirleyecek
   - Onayınızı isteyecek
4. ✅ butonuna basın
5. Kalan bütçenizi göreceksiniz!

### Komutlar
```
/basla   - Sisteme kayıt ol
/butce   - Aylık bütçe durumu
/market  - Market harcamaları
/ozet    - Aylık özet
/yardim  - Tüm komutlar
```

### Web Panel
- Tüm harcamaları görüntüleyin
- Grafiklerle analiz edin
- Bütçeleri yönetin
- CSV olarak indirin

---

## 🔧 Önemli Notlar

### OpenAI (Opsiyonel)
AI kategorizasyon için OpenAI API key ekleyebilirsiniz:
```bash
OPENAI_API_KEY=sk-...
```
Yoksa kural tabanlı sistem çalışır, sorun yok!

### Google Vision (Opsiyonel)
Daha iyi OCR için Google Vision kullanabilirsiniz.
Yoksa ücretsiz Tesseract kullanılır.

### Custom Domain
Coolify'da kendi domain'inizi bağlayabilirsiniz:
1. **Domains** → **Add Domain**
2. Domain'inizi girin: `harcama.example.com`
3. DNS A kaydı ekleyin
4. Coolify otomatik SSL ekler

---

## 🆘 Sorun mu Var?

### Bot yanıt vermiyor
```bash
# Coolify'da bot container loglarına bakın
# Veya container'ı restart edin
```

### Web açılmıyor
```bash
# Web container loglarını kontrol edin
# Port 5000 açık mı kontrol edin
```

### OCR çalışmıyor
- Fişi net ve düz çekin
- Işık iyi olsun
- Türkçe karakterler okunsun diye Türkçe dil paketi yüklü

### Veritabanı hatası
- Container'ı restart edin
- Volume'lar doğru bağlanmış mı kontrol edin

---

## 📞 İletişim

Sorun yaşarsanız:
1. Coolify loglarını kontrol edin
2. GitHub'da issue açın
3. Detaylı kurulum için `COOLIFY.md` dosyasına bakın

---

## 🎉 Başarılar!

Artık harcamalarınızı kolayca takip edebilirsiniz!

- 📸 Fiş fotoğrafı at → Otomatik kayıt
- 📊 Web panelinden analiz et
- 💰 Bütçeni takip et
- ⚠️ Aşımları gör

**Kolay gelsin!** 🚀
