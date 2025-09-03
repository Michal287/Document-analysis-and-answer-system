import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, TextStreamer, TextIteratorStreamer
from huggingface_hub import login
from app.settings import HF_TOKEN
from app.llm.rag import retrieve_context, retrieve_context_with_sources
import threading
import asyncio

if HF_TOKEN:
    login(HF_TOKEN)
else:
    raise EnvironmentError("HUGGINGFACE_TOKEN nie ustawiony w .env")


class LLMInference:
    def __init__(self, use_rag: bool = True):
        self.use_rag = use_rag
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        model_name = "CYFRAGOVPL/Llama-PLLuM-8B-chat"
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model = AutoModelForCausalLM.from_pretrained(model_name,
            torch_dtype=torch.bfloat16,
            device_map={"": 0}
        )

    def _build_prompt(self, query: str):
        if self.use_rag:
            context = retrieve_context(query)
            return (
                f"{context}\n"
                f"Pytanie: {query}\n"
                f"Odpowiedź (tylko na to pytanie, bez kontynuacji rozmowy):\n"
            )
        return query

    def _build_prompt_with_sources(self, query: str):
        documents, sources = retrieve_context_with_sources(query)

        numbered_docs = ""
        for idx, doc in enumerate(documents):
            numbered_docs += f"Dokument: {idx}\n{doc}\n"

        prompt = (
            "Numerowana lista dokumentów jest poniżej:\n"
            "---------------------\n"
            f"{numbered_docs}"
            "---------------------\n"
            "Odpowiedz na pytanie użytkownika wykorzystując tylko informacje znajdujące się w dokumentach, a nie wcześniejszą wiedzę.\n\n"
            f"Pytanie: {query}"
        )

        return prompt, sources

    def generate_stream(self, query: str):
        if self.use_rag:
            prompt, sources = self._build_prompt_with_sources(query)
        else:
            prompt = self._build_prompt(query)
            sources = []

        inputs = self.tokenizer(prompt,
                                return_tensors='pt',
                                truncation=True,
                                max_length=4096,
                                padding=True).to(self.device)

        streamer = TextIteratorStreamer(self.tokenizer, skip_special_tokens=True)

        def run_generation():
            with torch.no_grad():
                self.model.generate(
                    input_ids=inputs["input_ids"],
                    attention_mask=inputs["attention_mask"],
                    streamer=streamer,
                    max_new_tokens=512,        
                    do_sample=True,
                    temperature=0.3, 
                    top_k=50,
                    top_p=0.9,
                    pad_token_id=self.tokenizer.pad_token_id
                )

        generation_thread = threading.Thread(target=run_generation)
        generation_thread.start()

        async def async_stream():
            buffer = ""
            prompt_len = len(prompt)
            first = True

            for token in streamer:
                buffer += token
                if first and len(buffer) <= prompt_len:
                    continue
                elif first:
                    first = False
                    yield buffer[prompt_len:]
                else:
                    yield token
                await asyncio.sleep(0)

        unique_sources = list({s['filename']: s for s in sources}.values())
        return async_stream(), unique_sources
