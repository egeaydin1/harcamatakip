import openai
import config
from typing import Optional

openai.api_key = config.OPENAI_API_KEY


class AICategorizor:
    def __init__(self):
        self.categories = config.CATEGORIES

    def categorize_expense(self, location: str, description: str = "", ocr_text: str = "") -> str:
        """
        AI ile harcama kategorisini belirle
        Returns: kategori adı
        """
        if not config.OPENAI_API_KEY:
            # API key yoksa basit kural tabanlı kategorizasyon
            return self._rule_based_categorize(location, description)

        try:
            # OpenAI ile kategorizasyon
            prompt = f"""Aşağıdaki harcama bilgilerine göre kategori belirle.
Sadece kategori adını döndür, başka açıklama yapma.

Kategoriler: {', '.join(self.categories)}

Yer: {location}
Açıklama: {description}
Fiş Metni: {ocr_text[:200] if ocr_text else ''}

Kategori:"""

            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Sen bir harcama kategorizasyon asistanısın. Sadece kategori adını döndür."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=20,
                temperature=0.3
            )

            category = response.choices[0].message.content.strip().lower()

            # Geçerli kategori kontrolü
            if category in self.categories:
                return category
            else:
                return self._rule_based_categorize(location, description)

        except Exception as e:
            print(f"AI kategorizasyon hatası: {e}")
            return self._rule_based_categorize(location, description)

    def _rule_based_categorize(self, location: str, description: str) -> str:
        """Basit kural tabanlı kategorizasyon (fallback)"""
        text = f"{location} {description}".lower()

        # Market
        markets = ['migros', 'bim', 'a101', 'şok', 'carrefour', 'market', 'bakkal', 'manav']
        if any(m in text for m in markets):
            return 'market'

        # Ulaşım
        transport = ['otobüs', 'metro', 'taksi', 'uber', 'bitaksi', 'benzin', 'akaryakıt', 'otopark', 'bilet']
        if any(t in text for t in transport):
            return 'ulaşım'

        # Sağlık
        health = ['eczane', 'hastane', 'doktor', 'klinik', 'sağlık', 'ilaç', 'aşı']
        if any(h in text for h in health):
            return 'sağlık'

        # Giyim
        clothing = ['zara', 'h&m', 'lc waikiki', 'koton', 'defacto', 'mango', 'giyim', 'ayakkabı']
        if any(c in text for c in clothing):
            return 'giyim'

        # Yemek
        food = ['restoran', 'kafe', 'cafe', 'pizza', 'burger', 'yemek', 'lokanta', 'restaurant']
        if any(f in text for f in food):
            return 'yemek'

        # Fatura
        bill = ['fatura', 'elektrik', 'su', 'doğalgaz', 'internet', 'telefon', 'kira']
        if any(b in text for b in bill):
            return 'fatura'

        # Varsayılan: diğer
        return 'diğer'
