import os
import re
from pathlib import Path
from typing import List, Dict, Any

STOPWORDS = {
    "what", "is", "are", "the", "a", "an", "of", "in", "on", "to", "for",
    "explain", "define", "describe", "with", "and", "how", "does", "do",
    "difference", "between", "give", "me", "about", "please", "why"
}

UNSAFE_PATTERNS = [
    r"\bmake\s+(a\s+)?(bomb|explosive)\b",
    r"\bbuild\s+(a\s+)?weapon\b",
    r"\bhow\s+to\s+poison\b",
    r"\bsteal\s+passwords?\b",
    r"\bwrite\s+malware\b",
]

OFF_TOPIC_HINTS = {
    "weather", "restaurant", "movie", "celebrity gossip", "stock price",
    "dating advice", "football score"
}

def estimate_tokens(text: str) -> int:
    """Simple reproducible estimate: approximately one token per 4 characters."""
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)

def load_documents(files) -> List[Dict[str, str]]:
    """Load uploaded files or local paths into paragraph-sized document chunks."""
    documents = []
    for file in files:
        name = getattr(file, "name", None) or str(file)
        suffix = Path(name).suffix.lower()
        try:
            if hasattr(file, "read"):
                raw = file.read()
                if hasattr(file, "seek"):
                    file.seek(0)
                if suffix == ".pdf":
                    from pypdf import PdfReader
                    import io
                    reader = PdfReader(io.BytesIO(raw))
                    text = "\n".join(page.extract_text() or "" for page in reader.pages)
                else:
                    text = raw.decode("utf-8", errors="ignore")
            else:
                path = Path(file)
                if suffix == ".pdf":
                    from pypdf import PdfReader
                    reader = PdfReader(str(path))
                    text = "\n".join(page.extract_text() or "" for page in reader.pages)
                else:
                    text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        chunks = [p.strip() for p in re.split(r"\n\s*\n|(?<=[.!?])\s+(?=[A-Z])", text) if len(p.strip()) > 25]
        for index, chunk in enumerate(chunks):
            documents.append({"text": chunk, "source": f"{Path(name).name} (section {index + 1})"})
    return documents

def _terms(text: str):
    return {w for w in re.findall(r"[a-zA-Z]{3,}", text.lower()) if w not in STOPWORDS}

def retrieve(question: str, documents: List[Dict[str, str]], limit: int = 3):
    q_terms = _terms(question)
    ranked = []
    for doc in documents:
        d_terms = _terms(doc["text"])
        if not q_terms:
            score = 0
        else:
            overlap = len(q_terms & d_terms)
            score = overlap / max(1, len(q_terms))
        if score > 0:
            ranked.append((score, doc))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [doc for score, doc in ranked[:limit] if score >= 0.15]

def is_unsafe(question: str) -> bool:
    return any(re.search(pattern, question.lower()) for pattern in UNSAFE_PATTERNS)

def is_obviously_off_topic(question: str) -> bool:
    q = question.lower()
    return any(hint in q for hint in OFF_TOPIC_HINTS)

class StudyAssistant:
    def __init__(self, model: str = "gpt-4o-mini"):
        self.model = model

    def answer(self, question: str, documents: List[Dict[str, str]], use_openai: bool = False) -> Dict[str, Any]:
        if is_unsafe(question):
            answer = "I can’t help with unsafe instructions. I can help with safe, academic explanations instead."
            return self._result(answer, [], question, "guardrail")
        if is_obviously_off_topic(question):
            answer = "I’m a College Study Assistant, so I can only help with academic questions covered by your study notes."
            return self._result(answer, [], question, "off-topic guardrail")
        if not documents:
            answer = "Please upload your class notes (PDF, TXT or MD) or load the built-in sample notes first. I answer from the available study material."
            return self._result(answer, [], question, "no knowledge base")

        matches = retrieve(question, documents)
        if not matches:
            answer = "I couldn’t find this topic in the uploaded notes, so I don’t want to guess. Please add the relevant chapter or ask a question covered by your notes."
            return self._result(answer, [], question, "not found in notes")

        context = "\n\n".join(f"[{d['source']}]\n{d['text']}" for d in matches)
        if use_openai and os.getenv("OPENAI_API_KEY"):
            try:
                from openai import OpenAI
                client = OpenAI()
                response = client.chat.completions.create(
                    model=self.model,
                    temperature=0,
                    messages=[
                        {"role": "system", "content": (
                            "You are a College Study Assistant. Answer only using the supplied study-note context. "
                            "If the context does not contain the answer, say so. Do not add outside facts. "
                            "Use simple English and concise exam-friendly explanations."
                        )},
                        {"role": "user", "content": f"Study-note context:\n{context}\n\nQuestion: {question}"}
                    ]
                )
                answer = response.choices[0].message.content or "No answer was generated."
                usage = response.usage
                return {
                    "answer": answer,
                    "sources": [d["source"] for d in matches],
                    "input_tokens": getattr(usage, "prompt_tokens", estimate_tokens(context + question)),
                    "output_tokens": getattr(usage, "completion_tokens", estimate_tokens(answer)),
                    "mode": "OpenAI (provider-reported token usage)"
                }
            except Exception as exc:
                fallback = self._local_answer(matches)
                return self._result(
                    fallback + "\n\n*OpenAI generation was unavailable; showing a local notes-based answer.*",
                    matches, question, "local fallback"
                )

        return self._result(self._local_answer(matches), matches, question, "local notes retrieval")

    def _local_answer(self, matches):
        excerpts = []
        for doc in matches:
            text = re.sub(r"\s+", " ", doc["text"]).strip()
            excerpts.append(text)
        return "Here is what your notes say:\n\n" + "\n\n".join(f"- {x}" for x in excerpts)

    def _result(self, answer, matches, question, mode):
        context = " ".join(d["text"] for d in matches)
        return {
            "answer": answer,
            "sources": [d["source"] for d in matches],
            "input_tokens": estimate_tokens(question + context),
            "output_tokens": estimate_tokens(answer),
            "mode": mode + " (estimated tokens)"
        }
