import pytest
from automation.config import SAPAutomationConfig
from automation.engine import SAPAutomationEngine


class MockSAPClient:
    def __init__(self):
        self.health_ok = True
        self.requisitions = []

    def health_check(self):
        return self.health_ok

    def get_open_requisitions(self):
        return self.requisitions

    def create_order(self, req, vendor, price):
        return {
            "ebeln": f"PO-{req['banfn']}",
            "banfn": req["banfn"],
            "netpr": price,
            "approval_status": "pending",
        }

    def approve_order(self, ebeln, approver="system", comment=""):
        return True

    def close_requisition(self, banfn):
        return True

    def get_pending_orders(self):
        return []


@pytest.fixture
def engine():
    eng = SAPAutomationEngine(SAPAutomationConfig())
    eng.sap = MockSAPClient()
    return eng


def test_process_empty_requisitions(engine):
    result = engine.process_requisitions()
    assert len(result) == 0


def test_process_single_requisition(engine):
    engine.sap.requisitions = [
        {"banfn": "10000001", "matnr": "MAT-001", "maktx": "Laptop", "menge": 2, "meins": "EA", "ekorg": "1000", "werks": "1000"},
    ]
    result = engine.process_requisitions()
    assert len(result) > 0
    actions = [r["action"] for r in result]
    assert "create" in actions
    assert "approve" in actions


def test_process_multiple_requisitions(engine):
    engine.sap.requisitions = [
        {"banfn": f"1000000{i}", "matnr": f"MAT-00{i}", "maktx": f"Item {i}", "menge": 1, "meins": "EA", "ekorg": "1000", "werks": "1000"}
        for i in range(1, 4)
    ]
    result = engine.process_requisitions()
    creates = [r for r in result if r["action"] == "create"]
    assert len(creates) == 3


def test_health_check_failure(engine):
    engine.sap.health_ok = False
    result = engine.process_requisitions()
    assert any("health_check" in r["reference"] for r in result)
