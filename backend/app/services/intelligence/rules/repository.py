from app.infrastructure.cache.cache import Cache
from app.services.intelligence.rules.models import RuleSet
from app.utils.logger import logger


class RulesRepository:
    def __init__(self, cache: Cache):
        self.cache = cache
        # Default in-memory rules for demonstration.
        # In a real enterprise system, these would load from DB, YAML, or JSON.
        self._fallback_rules = {
            "Software": RuleSet(
                category="Software",
                rules=[
                    {
                        "rule_id": "max_budget",
                        "description": "Max budget for software",
                        "parameters": {"limit": 50000},
                    },
                    {
                        "rule_id": "approval_required",
                        "description": "Requires approval if over threshold",
                        "parameters": {"threshold": 10000},
                    },
                ],
            ),
            "Hardware": RuleSet(
                category="Hardware",
                rules=[
                    {
                        "rule_id": "max_budget",
                        "description": "Max budget for hardware",
                        "parameters": {"limit": 100000},
                    }
                ],
            ),
        }

    def get_ruleset(self, category: str) -> RuleSet | None:
        cache_key = f"ruleset:{category}"
        cached_data = self.cache.get(cache_key)

        if cached_data:
            try:
                return RuleSet.parse_raw(cached_data)
            except Exception as e:
                logger.error(f"Failed to parse cached ruleset for {category}: {e}")

        # Fallback to local
        ruleset = self._fallback_rules.get(category)
        if ruleset:
            self.cache.set(cache_key, ruleset.json(), ttl_seconds=3600)

        return ruleset
