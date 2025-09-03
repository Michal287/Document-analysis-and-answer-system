# Personalizowany system analizy dokumentów i wyszukiwania odpowiedzi

## Opis projektu
Projekt przedstawia system umożliwiający analizę dokumentów i udzielanie odpowiedzi na pytania z wykorzystaniem **zaawansowanych modeli językowych**.  
Celem było stworzenie rozwiązania działającego w środowisku lokalnym, bez konieczności korzystania z usług zewnętrznych, z zachowaniem bezpieczeństwa danych i pełnej kontroli nad procesem przetwarzania.

System integruje trzy kluczowe komponenty:
- **LLM**: [PLLuM](https://huggingface.co/clarin-pl) – polskojęzyczny model językowy do generowania odpowiedzi.
- **RAG**: [Qdrant](https://qdrant.tech) – wektorowa baza danych umożliwiająca przechowywanie i wyszukiwanie kontekstów.
- **OCR**: [DocTR](https://github.com/mindee/doctr) – biblioteka do optycznego rozpoznawania tekstu w dokumentach graficznych (PDF, obrazy).

## Architektura
1. **Warstwa OCR** – przetwarzanie dokumentów graficznych i ekstrakcja tekstu przy użyciu DocTR.  
2. **Warstwa RAG** – podział dokumentów na fragmenty, obliczanie ich wektorowych reprezentacji i zapis w Qdrant.  
3. **Warstwa LLM** – generowanie odpowiedzi przez model PLLuM w oparciu o kontekst zwrócony z bazy.  

## Funkcjonalności
- Ładowanie dokumentów tekstowych i graficznych.
- Automatyczne rozpoznawanie tekstu (OCR).
- Wyszukiwanie kontekstów istotnych dla zapytania użytkownika (RAG).
- Generowanie odpowiedzi w języku polskim przy użyciu LLM.
- Działanie w trybie lokalnym (bez wysyłania danych do chmury).

## Wymagania
- Python 3.10+
- [FastAPI](https://fastapi.tiangolo.com/) – warstwa API
- [Qdrant](https://qdrant.tech) – baza wektorowa (lokalna lub w kontenerze Docker)
- [DocTR](https://github.com/mindee/doctr) – OCR
- [Transformers](https://huggingface.co/docs/transformers/) – obsługa modeli LLM

## Uruchomienie

1. Utwórz wirtualne środowisko i zainstaluj zależności:
```bash
python -m venv .venv
source .venv/bin/activate   # Linux / Mac
.venv\Scripts\activate      # Windows
pip install -r requirements.txt

2. W katalogu app utwórz plik .env i dodaj w nim:
```bash
HUGGINGFACE_TOKEN=<TOKEN Z HUGGING FACE>
```

3. Uruchom aplikację FastAPI:
```bash
uvicorn app.main:app --reload
```

