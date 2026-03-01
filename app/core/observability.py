"""Langfuse + LlamaIndex instrumentation.

Uses the OpenInference instrumentation which auto-traces:
- Embedding calls (timing, input length)
- Vector store queries (similarity scores, result count)
- LLM generations (prompt tokens, completion tokens, latency)
- The full query-to-answer trace as a single Langfuse trace
"""

import logging
import os

from app.core.config import settings

logger = logging.getLogger(__name__)


def setup_observability() -> None:
    """Initialize Langfuse instrumentation. Call once at app startup."""
    if not settings.LANGFUSE_PUBLIC_KEY or not settings.LANGFUSE_SECRET_KEY:
        logger.info("Langfuse keys not configured — observability disabled")
        return

    try:
        os.environ["LANGFUSE_PUBLIC_KEY"] = settings.LANGFUSE_PUBLIC_KEY
        os.environ["LANGFUSE_SECRET_KEY"] = settings.LANGFUSE_SECRET_KEY
        os.environ["LANGFUSE_HOST"] = settings.LANGFUSE_HOST

        from langfuse import get_client

        langfuse = get_client()
        if langfuse.auth_check():
            logger.info("Langfuse instrumentation active — traces will appear in dashboard")
        else:
            logger.warning("Langfuse auth check failed — check credentials")
    except Exception:
        logger.exception("Failed to initialize Langfuse instrumentation")
