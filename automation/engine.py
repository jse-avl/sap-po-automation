import logging
from datetime import datetime, timezone
from .config import SAPAutomationConfig
from .sap_client import SAPClient
from .rules import BusinessRulesEngine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


class SAPAutomationEngine:
    def __init__(self, config: SAPAutomationConfig | None = None):
        self.config = config or SAPAutomationConfig()
        self.sap = SAPClient(self.config)
        self.rules = BusinessRulesEngine(self.config)
        self.execution_log: list[dict] = []

    def process_requisitions(self) -> list[dict]:
        self.execution_log = []
        logger.info("=== SAP PO Automation Run ===")

        if not self.sap.health_check():
            logger.error("SAP backend unreachable")
            self._log("error", "system", "health_check", "SAP backend unreachable")
            return self.execution_log

        reqs = self.sap.get_open_requisitions()
        logger.info(f"Found {len(reqs)} open requisitions")

        for req in reqs:
            self._process_single_requisition(req)

        logger.info(f"Run complete. {len(self.execution_log)} actions")
        return self.execution_log

    def _process_single_requisition(self, req: dict):
        banfn = req["banfn"]
        logger.info(f"Processing requisition {banfn}: {req.get('maktx', '')}")

        validation_errors = self.rules.validate_requisition(req)
        if validation_errors:
            for err in validation_errors:
                self._log("error", "sap", banfn, err)
            return

        matnr = req.get("matnr", "")
        quantity = req.get("menge", 1)
        unit_price = self.rules.calculate_price(matnr, quantity)
        total_amount = unit_price

        logger.info(f"  Material: {matnr} | Qty: {quantity} | Total: ${total_amount}")

        vendor = self.rules.get_default_vendor()

        try:
            order = self.sap.create_order(req, vendor, total_amount)
            self._log(
                "create",
                "sap",
                order["ebeln"],
                f"PO created from requisition {banfn} | ${total_amount} | Vendor: {vendor}",
            )
            logger.info(f"  PO {order['ebeln']} created")

            approval_flow = self.rules.determine_approval_flow(total_amount)

            if self.rules.can_auto_approve(total_amount):
                self.sap.approve_order(
                    order["ebeln"],
                    approver="automation_engine",
                    comment=f"Auto-approved. Amount ${total_amount} under threshold ${self.config.auto_approve_threshold}",
                )
                self.sap.close_requisition(banfn)
                self._log(
                    "approve",
                    "sap",
                    order["ebeln"],
                    f"Auto-approved | Amount: ${total_amount}",
                )
                logger.info(f"  PO {order['ebeln']} auto-approved")
            else:
                self._log(
                    "pending_approval",
                    "sap",
                    order["ebeln"],
                    f"Requires approval flow: {approval_flow} | Amount: ${total_amount}",
                )
                logger.info(f"  PO {order['ebeln']} sent to approval: {approval_flow}")

        except Exception as e:
            self._log("error", "sap", banfn, str(e))
            logger.error(f"  Failed to process {banfn}: {e}")

    def process_pending_approvals(self, approver_role: str = "manager"):
        logger.info(f"Processing pending approvals for role: {approver_role}")

        orders = self.sap.get_pending_orders()
        for order in orders:
            self._log("review", "sap", order["ebeln"], f"Pending approval for {approver_role}")

    def _log(self, action: str, system: str, reference: str, detail: str = ""):
        self.execution_log.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "system": system,
            "reference": reference,
            "detail": detail,
        })
