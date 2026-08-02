

class GlobalConfigService:
    def get_currency_conversion(self, amount: float, source_currency: str, target_currency: str) -> float:
        # Static mock for multi-currency scaling
        rates = {"USD_TO_EUR": 0.92, "EUR_TO_USD": 1.09, "USD_TO_GBP": 0.79}
        key = f"{source_currency}_TO_{target_currency}"
        if source_currency == target_currency:
            return amount
        return amount * rates.get(key, 1.0)

    def apply_regional_taxes(self, base_amount: float, region: str) -> float:
        tax_rates = {
            "US": 0.08,
            "EU": 0.20,
            "UK": 0.20
        }
        return base_amount * (1 + tax_rates.get(region, 0.0))
