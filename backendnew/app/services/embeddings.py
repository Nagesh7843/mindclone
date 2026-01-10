# backendnew/app/services/embeddings.py

import logging
from google import genai
from ..settings import settings
from ..metrics import metrics
from ..prom_exporter import inc_embedding

logger = logging.getLogger(__name__)

client = genai.Client(api_key=settings.GENAI_API_KEY)

def get_embeddings(text: str) -> list[float]:
    if not text or not text.strip():
        raise ValueError("Text is empty")

    try:
        # Respect configured embedding model and ensure correct prefix
        model_name = settings.EMBEDDING_MODEL
        if not model_name.startswith("models/"):
            model_name = f"models/{model_name}"

        response = client.models.embed_content(
            model=model_name,
            contents=text,
        )

        embedding = response.embeddings[0].values

        if not embedding:
            raise RuntimeError("Empty embedding returned")

        metrics.log_embedding(text_length=len(text))
        try:
            inc_embedding()
        except Exception:
            pass
        return [float(x) for x in embedding]

    except Exception as e:
        logger.exception("Gemini embedding failed")
        raise RuntimeError(f"Gemini embedding failed: {e}")
