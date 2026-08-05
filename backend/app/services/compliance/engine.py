from typing import Any

from app.services.compliance.models import ComplianceResult, ComplianceRule


class ComplianceEngine:
    def __init__(self):
        self.rules = [
            ComplianceRule(
                rule_id="COMP-001",
                description="Vendor Blacklist Check",
                check_type="VENDOR",
            ),
            ComplianceRule(
                rule_id="COMP-002",
                description="Hard Budget Limit",
                check_type="BUDGET",
                threshold=1000000.0,
            ),
        ]
        self.blacklisted_vendors = ["BadVendorCorp", "SanctionedLLC"]

    def evaluate(self, state: dict[str, Any]) -> ComplianceResult:
        result = ComplianceResult(is_compliant=True)

        vendor = state.get("selected_vendor", "")
        cost = state.get("total_cost", 0.0)

        for rule in self.rules:
            if rule.check_type == "VENDOR":
                if vendor in self.blacklisted_vendors:
                    result.is_compliant = False
                    result.violations.append(
                        f"Vendor '{vendor}' is on the compliance blacklist."
                    )
                else:
                    result.passed_checks.append(rule.rule_id)

            elif rule.check_type == "BUDGET":
                if rule.threshold and cost > rule.threshold:
                    result.is_compliant = False
                    result.violations.append(
                        f"Total cost {cost} exceeds absolute compliance threshold of {rule.threshold}."
                    )
                else:
                    result.passed_checks.append(rule.rule_id)

        result.report_summary = f"Passed {len(result.passed_checks)} checks. {len(result.violations)} violations."
        return result
