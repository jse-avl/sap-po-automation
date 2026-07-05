import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sap_mock.models import init_db, get_session, PurchaseRequisition


def seed():
    sample_reqs = [
        {"banfn": "10000001", "matnr": "MAT-001", "maktx": "Laptop Dell Latitude 5540", "menge": 5, "meins": "EA", "ekorg": "1000", "werks": "1000"},
        {"banfn": "10000002", "matnr": "MAT-002", "maktx": "Teclado mecánico Logitech", "menge": 20, "meins": "EA", "ekorg": "1000", "werks": "1000"},
        {"banfn": "10000003", "matnr": "MAT-003", "maktx": "Monitor 27 pulgadas 4K", "menge": 3, "meins": "EA", "ekorg": "1000", "werks": "1000"},
        {"banfn": "10000004", "matnr": "MAT-004", "maktx": "Servidor NAS Synology", "menge": 1, "meins": "EA", "ekorg": "1000", "werks": "1000"},
        {"banfn": "10000005", "matnr": "MAT-005", "maktx": "Mouse pad ergonómico", "menge": 50, "meins": "EA", "ekorg": "1000", "werks": "1000"},
        {"banfn": "10000006", "matnr": "MAT-006", "maktx": "Licencia SAP S/4HANA Cloud", "menge": 1, "meins": "EA", "ekorg": "1000", "werks": "1000"},
    ]

    init_db()
    session = get_session()

    for req in sample_reqs:
        existing = session.query(PurchaseRequisition).filter(PurchaseRequisition.banfn == req["banfn"]).first()
        if not existing:
            session.add(PurchaseRequisition(**req))
            print(f"Created req: {req['banfn']} - {req['maktx']}")
        else:
            print(f"Skipped (exists): {req['banfn']}")

    session.commit()
    print(f"\nSeeded {len(sample_reqs)} requisitions")


if __name__ == "__main__":
    seed()
