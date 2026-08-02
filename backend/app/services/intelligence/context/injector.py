from typing import Dict, Any
from app.services.intelligence.context.models import IntelligenceContext

class PromptBudgetManager:
    def __init__(self, max_tokens: int = 4000):
        self.max_tokens = max_tokens

    def enforce_budget(self, text: str) -> str:
        # A simple estimation: 1 word ~ 1.3 tokens. 
        # If string length exceeds budget, truncate gracefully.
        # This is a naive implementation for the abstraction.
        max_chars = self.max_tokens * 4
        if len(text) > max_chars:
            return text[:max_chars] + "\n...[Context Truncated to meet Token Budget]"
        return text

class ContextCompressor:
    @staticmethod
    def compress(context: IntelligenceContext) -> str:
        # Serializes context while removing None/empty fields to save tokens
        data = context.dict(exclude_none=True)
        return str({k: v for k, v in data.items() if v})

class ContextInjector:
    def __init__(self, budget_manager: PromptBudgetManager):
        self.budget_manager = budget_manager

    def inject_context(self, system_prompt: str, context: IntelligenceContext) -> str:
        compressed_ctx = ContextCompressor.compress(context)
        augmented_prompt = f"{system_prompt}\n\n[ENTERPRISE CONTEXT]\n{compressed_ctx}"
        return self.budget_manager.enforce_budget(augmented_prompt)
