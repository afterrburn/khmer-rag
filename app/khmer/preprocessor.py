from llama_index.core.schema import BaseNode, TransformComponent

from app.khmer.normalizer import is_khmer_text, normalize_khmer
from app.khmer.segmenter import segment_khmer


def preprocess_khmer(text: str) -> str:
    """Full Khmer preprocessing: normalize -> detect language -> segment words."""
    text = normalize_khmer(text)
    if is_khmer_text(text):
        text = segment_khmer(text)
    return text


class KhmerPreprocessTransform(TransformComponent):
    """LlamaIndex TransformComponent that applies Khmer preprocessing to nodes.

    Plugs into IngestionPipeline so preprocessing runs automatically during
    both ingestion and query-time. Swappable for A/B testing different
    segmentation approaches.
    """

    def __call__(self, nodes: list[BaseNode], **kwargs) -> list[BaseNode]:
        for node in nodes:
            node.set_content(preprocess_khmer(node.get_content()))
        return nodes
