
class Ratio():
    def __init__(self):
        self.map = {
            # Liquidity Ratios
            "current ratio": {
                "Numerator": ["Current Assets"],
                "Denominator": ["Current Liabilities"]
            },
            "quick ratio": {
                "Numerator": ["Current Assets", "Inventory"],
                "Denominator": ["Current Liabilities"]
            },
            "cash ratio": {
                "Numerator": ["Cash and Cash Equivalents"],
                "Denominator": ["Current Liabilities"]
            },

            # Leverage Ratios
            "debt to equity ratio": {
                "Numerator": ["Total Liabilities"],
                "Denominator": ["Shareholders Equity"]
            },
            "debt ratio": {
                "Numerator": ["Total Liabilities"],
                "Denominator": ["Total Assets"]
            },

            # Profitability Ratios
            "gross profit margin": {
                "Numerator": ["Gross Profit"],
                "Denominator": ["Revenue"]
            },
            "net profit margin": {
                "Numerator": ["Net Income"],
                "Denominator": ["Revenue"]
            },
            "return on assets": {
                "Numerator": ["Net Income"],
                "Denominator": ["Total Assets"]
            },
            "return on equity": {
                "Numerator": ["Net Income"],
                "Denominator": ["Shareholders Equity"]
            }
        }