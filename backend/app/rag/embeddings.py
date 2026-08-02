from typing import List

class EmbeddingPipeline:
    def __init__(self, provider: str = "mock"):
        self.provider = provider

    def embed_text(self, text: str) -> List[float]:
        # Mock deterministic embedding
        return [0.1, 0.2, 0.3, 0.4] * 384
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed_text(t) for t in texts]
