import pytest
from automation.config import SAPAutomationConfig
from automation.rules import BusinessRulesEngine


@pytest.fixture
def rules():
    return BusinessRulesEngine(SAPAutomationConfig())


def test_calculate_price_basic(rules):
    price = rules.calculate_price("MAT-001", 2)
    assert price == 3000.0


def test_calculate_price_unknown_material(rules):
    price = rules.calculate_price("MAT-UNKNOWN", 3)
    assert price == 1500.0


def test_auto_approve_below_threshold(rules):
    assert rules.can_auto_approve(1000) is True
    assert rules.can_auto_approve(5000) is True


def test_auto_approve_above_threshold(rules):
    assert rules.can_auto_approve(5001) is False


def test_determine_approval_flow_auto(rules):
    flow = rules.determine_approval_flow(1000)
    assert flow == ["auto_approve"]


def test_determine_approval_flow_director(rules):
    flow = rules.determine_approval_flow(10000)
    assert "director" in flow


def test_determine_approval_flow_vp(rules):
    flow = rules.determine_approval_flow(60000)
    assert "vp" in flow
    assert "finance" in flow


def test_validate_requisition_valid(rules):
    req = {"banfn": "10000001", "maktx": "Laptop", "menge": 5}
    errors = rules.validate_requisition(req)
    assert len(errors) == 0


def test_validate_requisition_missing_fields(rules):
    errors = rules.validate_requisition({"banfn": ""})
    assert len(errors) > 0


def test_validate_requisition_zero_quantity(rules):
    req = {"banfn": "10000001", "maktx": "Test", "menge": 0}
    errors = rules.validate_requisition(req)
    assert any("quantity" in e.lower() for e in errors)
