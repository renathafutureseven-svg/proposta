# debug_ocr.py
import sys
import re

# Cole o texto EXATO que está vindo do seu OCR
ocr_text = """44.646.299/0001-21
MATRIZ
COMPROVANTE DE INSCRIÇÃO E DE SITUAÇÃO CADASTRAL
DATA DE ABERTURA
21/12/2021
NOME EMPRESARIAL
ALEXANDRE DE ARAUJO CARNEIRO
TÍTULO DO ESTABELECIMENTO (NOME DE FANTASIA)
UNIAGRO
PORTE
EPP
SITUAÇÃO CADASTRAL
ATIVA
ENDEREÇO ELETRÔNICO
EFICAZCONTABILIDADE6@GMAIL.COM
TELEFONE
(34) 9964-6435
MUNICÍPIO
SANTA JULIANA
UF
MG
LOGRADOURO
R ASSIS JAMAL
NÚMERO
318
BAIRRO/DISTRITO
ZELANDIA
CEP
38.175-000"""

print("="*70)
print("DIAGNÓSTICO COMPLETO DO TEXTO OCR")
print("="*70)

print("\n1️⃣ TEXTO COMPLETO (com quebras de linha):")
print("-"*50)
print(repr(ocr_text))
print("-"*50)

print("\n2️⃣ TEXTO LINHA POR LINHA:")
print("-"*50)
for i, line in enumerate(ocr_text.split('\n')):
    print(f"  Linha {i:02d}: '{line}'")
print("-"*50)

print("\n3️⃣ BUSCANDO CAMPOS ESPECÍFICOS:")
print("-"*50)

# Busca RAZÃO SOCIAL
match = re.search(r"NOME EMPRESARIAL\s*\n\s*([^\n]+)", ocr_text)
if match:
    print(f"  ✅ RAZÃO SOCIAL: '{match.group(1).strip()}'")
else:
    print(f"  ❌ RAZÃO SOCIAL: NÃO ENCONTRADO")

# Busca NOME FANTASIA
match = re.search(r"(?:TÍTULO DO ESTABELECIMENTO|NOME DE FANTASIA)[^\n]*\n\s*([^\n]+)", ocr_text)
if match:
    print(f"  ✅ NOME FANTASIA: '{match.group(1).strip()}'")
else:
    print(f"  ❌ NOME FANTASIA: NÃO ENCONTRADO")

# Busca PORTE
match = re.search(r"PORTE\s*\n\s*([A-Z]{2,3})", ocr_text)
if match:
    print(f"  ✅ PORTE: '{match.group(1).strip()}'")
else:
    print(f"  ❌ PORTE: NÃO ENCONTRADO")

# Busca SITUAÇÃO
match = re.search(r"SITUAÇÃO CADASTRAL\s*\n\s*([A-Z]+)", ocr_text)
if match:
    print(f"  ✅ SITUAÇÃO: '{match.group(1).strip()}'")
else:
    print(f"  ❌ SITUAÇÃO: NÃO ENCONTRADO")

# Busca MUNICÍPIO
match = re.search(r"MUNICÍPIO\s*\n\s*([^\n]+)", ocr_text)
if match:
    print(f"  ✅ MUNICÍPIO: '{match.group(1).strip()}'")
else:
    print(f"  ❌ MUNICÍPIO: NÃO ENCONTRADO")

# Busca UF
match = re.search(r"UF\s*\n\s*([A-Z]{2})", ocr_text)
if match:
    print(f"  ✅ UF: '{match.group(1).strip()}'")
else:
    print(f"  ❌ UF: NÃO ENCONTRADO")

# Busca TELEFONE
match = re.search(r"TELEFONE\s*\n\s*\(?(\d{2})\)?\s*(\d{4,5})-?(\d{4})", ocr_text)
if match:
    print(f"  ✅ TELEFONE: '({match.group(1)}) {match.group(2)}-{match.group(3)}'")
else:
    print(f"  ❌ TELEFONE: NÃO ENCONTRADO")

# Busca LOGRADOURO
match = re.search(r"LOGRADOURO\s*\n\s*([^\n]+)", ocr_text)
if match:
    print(f"  ✅ LOGRADOURO: '{match.group(1).strip()}'")
else:
    print(f"  ❌ LOGRADOURO: NÃO ENCONTRADO")

# Busca NÚMERO
match = re.search(r"NÚMERO\s*\n\s*(\d+)", ocr_text)
if match:
    print(f"  ✅ NÚMERO: '{match.group(1).strip()}'")
else:
    print(f"  ❌ NÚMERO: NÃO ENCONTRADO")

# Busca BAIRRO
match = re.search(r"BAIRRO/DISTRITO\s*\n\s*([^\n]+)", ocr_text)
if match:
    print(f"  ✅ BAIRRO: '{match.group(1).strip()}'")
else:
    print(f"  ❌ BAIRRO: NÃO ENCONTRADO")

# Busca CEP
match = re.search(r"CEP\s*\n\s*(\d{5}-\d{3})", ocr_text)
if match:
    print(f"  ✅ CEP: '{match.group(1).strip()}'")
else:
    print(f"  ❌ CEP: NÃO ENCONTRADO")

print("\n" + "="*70)
print("✅ DIAGNÓSTICO CONCLUÍDO")
print("="*70)