from typing import Any, Dict
from pydantic import BaseModel

class RouterRequest(BaseModel):
    task_type: str
    complexity_score: float = 1.0
    budget_remaining: float = 100.0
    requires_reasoning: bool = False

class LLMRouter:
    def __init__(self):
        # We define virtual models representing our multi-LLM targets
        self.fast_model = "gpt-4o-mini"
        self.premium_model = "gpt-4o"
        self.reasoning_model = "o1-mini"
        self.local_model = "ollama-llama3"

    def route(self, request: RouterRequest) -> str:
        """
        Dynamically selects the appropriate model based on task constraints.
        """
        if request.requires_reasoning:
            return self.reasoning_model
        
        if request.complexity_score > 0.8:
            return self.premium_model
            
        if request.task_type in ["extraction", "summarization"]:
            return self.fast_model
            
        # Default fallback
        return self.premium_model
