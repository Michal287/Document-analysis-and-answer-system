import os
import uuid
from typing import List, Tuple

from docx import Document
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from doctr.io import DocumentFile
from doctr.models import ocr_predictor

collection_name = "database"
qdrant = QdrantClient(path="storage/qdrant_database")
embedder = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

ocr_model = ocr_predictor(pretrained=True)

def load_text_from_docx(path: str) -> List[str]:
    doc = Document(path)
    return [p.text.strip() for p in doc.paragraphs if p.text.strip()]


def split_into_chunks(paragraphs: List[str], max_words: int = 256, overlap_words: int = 30) -> List[str]:
    chunks = []
    current_chunk = []
    current_length = 0

    for paragraph in paragraphs:
        words = paragraph.split()
        while words:
            remaining = max_words - current_length
            current_chunk.extend(words[:remaining])
            current_length = len(current_chunk)

            if current_length >= max_words:
                chunk_text = " ".join(current_chunk)
                chunks.append(chunk_text)
                current_chunk = current_chunk[-overlap_words:]
                current_length = len(current_chunk)
            words = words[remaining:]

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks

from qdrant_client.models import Filter, FieldCondition, MatchValue

def delete_from_qdrant_by_filename(filename: str):
    """Usuwa punkty z Qdrant, które mają payload.filename == filename"""
    if not qdrant.collection_exists(collection_name=collection_name):
        return

    qdrant.delete(
        collection_name=collection_name,
        points_selector=Filter(
            must=[
                FieldCondition(
                    key="filename",
                    match=MatchValue(value=filename)
                )
            ]
        )
    )

def ingest_docx_to_qdrant(file_path: str):
    paragraphs = load_text_from_docx(file_path)
    chunks = split_into_chunks(paragraphs)
    vectors = embedder.encode(chunks).tolist()

    if not qdrant.collection_exists(collection_name=collection_name):
        qdrant.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE)
        )

    points = [
        PointStruct(
            id=str(uuid.uuid4()),
            vector=vec,
            payload={"text": chunk, "filename": os.path.basename(file_path)}
        )
        for chunk, vec in zip(chunks, vectors)
    ]

    qdrant.upsert(collection_name=collection_name, points=points)


def retrieve_context(query: str, top_k: int = 3) -> str:
    query_vector = embedder.encode([query])[0].tolist()
    search_results = qdrant.search(
        collection_name=collection_name,
        query_vector=query_vector,
        limit=top_k
    )

    if not search_results:
        return "Brak kontekstu znalezionego w bazie."

    context = ""
    for hit in search_results:
        context += hit.payload['text'] + "\n\n"
    return context.strip()


def retrieve_context_with_sources(query: str, top_k: int = 3) -> Tuple[List[str], List[dict]]:
    query_vector = embedder.encode([query])[0].tolist()
    search_results = qdrant.search(
        collection_name=collection_name,
        query_vector=query_vector,
        limit=top_k
    )

    documents = []
    sources = []
    for hit in search_results:
        documents.append(hit.payload['text'])
        sources.append({
            "filename": hit.payload.get("filename", "unknown"),
            "id": hit.id,
            "score": hit.score
        })

    return documents, sources

def extract_text_from_doctr_result(result) -> List[str]:
    lines = []
    try:
        exported = result.export()
        for page in exported.get("pages", []):
            for block in page.get("blocks", []):
                for line in block.get("lines", []):
                    words = [word.get("value", "") for word in line.get("words", []) if "value" in word]
                    if words:
                        lines.append(" ".join(words))
    except Exception as e:
        print(f"❌ Błąd OCR: {e}")
    return lines

def ingest_image_to_qdrant(file_path: str):

    model = ocr_predictor(pretrained=True)
    doc = DocumentFile.from_images(file_path)
    result = model(doc)

    lines = extract_text_from_doctr_result(result)

    if not lines:
        raise ValueError("Nie udało się wyodrębnić żadnego tekstu z obrazu.")

    chunks = split_into_chunks(lines)
    vectors = embedder.encode(chunks).tolist()

    if not qdrant.collection_exists(collection_name=collection_name):
        qdrant.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE)
        )

    points = [
        PointStruct(
            id=str(uuid.uuid4()),
            vector=vec,
            payload={"text": chunk, "filename": os.path.basename(file_path)}
        )
        for chunk, vec in zip(chunks, vectors)
    ]

    qdrant.upsert(collection_name=collection_name, points=points)