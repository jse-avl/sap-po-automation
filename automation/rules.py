from .config import SAPAutomationConfig


class BusinessRulesEngine:
    def __init__(self, config: SAPAutomationConfig):
        self.config = config

    def calculate_price(self, matnr: str, quantity: float) -> float:
        unit_price = self.config.default_prices.get(matnr, 500)
        return round(unit_price * quantity, 2)

    def determine_approval_flow(self, total_amount: float) -> list[str]:
        rules = self.config.approval_rules

        if total_amount <= rules["auto_approve"]["max_amount"]:
            return ["auto_approve"]
        elif total_amount <= rules["requires_director"]["max_amount"]:
            return ["manager", "director"]
        elif total_amount <= rules["requires_vp"]["min_amount"]:
            return ["manager", "director", "vp"]
        else:
            return ["manager", "director", "vp", "finance"]

    def can_auto_approve(self, total_amount: float) -> bool:
        return total_amount <= self.config.approval_rules["auto_approve"]["max_amount"]

    def get_default_vendor(self) -> str:
        return self.config.default_vendor

    def validate_requisition(self, req: dict) -> list[str]:
        errors = []
        if not req.get("banfn"):
            errors.append("Missing requisition number")
        if not req.get("maktx"):
            errors.append("Missing material description")
        if req.get("menge", 0) <= 0:
            errors.append("Quantity must be greater than zero")
        if req.get("matnr") and len(req.get("matnr", "")) > 18:
            errors.append("Material number exceeds SAP max length (18)")
        return errors
