from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from fastapi.templating import Jinja2Templates
from app.llm.inference import LLMInference

router = APIRouter(prefix="/chat", tags=["chat"])
templates = Jinja2Templates(directory="app/templates")
llm = LLMInference(use_rag=True)

@router.get("/", name="chat")
def chat(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request})

@router.post("/ask-stream")
async def ask_stream(request: Request):
    data = await request.json()
    query = data.get("question", "")
    print(f"💬 Otrzymano zapytanie: {query}")

    stream, sources = llm.generate_stream(query)

    async def generate():
        async for chunk in stream:
            print(f"📤 {chunk}", end="", flush=True)
            yield chunk
        
        yield "\n\n--- ŹRÓDŁA ---\n"
        for source in sources:
            yield f"📄 {source['filename']}\n"

    return StreamingResponse(generate(), media_type="text/plain")
