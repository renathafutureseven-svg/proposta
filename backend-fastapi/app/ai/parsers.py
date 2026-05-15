# app/ai/parsers.py

import re
from typing import Optional, Dict, Any


def clean_text(text: str) -> str:
    """
    Limpa caracteres inválidos do OCR
    """
    if not text:
        return ""

    text = text.replace("\x00", " ")
    text = re.sub(r"\s+", " ", text)
    
    return text.strip()


def extract_cpf(text: str) -> Optional[str]:
    """
    Extrai CPF
    """
    if not text:
        return None

    patterns = [
        r"\d{3}\.\d{3}\.\d{3}-\d{2}",
        r"\d{11}",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            cpf = match.group(0)
            if len(cpf) == 11 and "." not in cpf:
                return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
            return cpf

    return None


def extract_cnpj(text: str) -> Optional[str]:
    """
    Extrai CNPJ
    """
    if not text:
        return None

    patterns = [
        r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}",
        r"\d{14}",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            cnpj = match.group(0)
            if len(cnpj) == 14 and "." not in cnpj:
                return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
            return cnpj

    return None


def extract_rg(text: str) -> Optional[str]:
    """
    Extrai RG
    """
    if not text:
        return None

    patterns = [
        r"\d{2}\.\d{3}\.\d{3}-\d",
        r"\d{9}",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)

    return None


def extract_email(text: str) -> Optional[str]:
    """
    Extrai email
    """
    if not text:
        return None

    match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    if match:
        return match.group(0)

    return None


def extract_phone(text: str) -> Optional[str]:
    """
    Extrai telefone brasileiro
    """
    if not text:
        return None

    patterns = [
        r"\(?\d{2}\)?\s?\d{4,5}-?\d{4}",
        r"\d{2}\s\d{4,5}\s\d{4}",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            phone = match.group(0)
            digits = re.sub(r'\D', '', phone)
            if len(digits) == 10:
                return f"({digits[:2]}) {digits[2:6]}-{digits[6:]}"
            elif len(digits) == 11:
                return f"({digits[:2]}) {digits[2:7]}-{digits[7:]}"
            return phone

    return None


def extract_name(text: str) -> Optional[str]:
    """
    Tenta detectar nome (apenas para documentos de pessoa física)
    """
    if not text:
        return None

    lines = text.split("\n")
    
    for line in lines:
        line = line.strip()
        
        if len(line) < 5:
            continue
        
        if line.replace(".", "").replace("-", "").replace("/", "").isdigit():
            continue
        
        words = line.split()
        
        if len(words) >= 2:
            name_words = 0
            for w in words[:3]:
                clean_w = re.sub(r'[^a-zA-ZÀ-Úà-ú]', '', w)
                if len(clean_w) > 2 and clean_w.isalpha():
                    name_words += 1
            
            if name_words >= 2:
                return line

    return None


def extract_birth_date(text: str) -> Optional[str]:
    """
    Extrai data nascimento
    """
    if not text:
        return None

    patterns = [
        r"\d{2}/\d{2}/\d{4}",
        r"\d{2}-\d{2}-\d{4}",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)

    return None


def extract_cnpj_card_data(text: str) -> Dict[str, Any]:
    """
    Parser específico para Cartão CNPJ - CORRIGIDO baseado no diagnóstico
    """
    if not text:
        return {}
    
    result = {
        "cnpj": None,
        "razao_social": None,
        "nome_fantasia": None,
        "data_abertura": None,
        "porte": None,
        "atividade_principal": None,
        "natureza_juridica": None,
        "logradouro": None,
        "numero": None,
        "cep": None,
        "bairro": None,
        "municipio": None,
        "uf": None,
        "email": None,
        "telefone": None,
        "situacao_cadastral": None,
    }
    
    # Divide em linhas para facilitar
    lines = text.split('\n')
    
    # Percorre as linhas procurando os padrões
    for i, line in enumerate(lines):
        line_clean = line.strip()
        line_upper = line_clean.upper()
        
        # CNPJ
        if not result["cnpj"]:
            cnpj_match = re.search(r"\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}", line_clean)
            if cnpj_match:
                result["cnpj"] = cnpj_match.group(0)
        
        # RAZÃO SOCIAL (próxima linha após "NOME EMPRESARIAL")
        if line_upper == "NOME EMPRESARIAL" and i + 1 < len(lines):
            razao_val = lines[i + 1].strip()
            # Ignora se for texto muito longo ou com palavras do documento
            if len(razao_val) < 100 and not "CADASTRO" in razao_val.upper():
                result["razao_social"] = razao_val
        
        # NOME FANTASIA (próxima linha após "TÍTULO DO ESTABELECIMENTO (NOME DE FANTASIA)")
        if "TÍTULO DO ESTABELECIMENTO" in line_upper or line_upper == "NOME DE FANTASIA":
            if i + 1 < len(lines):
                fantasia_val = lines[i + 1].strip()
                if len(fantasia_val) < 50:
                    result["nome_fantasia"] = fantasia_val
        
        # DATA ABERTURA (próxima linha após "DATA DE ABERTURA")
        if line_upper == "DATA DE ABERTURA" and i + 1 < len(lines):
            result["data_abertura"] = lines[i + 1].strip()
        
        # PORTE (próxima linha após "PORTE")
        if line_upper == "PORTE" and i + 1 < len(lines):
            result["porte"] = lines[i + 1].strip()
        
        # SITUAÇÃO CADASTRAL (próxima linha após "SITUAÇÃO CADASTRAL")
        if "SITUAÇÃO CADASTRAL" in line_upper and i + 1 < len(lines):
            situacao_val = lines[i + 1].strip()
            # Ignora se for "DATA" (evita confusão)
            if situacao_val.upper() != "DATA" and len(situacao_val) < 20:
                result["situacao_cadastral"] = situacao_val
        
        # EMAIL (próxima linha após "ENDEREÇO ELETRÔNICO")
        if "ENDEREÇO ELETRÔNICO" in line_upper or line_upper == "ENDEREÇO ELETRÔNICO":
            if i + 1 < len(lines):
                email_val = lines[i + 1].strip()
                if "@" in email_val:
                    result["email"] = email_val
        
        # TELEFONE (próxima linha após "TELEFONE")
        if line_upper == "TELEFONE" and i + 1 < len(lines):
            telefone_val = lines[i + 1].strip()
            # Extrai e formata
            tel_match = re.search(r"\(?(\d{2})\)?\s*(\d{4,5})-?(\d{4})", telefone_val)
            if tel_match:
                result["telefone"] = f"({tel_match.group(1)}) {tel_match.group(2)}-{tel_match.group(3)}"
        
        # MUNICÍPIO (próxima linha após "MUNICÍPIO")
        if "MUNICÍPIO" in line_upper and i + 1 < len(lines):
            municipio_val = lines[i + 1].strip()
            if len(municipio_val) < 50:
                result["municipio"] = municipio_val
        
        # UF (próxima linha após "UF")
        if line_upper == "UF" and i + 1 < len(lines):
            uf_val = lines[i + 1].strip()
            if len(uf_val) == 2:
                result["uf"] = uf_val
        
        # LOGRADOURO (próxima linha após "LOGRADOURO")
        if line_upper == "LOGRADOURO" and i + 1 < len(lines):
            result["logradouro"] = lines[i + 1].strip()
        
        # NÚMERO (próxima linha após "NÚMERO")
        if line_upper == "NÚMERO" and i + 1 < len(lines):
            result["numero"] = lines[i + 1].strip()
        
        # BAIRRO (próxima linha após "BAIRRO/DISTRITO")
        if "BAIRRO/DISTRITO" in line_upper or line_upper == "BAIRRO/DISTRITO":
            if i + 1 < len(lines):
                result["bairro"] = lines[i + 1].strip()
        
        # CEP (próxima linha após "CEP")
        if line_upper == "CEP" and i + 1 < len(lines):
            cep_val = lines[i + 1].strip()
            # Formata CEP se necessário
            if len(cep_val) == 8 and "-" not in cep_val:
                result["cep"] = f"{cep_val[:5]}-{cep_val[5:]}"
            else:
                result["cep"] = cep_val
    
    return result


def parse_document(text: str) -> Dict[str, Any]:
    """
    Parser geral - detecta tipo e extrai dados
    """
    if not text:
        return {}
    
    text_upper = text.upper()
    
    # Detecta se é Cartão CNPJ
    if "COMPROVANTE DE INSCRIÇÃO" in text_upper or "SITUAÇÃO CADASTRAL" in text_upper or "NOME EMPRESARIAL" in text_upper:
        card_data = extract_cnpj_card_data(text)
        
        # Monta endereço se disponível
        endereco = None
        if card_data.get("logradouro"):
            endereco = card_data["logradouro"]
            if card_data.get("numero"):
                endereco += f", {card_data['numero']}"
            if card_data.get("bairro"):
                endereco += f" - {card_data['bairro']}"
            if card_data.get("municipio"):
                endereco += f", {card_data['municipio']}"
            if card_data.get("uf"):
                endereco += f"-{card_data['uf']}"
        
        # CORRIGIDO: Para Cartão CNPJ, NÃO usar extract_name
        # O campo "name" deve ser a razão social, não o texto completo do OCR
        return {
            "name": card_data.get("razao_social"),  # ← Usa razão social, não OCR completo
            "cpf": None,
            "cnpj": card_data.get("cnpj"),
            "rg": None,
            "email": card_data.get("email"),
            "phone": card_data.get("telefone"),
            "birth_date": card_data.get("data_abertura"),
            "raw_text": text[:500],  # Limita para não enviar texto gigante
            "tipo_documento": "Cartão CNPJ",
            "razao_social": card_data.get("razao_social"),
            "nome_fantasia": card_data.get("nome_fantasia"),
            "endereco": endereco,
            "porte": card_data.get("porte"),
            "situacao_cadastral": card_data.get("situacao_cadastral"),
            "municipio": card_data.get("municipio"),
            "uf": card_data.get("uf"),
            "logradouro": card_data.get("logradouro"),
            "numero": card_data.get("numero"),
            "bairro": card_data.get("bairro"),
            "cep": card_data.get("cep"),
        }
    
    # Fallback para documentos comuns (RG, CPF, etc.)
    cleaned = clean_text(text)
    return {
        "name": extract_name(cleaned),
        "cpf": extract_cpf(cleaned),
        "cnpj": extract_cnpj(cleaned),
        "rg": extract_rg(cleaned),
        "email": extract_email(cleaned),
        "phone": extract_phone(cleaned),
        "birth_date": extract_birth_date(cleaned),
        "raw_text": cleaned[:500],
        "tipo_documento": None,
        "razao_social": None,
        "nome_fantasia": None,
        "endereco": None,
        "municipio": None,
        "uf": None,
    }