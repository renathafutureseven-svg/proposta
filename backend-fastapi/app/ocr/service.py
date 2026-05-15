# app/ocr/service.py

import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import io
import fitz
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


def preprocess_image(image: Image.Image) -> Image.Image:
    """Melhora a qualidade da imagem para OCR"""
    # Converte para escala de cinza
    image = image.convert('L')
    
    # Aumenta contraste
    enhancer = ImageEnhance.Contrast(image)
    image = enhancer.enhance(2.0)
    
    # Aumenta nitidez
    image = image.filter(ImageFilter.SHARPEN)
    
    # Redimensiona se for muito pequena
    width, height = image.size
    if width < 1000:
        scale = 1000 / width
        new_size = (int(width * scale), int(height * scale))
        image = image.resize(new_size, Image.Resampling.LANCZOS)
    
    return image


def clean_ocr_text(text: str) -> str:
    """Limpa o texto extraído pelo OCR"""
    # Remove caracteres especiais
    text = re.sub(r'[^\w\s@./\-\n:,()]', ' ', text)
    
    # Remove espaços extras
    text = re.sub(r'\s+', ' ', text)
    
    # Remove linhas muito curtas
    lines = text.split('\n')
    cleaned_lines = [line.strip() for line in lines if len(line.strip()) > 10]
    
    return '\n'.join(cleaned_lines)


def extract_text_pdf(file_bytes: bytes) -> str:
    """Extrai texto de PDF, tentando OCR se necessário"""
    try:
        # Tenta extrair texto direto primeiro
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = ""
        
        for page in doc:
            page_text = page.get_text()
            
            # Se não conseguiu extrair texto, faz OCR
            if not page_text.strip():
                pix = page.get_pixmap()
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                img = preprocess_image(img)
                page_text = pytesseract.image_to_string(img, lang='por')
            
            text += page_text + "\n"
        
        doc.close()
        return clean_ocr_text(text)
        
    except Exception as e:
        return f"Erro OCR PDF: {str(e)}"


def extract_text_image(file_bytes: bytes) -> str:
    """Extrai texto de imagem"""
    try:
        image = Image.open(io.BytesIO(file_bytes))
        image = preprocess_image(image)
        
        # Tenta diferentes configurações de PSM
        configs = [
            '--psm 6',  # Assume um único bloco de texto
            '--psm 4',  # Assume uma única coluna de texto
            '--psm 3',  # Automatico
        ]
        
        best_text = ""
        best_length = 0
        
        for config in configs:
            text = pytesseract.image_to_string(image, lang='por', config=config)
            cleaned = clean_ocr_text(text)
            if len(cleaned) > best_length:
                best_length = len(cleaned)
                best_text = cleaned
        
        return best_text
        
    except Exception as e:
        return f"Erro OCR imagem: {str(e)}"


def extract_text(file_bytes: bytes, filename: str) -> str:
    """Função principal de extração de texto"""
    filename_lower = filename.lower()
    
    if filename_lower.endswith('.pdf'):
        return extract_text_pdf(file_bytes)
    else:
        return extract_text_image(file_bytes)