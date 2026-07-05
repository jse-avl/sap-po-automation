from dataclasses import dataclass, field
import os


@dataclass
class SAPAutomationConfig:
    sap_backend_url: str = os.getenv("SAP_BACKEND_URL", "http://localhost:8000")
    auto_approve_threshold: float = float(os.getenv("AUTO_APPROVE_THRESHOLD", "5000"))
    auto_approve_role: str = os.getenv("AUTO_APPROVE_ROLE", "manager")
    default_vendor: str = os.getenv("DEFAULT_VENDOR", "VENDOR-001")
    sync_interval: int = int(os.getenv("SYNC_INTERVAL", "120"))

    approval_rules: dict = field(default_factory=lambda: {
        "auto_approve": {"max_amount": 5000, "roles": ["manager"]},
        "requires_director": {"min_amount": 5001, "max_amount": 50000, "roles": ["director"]},
        "requires_vp": {"min_amount": 50001, "roles": ["vp"]},
    })

    default_prices: dict = field(default_factory=lambda: {
        "MAT-001": 1500,
        "MAT-002": 300,
        "MAT-003": 8000,
        "MAT-004": 25000,
        "MAT-005": 100,
        "MAT-006": 75000,
    })

    email_notifications: bool = os.getenv("EMAIL_NOTIFICATIONS", "false").lower() == "true"
