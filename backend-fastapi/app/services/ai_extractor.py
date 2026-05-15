import json
import os
import cohere

api_key = os.getenv("COHERE_API_KEY")

if not api_key:
    raise RuntimeError("COHERE_API_KEY não configurada no ambiente")

co = cohere.Client(api_key)


def safe_json_loads(text: str):
    try:
        return json.loads(text)
    except:
        import re

        match = re.search(r"\{.*\}", text, re.DOTALL)

        if match:
            try:
                return json.loads(match.group(0))
            except:
                pass

    return None


def extract_proposal_data(text: str):

    prompt = f"""
Você é um extrator de dados de documentos brasileiros.

REGRAS OBRIGATÓRIAS:
- Retorne APENAS JSON válido
- NÃO use markdown
- NÃO explique nada
- NÃO inclua texto fora do JSON

FORMATO EXATO:
{{
  "nome": "",
  "cpf": "",
  "rg": "",
  "email": "",
  "telefone": "",
  "endereco": "",
  "razao_social": "",
  "cnpj": ""
}}

TEXTO OCR:
{text}
"""

    try:
        response = co.chat(
            model="command-r-plus",
            message=prompt,
            temperature=0.2,
        )

        content = response.text.strip()

        data = safe_json_loads(content)

        return {
            "success": True,
            "data": data,
            "raw": None if data else content,
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }