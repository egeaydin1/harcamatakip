import re
import os
from typing import Dict, Optional

try:
    from google.cloud import vision
    GOOGLE_VISION_AVAILABLE = True
except ImportError:
    GOOGLE_VISION_AVAILABLE = False

try:
    import pytesseract
    from PIL import Image
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

import config


class OCRReader:
    def __init__(self):
        self.use_google_vision = GOOGLE_VISION_AVAILABLE and config.GOOGLE_VISION_KEY
        if self.use_google_vision:
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = config.GOOGLE_VISION_KEY
            self.client = vision.ImageAnnotatorClient()
        elif TESSERACT_AVAILABLE:
            self.use_tesseract = True
        else:
            raise Exception("OCR yöntemi bulunamadı. Google Vision veya Tesseract gerekli.")

    def read_receipt(self, image_path: str) -> Dict[str, Optional[str]]:
        """
        Fiş fotoğrafından metin çıkar ve tutar/yer bilgisi bul
        Returns: {'text': str, 'amount': float, 'location': str}
        """
        try:
            # OCR ile metni oku
            if self.use_google_vision:
                text = self._read_with_google_vision(image_path)
            else:
                text = self._read_with_tesseract(image_path)

            # Tutar ve yer bilgisini çıkar
            amount = self._extract_amount(text)
            location = self._extract_location(text)

            return {
                'text': text,
                'amount': amount,
                'location': location
            }
        except Exception as e:
            print(f"OCR hatası: {e}")
            return {
                'text': '',
                'amount': None,
                'location': None
            }

    def _read_with_google_vision(self, image_path: str) -> str:
        """Google Vision API ile OCR"""
        with open(image_path, 'rb') as image_file:
            content = image_file.read()

        image = vision.Image(content=content)
        response = self.client.text_detection(image=image)
        texts = response.text_annotations

        if texts:
            return texts[0].description
        return ""

    def _read_with_tesseract(self, image_path: str) -> str:
        """Tesseract ile OCR"""
        image = Image.open(image_path)
        # Türkçe dil desteği ile okuma
        text = pytesseract.image_to_string(image, lang='tur')
        return text

    def _extract_amount(self, text: str) -> Optional[float]:
        """Metinden tutar çıkar"""
        # Türk Lirası formatları: 123,45 TL, 123.45, 123,45, TOPLAM: 123,45
        patterns = [
            r'TOPLAM[\s:]*(\d+[.,]\d{2})',
            r'TOPLAM[\s:]*(\d+)',
            r'TOTAL[\s:]*(\d+[.,]\d{2})',
            r'(\d+[.,]\d{2})\s*TL',
            r'(\d+[.,]\d{2})\s*₺',
            r'(\d{1,3}(?:[.,]\d{3})*[.,]\d{2})',  # Büyük tutarlar
        ]

        amounts = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                # Virgülü noktaya çevir
                amount_str = match.replace(',', '.')
                try:
                    amount = float(amount_str)
                    if 0 < amount < 100000:  # Makul aralık
                        amounts.append(amount)
                except ValueError:
                    continue

        # En büyük tutarı döndür (genelde toplam en büyüktür)
        return max(amounts) if amounts else None

    def _extract_location(self, text: str) -> Optional[str]:
        """Metinden yer/mağaza bilgisi çıkar"""
        # İlk 5 satırı kontrol et (genelde firma adı üstte)
        lines = text.split('\n')[:5]

        # Market zincirleri
        common_stores = [
            'MİGROS', 'BİM', 'A101', 'ŞOK', 'CARREFOUR', 'KIPA',
            'METRO', 'MAKRO', 'FILE', 'HAPPY CENTER', 'BAUHAUS',
            'TEKNOSA', 'MEDIA MARKT', 'DECATHLON', 'LC WAIKIKI',
            'DEFACTO', 'KOTON', 'MANGO', 'ZARA', 'H&M'
        ]

        # Satırlarda market ismi ara
        for line in lines:
            line_upper = line.strip().upper()
            for store in common_stores:
                if store in line_upper:
                    return store
            # Uzun ve anlamlı satırlar firma adı olabilir
            if 5 < len(line.strip()) < 50 and any(c.isalpha() for c in line):
                return line.strip()

        return None
