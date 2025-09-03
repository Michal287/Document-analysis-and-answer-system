from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse

from .database import Base, engine

from app.routes import chat, documents


app = FastAPI()

# Baza danych
Base.metadata.create_all(bind=engine)

# Mount statycznych plików
app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.mount("/uploads", StaticFiles(directory="app/static/uploaded_files"), name="uploads")

# Rejestrujemy routery
app.include_router(chat.router)
app.include_router(documents.router)

# Szablony (jeśli chcesz używać np. w helperach globalnie)
templates = Jinja2Templates(directory="app/templates")

@app.get("/", include_in_schema=False)
def root_redirect():
    return RedirectResponse(url="/chat")

