# Backend FastAPI - OCR + IA + Aprovação

Backend completo usando:
- FastAPI
- JWT
- PostgreSQL
- OCR
- IA
- Upload de arquivos
- Aprovação/Rejeição

## Instalação

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

app/
├── ai/
│   ├── service.py
│   ├── prompts.py
│   └── parsers.py
│
├── ocr/
│   ├── service.py
│   ├── pdf.py
│   └── image.py
│
├── proposals/
│   ├── routes.py
│   ├── service.py
│   └── schemas.py
│
├── auth/
├── emails/
├── manager/
├── uploads/
└── database/