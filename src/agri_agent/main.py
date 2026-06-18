import argparse
import json
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

from .agent import LocalAgriAgent

MODEL_PATH_DEFAULT = "./models/ggml-model.bin"
KNOWLEDGE_PATH_DEFAULT = "./data/local_knowledge.json"

# Global variables to store CLI arguments for the API
_backend = "llama-cpp"
_model_path = MODEL_PATH_DEFAULT

app = FastAPI(title="North Gujarat Agri Agent")


class QueryRequest(BaseModel):
    question: str
    backend: Optional[str] = None
    model_path: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str


@app.post("/query", response_model=QueryResponse)
def query_endpoint(request: QueryRequest) -> QueryResponse:
    backend = request.backend or _backend
    model_path = request.model_path or _model_path
    agent = LocalAgriAgent(
        knowledge_path=KNOWLEDGE_PATH_DEFAULT,
        model_path=model_path,
        backend=backend,
    )
    answer = agent.answer_question(request.question)
    return QueryResponse(answer=answer)


def main() -> None:
    global _backend, _model_path
    
    parser = argparse.ArgumentParser(description="North Gujarat Agriculture AI Agent")
    parser.add_argument("--serve", action="store_true", help="Run the API server")
    parser.add_argument("--question", type=str, help="Ask a question to the agent")
    parser.add_argument("--backend", choices=["llama-cpp", "ollama"], default="llama-cpp", help="Local inference backend")
    parser.add_argument("--model-path", type=str, default=MODEL_PATH_DEFAULT, help="Local model path or Ollama model name")
    parser.add_argument("--knowledge", type=str, default=KNOWLEDGE_PATH_DEFAULT, help="Local knowledge JSON path")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="API host")
    parser.add_argument("--port", type=int, default=8000, help="API port")
    args = parser.parse_args()

    # Set global variables for API endpoint
    _backend = args.backend
    _model_path = args.model_path

    if args.serve:
        # Use direct app object instead of string to preserve globals
        uvicorn.run(app, host=args.host, port=args.port)
        return

    if not args.question:
        parser.print_help()
        return

    agent = LocalAgriAgent(
        knowledge_path=args.knowledge,
        model_path=args.model_path,
        backend=args.backend,
    )
    answer = agent.answer_question(args.question)
    print(answer)


if __name__ == "__main__":
    main()
