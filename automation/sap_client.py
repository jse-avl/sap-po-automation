import requests
from datetime import datetime
from .config import SAPAutomationConfig


class SAPClient:
    def __init__(self, config: SAPAutomationConfig):
        self.base = config.sap_backend_url.rstrip("/")

    def health_check(self) -> bool:
        try:
            resp = requests.get(f"{self.base}/health", timeout=5)
            return resp.status_code == 200
        except requests.RequestException:
            return False

    def get_open_requisitions(self) -> list[dict]:
        resp = requests.get(f"{self.base}/requisitions", params={"status": "open"})
        resp.raise_for_status()
        return resp.json()

    def get_requisition(self, banfn: str) -> dict:
        resp = requests.get(f"{self.base}/requisitions/{banfn}")
        resp.raise_for_status()
        return resp.json()

    def create_order(self, req: dict, vendor: str, price: float) -> dict:
        payload = {
            "banfn": req["banfn"],
            "matnr": req.get("matnr", ""),
            "maktx": req.get("maktx", ""),
            "menge": req.get("menge", 1),
            "meins": req.get("meins", "EA"),
            "netpr": price,
            "waers": "USD",
            "ekorg": req.get("ekorg", "1000"),
            "werks": req.get("werks", "1000"),
            "lifnr": vendor,
        }
        resp = requests.post(f"{self.base}/orders", json=payload)
        resp.raise_for_status()
        return resp.json()

    def approve_order(self, ebeln: str, approver: str = "system", comment: str = ""):
        payload = {"action": "approved", "approver": approver, "comment": comment}
        resp = requests.post(f"{self.base}/orders/{ebeln}/approve", json=payload)
        return resp.status_code == 200

    def reject_order(self, ebeln: str, approver: str = "system", comment: str = ""):
        payload = {"action": "rejected", "approver": approver, "comment": comment}
        resp = requests.post(f"{self.base}/orders/{ebeln}/approve", json=payload)
        return resp.status_code == 200

    def close_requisition(self, banfn: str):
        resp = requests.patch(f"{self.base}/requisitions/{banfn}/status")
        return resp.status_code == 200

    def get_order(self, ebeln: str) -> dict:
        resp = requests.get(f"{self.base}/orders/{ebeln}")
        resp.raise_for_status()
        return resp.json()

    def get_pending_orders(self) -> list[dict]:
        resp = requests.get(f"{self.base}/orders", params={"approval_status": "pending"})
        resp.raise_for_status()
        return resp.json()
