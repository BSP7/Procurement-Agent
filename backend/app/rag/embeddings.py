

class EmbeddingPipeline:
    def __init__(self, provider: str = "mock"):
        self.provider = provider

    def embed_text(self, text: str) -> list[float]:
        # Mock deterministic embedding
        return [0.1, 0.2, 0.3, 0.4] * 384
    
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_text(t) for t in texts]
