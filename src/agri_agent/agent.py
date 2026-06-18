import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import List, Dict, Optional

from .prompt_templates import DEFAULT_PROMPT

try:
    from llama_cpp import Llama
    _LLAMA_AVAILABLE = True
except ImportError:
    _LLAMA_AVAILABLE = False

_OLLAMA_AVAILABLE = shutil.which("ollama") is not None


class LocalAgriAgent:
    def __init__(self, knowledge_path: str, model_path: Optional[str] = None, backend: str = "llama-cpp"):
        self.knowledge_path = Path(knowledge_path)
        self.model_path = model_path
        self.backend = backend
        self.knowledge = self._load_knowledge()

    def _load_knowledge(self) -> List[Dict[str, str]]:
        if not self.knowledge_path.exists():
            raise FileNotFoundError(f"Knowledge file not found: {self.knowledge_path}")

        with self.knowledge_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _find_relevant_knowledge(self, question: str) -> List[Dict[str, str]]:
        query = question.lower()
        matches = []
        for item in self.knowledge:
            score = 0
            text = f"{item['title']} {item['content']}".lower()
            if any(keyword in query for keyword in item.get("tags", [])):
                score += 2
            for token in query.split():
                if token in text:
                    score += 1
            if score > 0:
                matches.append((score, item))

        matches.sort(key=lambda result: result[0], reverse=True)
        return [item for _, item in matches[:4]]

    def _build_prompt(self, question: str) -> str:
        relevant = self._find_relevant_knowledge(question)
        knowledge_text = "\n\n".join(
            f"{item['title']}:\n{item['content']}" for item in relevant
        )
        return DEFAULT_PROMPT.format(knowledge=knowledge_text, question=question)

    def answer_question(self, question: str) -> str:
        prompt = self._build_prompt(question)

        if self.backend == "llama-cpp":
            if _LLAMA_AVAILABLE and self.model_path:
                return self._generate_with_llama(prompt)
            return self._fallback_response(question)

        if self.backend == "ollama":
            return self._generate_with_ollama(prompt)

        raise ValueError(f"Unsupported backend: {self.backend}")

    def _generate_with_llama(self, prompt: str) -> str:
        if not self.model_path:
            raise ValueError("Model path is required for llama-cpp-python inference.")

        model = Llama(model_path=str(self.model_path))
        response = model(prompt, max_tokens=250, temperature=0.2)
        return response.get("text", "").strip()

    def _generate_with_ollama(self, prompt: str) -> str:
        import requests
        
        if not self.model_path:
            raise ValueError("Ollama model name is required for Ollama inference.")

        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": str(self.model_path),
                    "prompt": prompt,
                    "stream": False,
                },
                timeout=300,
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("response", "").strip()
            else:
                return f"Model API error: {response.status_code} - {response.text}"
                
        except requests.exceptions.RequestException as e:
            return f"Model request error: {str(e)}"

    def _fallback_response(self, question: str) -> str:
        relevant = self._find_relevant_knowledge(question)

        if relevant:
            primary = relevant[0]
            response = (
                f"Based on your question: '{question}'\n\n"
                "Answer from the most relevant local knowledge:\n\n"
                f"**{primary['title']}:**\n{primary['content']}\n\n"
            )

            if len(relevant) > 1:
                related_titles = [item['title'] for item in relevant[1:3]]
                response += "Related topics: " + ", ".join(related_titles) + ".\n\n"

            response += (
                "This answer is based on local knowledge only. "
                "For more detailed conversational responses, install a local LLM model and restart the service."
            )
            return response.strip()

        return (
            "I couldn't find specific local guidance for that question in the current knowledge base. "
            "Please try a different phrasing, or install a local model for richer responses:\n\n"
            "1. Install llama-cpp-python:\n"
            "   pip install llama-cpp-python\n\n"
            "2. Download a quantized model file and restart with:\n"
            "   python -m agri_agent.main --serve --model-path \"path/to/model.gguf\"\n\n"
            "Alternatively, use Ollama with a model name:\n"
            "   python -m agri_agent.main --serve --backend ollama --model-path \"mistral\""
        )
