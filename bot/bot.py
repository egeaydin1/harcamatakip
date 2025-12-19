import os
import logging
from datetime import datetime, timedelta
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from sqlalchemy import func, extract
import config
from database.db import get_session, init_db
from database.models import User, Expense, Category, Budget
from bot.ocr import OCRReader
from bot.ai_categorize import AICategorizor

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# OCR ve AI
ocr_reader = OCRReader()
ai_categorizer = AICategorizor()

# Geçici veri (fiş işleme için)
pending_receipts = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bot başlatma komutu"""
    session = get_session()
    try:
        telegram_id = str(update.effective_user.id)
        user = session.query(User).filter_by(telegram_id=telegram_id).first()

        if not user:
            # Yeni kullanıcı oluştur
            user = User(
                telegram_id=telegram_id,
                username=update.effective_user.username,
                first_name=update.effective_user.first_name
            )
            session.add(user)

            # Varsayılan bütçeleri oluştur
            current_month = datetime.now().month
            current_year = datetime.now().year

            for category_name, limit in config.DEFAULT_MONTHLY_BUDGET.items():
                category = session.query(Category).filter_by(name=category_name).first()
                if category:
                    budget = Budget(
                        user_id=user.id,
                        category_id=category.id,
                        monthly_limit=limit,
                        month=current_month,
                        year=current_year
                    )
                    session.add(budget)

            session.commit()

        welcome_message = f"""
👋 Merhaba {update.effective_user.first_name}!

Ben harcama takip botunuz. Size nasıl yardımcı olabilirim:

📸 Fiş fotoğrafı gönderin - Otomatik kaydedilir
💰 /butce - Aylık bütçenizi görün
🛒 /market - Market harcamalarını listele
📊 /ozet - Bu ayki toplam harcama
❓ /yardim - Tüm komutlar

Hadi başlayalım! 🚀
"""
        await update.message.reply_text(welcome_message)

    finally:
        session.close()


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Yardım komutu"""
    help_text = """
📖 KOMUTLAR:

/basla - Botu başlat
/butce - Aylık bütçe durumu
/market - Market harcamaları
/ulasim - Ulaşım harcamaları
/saglik - Sağlık harcamaları
/giyim - Giyim harcamaları
/yemek - Yemek harcamaları
/fatura - Fatura harcamaları
/diger - Diğer harcamalar
/ozet - Aylık toplam özet
/yardim - Bu mesaj

📸 FİŞ GÖNDERİMİ:
Fiş fotoğrafı gönderin, ben:
• Tutarı okuyacağım
• Yeri tespit edeceğim
• Kategoriyi belirleyeceğim
• Onayınızı isteyeceğim
• Kaydedip bütçeyi hesaplayacağım

🎯 İPUCU:
Fiş net ve düz olursa daha iyi okuyabilirim!
"""
    await update.message.reply_text(help_text)


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Fiş fotoğrafı işle"""
    await update.message.reply_text("📸 Fişinizi inceliyorum, lütfen bekleyin...")

    try:
        # Fotoğrafı indir
        photo = await update.message.photo[-1].get_file()
        photo_path = f"receipts/{update.effective_user.id}_{datetime.now().timestamp()}.jpg"
        os.makedirs('receipts', exist_ok=True)
        await photo.download_to_drive(photo_path)

        # OCR ile oku
        ocr_result = ocr_reader.read_receipt(photo_path)

        if not ocr_result['amount']:
            # OCR başarısız, manuel giriş iste
            await update.message.reply_text(
                "❌ Fişi okuyamadım. Lütfen tutarı manuel girin:\n"
                "Örnek: 125.50"
            )
            context.user_data['pending_receipt'] = {
                'photo_path': photo_path,
                'location': ocr_result['location'],
                'text': ocr_result['text']
            }
            return

        # AI ile kategori belirle
        category = ai_categorizer.categorize_expense(
            location=ocr_result['location'] or '',
            ocr_text=ocr_result['text']
        )

        # Onay için mesaj
        message = f"""
✅ Fiş okundu!

💰 Tutar: {ocr_result['amount']:.2f} TL
📍 Yer: {ocr_result['location'] or 'Belirtilmedi'}
📁 Kategori: {category}

Bilgiler doğru mu?
"""

        # Inline keyboard
        keyboard = [
            [
                InlineKeyboardButton("✅ Evet, Kaydet", callback_data=f"approve_{ocr_result['amount']}_{category}_{photo_path}"),
                InlineKeyboardButton("❌ İptal", callback_data="cancel")
            ],
            [InlineKeyboardButton("✏️ Düzenle", callback_data=f"edit_{ocr_result['amount']}_{category}_{photo_path}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # Geçici veriyi sakla
        pending_receipts[update.effective_user.id] = {
            'amount': ocr_result['amount'],
            'location': ocr_result['location'],
            'category': category,
            'photo_path': photo_path,
            'text': ocr_result['text']
        }

        await update.message.reply_text(message, reply_markup=reply_markup)

    except Exception as e:
        logger.error(f"Fiş işleme hatası: {e}")
        await update.message.reply_text(
            "❌ Bir hata oluştu. Lütfen tekrar deneyin veya manuel olarak girin."
        )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inline button callback"""
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "cancel":
        await query.edit_message_text("❌ İşlem iptal edildi.")
        return

    if data.startswith("approve_"):
        # Harcamayı kaydet
        parts = data.split('_', 3)
        amount = float(parts[1])
        category_name = parts[2]
        photo_path = parts[3]

        session = get_session()
        try:
            telegram_id = str(query.from_user.id)
            user = session.query(User).filter_by(telegram_id=telegram_id).first()
            category = session.query(Category).filter_by(name=category_name).first()

            receipt_data = pending_receipts.get(query.from_user.id, {})

            expense = Expense(
                user_id=user.id,
                category_id=category.id,
                amount=amount,
                location=receipt_data.get('location'),
                receipt_path=photo_path,
                receipt_text=receipt_data.get('text')
            )
            session.add(expense)
            session.commit()

            # Kalan bütçeyi hesapla
            remaining = calculate_remaining_budget(session, user.id, category.id)

            message = f"""
✅ Harcama kaydedildi!

💰 Tutar: {amount:.2f} TL
📁 Kategori: {category_name}
📊 Kalan Bütçe ({category_name}): {remaining:.2f} TL
"""

            # Bütçe aşımı uyarısı
            if remaining < 0:
                message += f"\n⚠️ DİKKAT: Bu kategoride bütçenizi {abs(remaining):.2f} TL aştınız!"

            await query.edit_message_text(message)

            # Geçici veriyi temizle
            if query.from_user.id in pending_receipts:
                del pending_receipts[query.from_user.id]

        finally:
            session.close()


def calculate_remaining_budget(session, user_id: int, category_id: int) -> float:
    """Kalan bütçeyi hesapla"""
    current_month = datetime.now().month
    current_year = datetime.now().year

    # Bu ayki bütçe
    budget = session.query(Budget).filter_by(
        user_id=user_id,
        category_id=category_id,
        month=current_month,
        year=current_year
    ).first()

    if not budget:
        return 0.0

    # Bu ayki harcamalar
    total_spent = session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == user_id,
        Expense.category_id == category_id,
        extract('month', Expense.date) == current_month,
        extract('year', Expense.date) == current_year
    ).scalar() or 0.0

    return budget.monthly_limit - total_spent


async def budget_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bütçe durumunu göster"""
    session = get_session()
    try:
        telegram_id = str(update.effective_user.id)
        user = session.query(User).filter_by(telegram_id=telegram_id).first()

        if not user:
            await update.message.reply_text("Lütfen önce /basla komutunu kullanın.")
            return

        current_month = datetime.now().month
        current_year = datetime.now().year

        message = f"📊 {datetime.now().strftime('%B %Y')} Bütçe Durumu\n\n"

        for category in session.query(Category).all():
            budget = session.query(Budget).filter_by(
                user_id=user.id,
                category_id=category.id,
                month=current_month,
                year=current_year
            ).first()

            if budget:
                total_spent = session.query(func.sum(Expense.amount)).filter(
                    Expense.user_id == user.id,
                    Expense.category_id == category.id,
                    extract('month', Expense.date) == current_month,
                    extract('year', Expense.date) == current_year
                ).scalar() or 0.0

                remaining = budget.monthly_limit - total_spent
                percentage = (total_spent / budget.monthly_limit * 100) if budget.monthly_limit > 0 else 0

                emoji = "🟢" if percentage < 70 else "🟡" if percentage < 100 else "🔴"

                message += f"{emoji} {category.name.upper()}\n"
                message += f"   Bütçe: {budget.monthly_limit:.2f} TL\n"
                message += f"   Harcanan: {total_spent:.2f} TL ({percentage:.1f}%)\n"
                message += f"   Kalan: {remaining:.2f} TL\n\n"

        await update.message.reply_text(message)

    finally:
        session.close()


async def category_expenses(update: Update, context: ContextTypes.DEFAULT_TYPE, category_name: str):
    """Kategori bazlı harcamaları listele"""
    session = get_session()
    try:
        telegram_id = str(update.effective_user.id)
        user = session.query(User).filter_by(telegram_id=telegram_id).first()

        if not user:
            await update.message.reply_text("Lütfen önce /basla komutunu kullanın.")
            return

        category = session.query(Category).filter_by(name=category_name).first()
        current_month = datetime.now().month
        current_year = datetime.now().year

        expenses = session.query(Expense).filter(
            Expense.user_id == user.id,
            Expense.category_id == category.id,
            extract('month', Expense.date) == current_month,
            extract('year', Expense.date) == current_year
        ).order_by(Expense.date.desc()).limit(10).all()

        if not expenses:
            await update.message.reply_text(f"Bu ay {category_name} kategorisinde harcama yok.")
            return

        total = sum(e.amount for e in expenses)
        message = f"🛒 {category_name.upper()} Harcamaları\n\n"

        for expense in expenses:
            date_str = expense.date.strftime('%d.%m')
            location = expense.location or 'Belirtilmedi'
            message += f"📍 {location}\n"
            message += f"   {date_str} - {expense.amount:.2f} TL\n\n"

        message += f"💰 Toplam: {total:.2f} TL"

        await update.message.reply_text(message)

    finally:
        session.close()


async def summary_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Aylık özet"""
    session = get_session()
    try:
        telegram_id = str(update.effective_user.id)
        user = session.query(User).filter_by(telegram_id=telegram_id).first()

        if not user:
            await update.message.reply_text("Lütfen önce /basla komutunu kullanın.")
            return

        current_month = datetime.now().month
        current_year = datetime.now().year

        total_spent = session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == user.id,
            extract('month', Expense.date) == current_month,
            extract('year', Expense.date) == current_year
        ).scalar() or 0.0

        total_budget = session.query(func.sum(Budget.monthly_limit)).filter(
            Budget.user_id == user.id,
            Budget.month == current_month,
            Budget.year == current_year
        ).scalar() or 0.0

        message = f"""
📊 {datetime.now().strftime('%B %Y')} ÖZETİ

💰 Toplam Harcama: {total_spent:.2f} TL
📈 Toplam Bütçe: {total_budget:.2f} TL
📉 Kalan: {total_budget - total_spent:.2f} TL

Detaylı bilgi için /butce komutunu kullanın.
"""

        await update.message.reply_text(message)

    finally:
        session.close()


def main():
    """Botu başlat"""
    # Veritabanını oluştur
    init_db()

    # Bot uygulaması
    application = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

    # Komut handler'ları
    application.add_handler(CommandHandler("basla", start))
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("yardim", help_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("butce", budget_command))
    application.add_handler(CommandHandler("ozet", summary_command))

    # Kategori komutları
    application.add_handler(CommandHandler("market", lambda u, c: category_expenses(u, c, "market")))
    application.add_handler(CommandHandler("ulasim", lambda u, c: category_expenses(u, c, "ulaşım")))
    application.add_handler(CommandHandler("saglik", lambda u, c: category_expenses(u, c, "sağlık")))
    application.add_handler(CommandHandler("giyim", lambda u, c: category_expenses(u, c, "giyim")))
    application.add_handler(CommandHandler("yemek", lambda u, c: category_expenses(u, c, "yemek")))
    application.add_handler(CommandHandler("fatura", lambda u, c: category_expenses(u, c, "fatura")))
    application.add_handler(CommandHandler("diger", lambda u, c: category_expenses(u, c, "diğer")))

    # Mesaj handler'ları
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(CallbackQueryHandler(button_callback))

    # Botu çalıştır
    logger.info("Bot başlatılıyor...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
