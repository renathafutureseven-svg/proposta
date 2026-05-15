# app/ocr/pdf.py

from pdf2image import convert_from_bytes
import pytesseract
import os
from typing import List

# 🔧 CONFIGURAÇÃO DO TESSERACT
tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if os.path.exists(tesseract_path):
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
    print(f"✅ Tesseract encontrado em: {tesseract_path}")
else:
    print(f"❌ Tesseract NÃO encontrado em: {tesseract_path}")
    print("   Verifique se o Tesseract está instalado corretamente.")


def extract_text_from_pdf(
    file_bytes: bytes,
    lang: str = "por",
) -> str:
    """
    OCR em PDF multipágina
    """

    try:

        pages = convert_from_bytes(
            file_bytes,
            dpi=300,
        )

        full_text: List[str] = []

        for index, page in enumerate(pages):

            text = pytesseract.image_to_string(
                page,
                lang=lang,
            )

            full_text.append(
                f"\n--- PAGINA {index + 1} ---\n"
            )

            full_text.append(text)

        return "\n".join(full_text)

    except Exception as e:

        return f"Erro OCR PDF: {str(e)}"