# app/ai/service.py
import json
import os
import re
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

_api_key = os.getenv("COHERE_API_KEY")

if not _api_key:
    raise RuntimeError("COHERE_API_KEY não encontrada. Defina-a no .env antes de iniciar.")

import cohere

# Importa seus parsers locais (mais confiáveis que regex solto!)
from app.ai.parsers import (
    extract_cpf as parser_extract_cpf,
    extract_cnpj as parser_extract_cnpj,
    extract_rg as parser_extract_rg,
    extract_name as parser_extract_name,
    extract_email as parser_extract_email,
    extract_phone as parser_extract_phone,
    extract_birth_date as parser_extract_birth_date,
    clean_text as parser_clean_text,
)

co = cohere.Client(_api_key)


def _safe_json(text: str) -> Optional[Dict]:
    """Tenta parsear JSON mesmo com lixo ao redor."""
    if not text:
        return None
    
    # Remove markdown code blocks
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    
    # Tenta direto
    try:
        return json.loads(text)
    except:
        pass
    
    # Procura o primeiro { ... } no texto
    match = re.search(r'\{[\s\S]*\}', text)
    if match:
        try:
            return json.loads(match.group(0))
        except:
            pass
    
    return None


def _clean_ocr_text(text: str, max_length: int = 3000) -> str:
    """Limpa e reduz o texto do OCR para a IA"""
    # Primeiro usa o clean_text do parsers.py
    text = parser_clean_text(text)
    
    # Separa em linhas e filtra as muito curtas ou só números
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        # Mantém linhas com conteúdo relevante
        if len(line) > 10 and not line.isdigit():
            # Remove linhas que são só pontuação
            if not re.match(r'^[\W_]+$', line):
                cleaned_lines.append(line)
    
    cleaned = ' '.join(cleaned_lines)
    # Remove múltiplos espaços
    cleaned = re.sub(r'\s+', ' ', cleaned)
    
    # Limita o tamanho
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    
    return cleaned


def _extract_fallback_data(text: str) -> Dict[str, Any]:
    """
    Usa os parsers locais como fallback (muito mais confiável que regex solto!)
    """
    return {
        "nome": parser_extract_name(text),
        "cpf": parser_extract_cpf(text),
        "cnpj": parser_extract_cnpj(text),
        "rg": parser_extract_rg(text),
        "data_nascimento": parser_extract_birth_date(text),
        "telefone": parser_extract_phone(text),
        "email": parser_extract_email(text),
        "endereco": None,
        "razao_social": None,
        "tipo_documento": None,
        "resumo": "Extraído via parsers locais (fallback)"
    }


# ── Análise principal melhorada ─────────────────────────────────────────
def analyze_document(text: str) -> dict:
    """
    Recebe texto extraído por OCR.
    Retorna dict com dados extraídos pela IA e por regex.
    Estratégia: AI primeiro, fallback parsers locais se falhar.
    """
    
    # Limpa o texto do OCR
    cleaned_text = _clean_ocr_text(text)
    
    # Extrai dados com parsers locais (sempre disponível e mais confiável)
    fallback_data = _extract_fallback_data(cleaned_text)
    
    # Verifica se o texto é muito curto
    if not cleaned_text or len(cleaned_text.strip()) < 30:
        return {
            "success": True,  # Mesmo curto, retorna o que temos
            "ai": fallback_data,
            "regex_data": fallback_data,
            "error": None,
            "raw": None,
            "note": "Texto OCR muito curto. Usando apenas parsers locais."
        }
    
    # Prepara prompt otimizado para a IA
    prompt = f"""Você é um especialista em extração de dados de documentos brasileiros (RG, CPF, CNH, Contratos, Comprovantes, Holerites, etc).

TAREFA: Extraia APENAS as informações presentes no documento. NÃO invente dados.

Documento OCR:
{cleaned_text}

REGRAS OBRIGATÓRIAS:
1. Retorne SOMENTE JSON válido, sem texto adicional
2. Use null para campos não encontrados
3. Mantenha a formatação original de CPF/CNPJ (pontos e traços)
4. Datas no formato DD/MM/AAAA
5. Telefones no formato (XX) XXXXX-XXXX

FORMATO EXATO (OBRIGATÓRIO):

{{
  "nome": "string ou null",
  "cpf": "string ou null (formato: 000.000.000-00)",
  "cnpj": "string ou null (formato: 00.000.000/0000-00)",
  "rg": "string ou null",
  "data_nascimento": "string ou null (formato: DD/MM/AAAA)",
  "telefone": "string ou null (formato: (XX) XXXXX-XXXX)",
  "email": "string ou null",
  "endereco": "string ou null",
  "razao_social": "string ou null (nome da empresa, se houver)",
  "tipo_documento": "string ou null (ex: RG, CPF, CNH, Contrato Social, Comprovante de Residência)",
  "resumo": "Descrição curta do documento (máx 100 caracteres)"
}}

Agora, extraia os dados do documento acima. Lembre-se: APENAS JSON, sem texto adicional."""

    try:
        response = co.chat(
            model="command-r-plus",
            message=prompt,
            temperature=0.1,  # Mais baixo para respostas mais consistentes
            max_tokens=800,
        )
        
        raw = response.text.strip()
        ai_json = _safe_json(raw)
        
        if ai_json and isinstance(ai_json, dict):
            # Mescla dados da IA com fallback (IA tem prioridade)
            merged_data = {**fallback_data, **ai_json}
            
            # Garante que CPF e CNPJ estejam no formato correto (se vieram sem formatação)
            if merged_data.get("cpf") and len(merged_data["cpf"]) == 11 and "." not in merged_data["cpf"]:
                cpf_val = merged_data["cpf"]
                merged_data["cpf"] = f"{cpf_val[:3]}.{cpf_val[3:6]}.{cpf_val[6:9]}-{cpf_val[9:]}"
            
            if merged_data.get("cnpj") and len(merged_data["cnpj"]) == 14 and "." not in merged_data["cnpj"]:
                cnpj_val = merged_data["cnpj"]
                merged_data["cnpj"] = f"{cnpj_val[:2]}.{cnpj_val[2:5]}.{cnpj_val[5:8]}/{cnpj_val[8:12]}-{cnpj_val[12:]}"
            
            # Verifica se IA realmente extraiu algo útil
            ai_extracted_something = any(
                v is not None and v != "" and v != "null"
                for k, v in ai_json.items()
                if k not in ["resumo", "tipo_documento"]
            )
            
            return {
                "success": True,
                "ai": merged_data,
                "regex_data": fallback_data,
                "error": None,
                "raw": None,
                "note": "IA extraiu dados com sucesso" if ai_extracted_something else "IA executou mas não encontrou dados adicionais",
            }
        else:
            # Se IA falhou, retorna dados do fallback
            return {
                "success": True,  # Ainda é um sucesso, pois temos dados dos parsers
                "ai": fallback_data,
                "regex_data": fallback_data,
                "error": f"IA não retornou JSON válido. Resposta: {raw[:200]}...",
                "raw": raw,
                "note": "Usando parsers locais (fallback) pois IA falhou",
            }
            
    except Exception as e:
        return {
            "success": True,  # Ainda é um sucesso, pois temos dados dos parsers
            "ai": fallback_data,
            "regex_data": fallback_data,
            "error": f"Erro na chamada da IA: {str(e)}",
            "raw": None,
            "note": "Usando parsers locais (fallback) devido a erro na IA",
        }