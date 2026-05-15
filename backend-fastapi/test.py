# test_final.py
import sys
sys.path.insert(0, '.')

from app.ai.parsers import parse_document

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

print("="*60)
print("TESTE FINAL - PARSER CORRIGIDO")
print("="*60)

result = parse_document(ocr_text)

print(f"\n📋 RESULTADO COMPLETO:")
print(f"  CNPJ: {result.get('cnpj')}")
print(f"  Razão Social: {result.get('razao_social')}")
print(f"  Nome Fantasia: {result.get('nome_fantasia')}")
print(f"  Email: {result.get('email')}")
print(f"  Telefone: {result.get('phone')}")
print(f"  Data Abertura: {result.get('birth_date')}")
print(f"  Situação: {result.get('situacao_cadastral')}")
print(f"  Porte: {result.get('porte')}")
print(f"  Cidade: {result.get('municipio')}")
print(f"  UF: {result.get('uf')}")
print(f"  Logradouro: {result.get('logradouro')}")
print(f"  Número: {result.get('numero')}")
print(f"  Bairro: {result.get('bairro')}")
print(f"  CEP: {result.get('cep')}")
print(f"  Endereço Completo: {result.get('endereco')}")