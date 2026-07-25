from langchain_groq import ChatGroq

from app.config import settings


def get_llm(task: str = "fast") -> ChatGroq:
    model = settings.groq_model_complex if task == "complex" else settings.groq_model_fast
    return ChatGroq(
        model=model,
        temperature=0.1,
        max_retries=2,
        api_key=settings.groq_api_key or None,
    )
