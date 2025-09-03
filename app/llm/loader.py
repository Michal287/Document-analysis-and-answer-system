from docx import Document

def load_text_from_docx(docx_path):
    """
    Wczytuje tekst z dokumentu .docx i zwraca listę paragrafów.
    """
    doc = Document(docx_path)
    return [p.text.strip() for p in doc.paragraphs if p.text.strip()]

def split_into_chunks(paragraphs, max_words=128, overlap_words=30):
    """
    Dzieli listę paragrafów na chanki słów z nakładką.
    """
    words = []
    for p in paragraphs:
        words.extend(p.split())

    chunks = []
    start = 0
    while start < len(words):
        end = min(start + max_words, len(words))
        chunk = ' '.join(words[start:end])
        chunks.append(chunk)
        start += max_words - overlap_words  # nakładka

    return chunks
