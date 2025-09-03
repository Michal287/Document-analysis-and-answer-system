from fastapi import APIRouter, Request, UploadFile, File, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import os
from uuid import uuid4

from ..database import get_db
from ..settings import TEMPLATES_DIR, STATIC_DIR
from ..models.documents import Document  # zakładamy model SQLAlchemy

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from app.llm.rag import ingest_docx_to_qdrant, ingest_image_to_qdrant

router = APIRouter(prefix="/documents", tags=["documents"])
templates = Jinja2Templates(directory=TEMPLATES_DIR)

UPLOAD_DIR = os.path.join(STATIC_DIR, "uploaded_files")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.get("/", name="documents")
def documents_page(request: Request, db: Session = Depends(get_db)):
    documents = db.query(Document).order_by(Document.created_at.desc()).all()
    return templates.TemplateResponse(
        "documents.html",
        {"request": request, "documents": documents}
    )
    
from fastapi.responses import RedirectResponse
from starlette.status import HTTP_303_SEE_OTHER
from app.llm.rag import delete_from_qdrant_by_filename

@router.post("/delete/{doc_id}", name="delete_document")
def delete_document(doc_id: int, db: Session = Depends(get_db)):
    # Znajdź dokument w bazie
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Dokument nie istnieje")

    # Usuń plik z dysku
    file_path = os.path.join(STATIC_DIR, doc.file_path.strip("/"))
    filename_only = os.path.basename(file_path)

    if os.path.exists(file_path):
        os.remove(file_path)

    # Usuń dane z Qdrant
    delete_from_qdrant_by_filename(filename_only)

    # Usuń rekord z bazy danych
    db.delete(doc)
    db.commit()

    # Przekieruj na listę dokumentów
    return RedirectResponse(url="/documents", status_code=HTTP_303_SEE_OTHER)

@router.post("/upload")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        print("📥 Plik:", file.filename)
        allowed_ext = [".docx", ".doc", ".pdf", ".jpg", ".jpeg", ".png"]
        name, ext = os.path.splitext(file.filename)
        ext = ext.lower()

        if ext not in allowed_ext:
            raise HTTPException(status_code=400, detail="Obsługiwane formaty: .docx, .doc, .pdf, .jpg, .jpeg, .png")

        filename = f"{name}_{uuid4()}{ext}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        print("📁 Zapisuję plik do:", file_path)

        with open(file_path, "wb") as f:
            f.write(await file.read())

        # Zapis do bazy
        doc = Document(filename=file.filename, file_path=f"/uploads/{filename}")
        db.add(doc)
        db.commit()
        print("✅ Plik zapisany w bazie.")

        # Ingest do RAG
        if ext in [".docx", ".doc"]:
            print("📚 Wysyłam do RAG (docx)")
            ingest_docx_to_qdrant(file_path)
            msg = "Plik DOCX zapisany i dodany do RAG."
        elif ext in [".jpg", ".jpeg", ".png"]:
            print("🖼️ Wysyłam do RAG (obraz)")
            ingest_image_to_qdrant(file_path)
            msg = "Obraz zapisany, przetworzony przez OCR i dodany do RAG."
        elif ext == ".pdf":
            raise HTTPException(status_code=501, detail="Obsługa PDF jeszcze niezaimplementowana")

        return {
            "file_path": f"/uploads/{filename}",
            "message": msg
        }

    except Exception as e:
        print("❌ Błąd:", e)
        raise HTTPException(status_code=500, detail=f"Błąd podczas przetwarzania dokumentu: {e}")