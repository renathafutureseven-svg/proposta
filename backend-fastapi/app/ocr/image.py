# app/ocr/image.py

from PIL import Image, ImageEnhance, ImageFilter
import pytesseract
import io
import re
import os

# 🔧 CONFIGURAÇÃO DO TESSERACT
tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if os.path.exists(tesseract_path):
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
    print(f"✅ Tesseract encontrado em: {tesseract_path}")
else:
    print(f"❌ Tesseract NÃO encontrado em: {tesseract_path}")
    print("   Verifique se o Tesseract está instalado corretamente.")


def preprocess_image(image: Image.Image):
    """
    Melhora imagem antes OCR
    """

    # escala cinza
    image = image.convert("L")

    # contraste
    enhancer = ImageEnhance.Contrast(image)

    image = enhancer.enhance(2)

    # sharpen
    image = image.filter(
        ImageFilter.SHARPEN
    )

    return image


def clean_ocr_text(text: str):
    """
    Limpeza OCR
    """

    text = text.replace("\x0c", " ")

    text = re.sub(
        r"[ \t]+",
        " ",
        text,
    )

    text = re.sub(
        r"\n+",
        "\n",
        text,
    )

    return text.strip()


def extract_text_from_image(
    file_bytes: bytes,
    lang: str = "por",
):
    """
    OCR imagem
    """

    try:

        image = Image.open(
            io.BytesIO(file_bytes)
        )

        image = preprocess_image(
            image
        )

        text = pytesseract.image_to_string(
            image,
            lang=lang,
            config=(
                "--oem 3 "
                "--psm 6"
            ),
        )

        text = clean_ocr_text(text)

        return text

    except Exception as e:

        return (
            f"Erro OCR imagem: {str(e)}"
        )