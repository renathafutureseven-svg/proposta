# app/services/ocr.py

import pytesseract
from PIL import Image
import io


def extract_text(file_bytes: bytes, filename: str) -> str:
    try:
        image = Image.open(io.BytesIO(file_bytes))

        text = pytesseract.image_to_string(
            image,
            lang="por",
        )

        return text

    except Exception as e:
        return f"Erro OCR: {str(e)}"