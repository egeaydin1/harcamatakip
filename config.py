import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
ADMIN_CHAT_ID = os.getenv('ADMIN_CHAT_ID', '')

# OpenAI API
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

# Google Vision API (opsiyonel, yoksa Tesseract kullanılır)
GOOGLE_VISION_KEY = os.getenv('GOOGLE_VISION_KEY', '')

# Database
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///harcama_takip.db')

# Web Panel
PORT = int(os.getenv('PORT', 5000))
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-this')

# Kategoriler
CATEGORIES = [
    'market',
    'ulaşım',
    'sağlık',
    'giyim',
    'yemek',
    'fatura',
    'diğer'
]

# Varsayılan aylık bütçe (TL)
DEFAULT_MONTHLY_BUDGET = {
    'market': 5000,
    'ulaşım': 1000,
    'sağlık': 1000,
    'giyim': 1500,
    'yemek': 2000,
    'fatura': 2000,
    'diğer': 1000
}
