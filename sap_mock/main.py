from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from datetime import datetime, timezone
from models import init_db, get_session, PurchaseRequisition, PurchaseOrder, ApprovalLog

app = FastAPI(title="SAP Mock Backend - MM Module Simulation")


class RequisitionOut(BaseModel):
    id: int
    banfn: str
    matnr: str
    maktx: str
    menge: float
    meins: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    id: int
    ebeln: str
    banfn: str
    matnr: str
    maktx: str
    menge: float
    meins: str
    netpr: float
    waers: str
    approval_status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CreateOrderRequest(BaseModel):
    banfn: str
    matnr: str = ""
    maktx: str = ""
    menge: float = 0
    meins: str = "EA"
    netpr: float = 0
    waers: str = "USD"
    ekorg: str = "1000"
    werks: str = "1000"
    lifnr: str = ""


class ApprovalAction(BaseModel):
    action: str
    approver: str = "system"
    comment: str = ""


@app.on_event("startup")
def startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok", "system": "SAP Mock (MM Module)", "version": "EHP8"}


@app.get("/requisitions", response_model=list[RequisitionOut])
def list_requisitions(status: str | None = None, limit: int = 50):
    session = get_session()
    query = session.query(PurchaseRequisition)
    if status:
        query = query.filter(PurchaseRequisition.status == status)
    reqs = query.order_by(PurchaseRequisition.created_at.desc()).limit(limit).all()
    return reqs


@app.get("/requisitions/{banfn}", response_model=RequisitionOut)
def get_requisition(banfn: str):
    session = get_session()
    req = session.query(PurchaseRequisition).filter(PurchaseRequisition.banfn == banfn).first()
    if not req:
        raise HTTPException(status_code=404, detail="Requisition not found")
    return req


@app.patch("/requisitions/{banfn}/status")
def close_requisition(banfn: str):
    session = get_session()
    req = session.query(PurchaseRequisition).filter(PurchaseRequisition.banfn == banfn).first()
    if not req:
        raise HTTPException(status_code=404, detail="Requisition not found")
    req.status = "processed"
    session.commit()
    return {"message": f"Requisition {banfn} marked as processed"}


@app.get("/orders", response_model=list[OrderOut])
def list_orders(approval_status: str | None = None, limit: int = 50):
    session = get_session()
    query = session.query(PurchaseOrder)
    if approval_status:
        query = query.filter(PurchaseOrder.approval_status == approval_status)
    orders = query.order_by(PurchaseOrder.created_at.desc()).limit(limit).all()
    return orders


@app.get("/orders/{ebeln}", response_model=OrderOut)
def get_order(ebeln: str):
    session = get_session()
    order = session.query(PurchaseOrder).filter(PurchaseOrder.ebeln == ebeln).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.get("/orders/by-requisition/{banfn}", response_model=list[OrderOut])
def get_orders_by_requisition(banfn: str):
    session = get_session()
    orders = session.query(PurchaseOrder).filter(PurchaseOrder.banfn == banfn).all()
    return orders


@app.post("/orders", response_model=OrderOut, status_code=201)
def create_order(data: CreateOrderRequest):
    session = get_session()
    existing = session.query(PurchaseRequisition).filter(PurchaseRequisition.banfn == data.banfn).first()
    if not existing:
        raise HTTPException(status_code=400, detail="Requisition not found")

    existing_order = session.query(PurchaseOrder).filter(PurchaseOrder.banfn == data.banfn).first()
    if existing_order:
        raise HTTPException(status_code=409, detail=f"Order already exists for requisition {data.banfn}")

    order = PurchaseOrder(
        ebeln=f"PO-{data.banfn}",
        banfn=data.banfn,
        matnr=data.matnr or existing.matnr,
        maktx=data.maktx or existing.maktx,
        menge=data.menge or existing.menge,
        meins=data.meins or existing.meins,
        netpr=data.netpr,
        waers=data.waers,
        ekorg=data.ekorg or existing.ekorg,
        werks=data.werks or existing.werks,
        lifnr=data.lifnr,
        approval_status="pending",
    )
    session.add(order)

    existing.status = "processed"
    session.commit()
    session.refresh(order)
    return order


@app.post("/orders/{ebeln}/approve")
def approve_order(ebeln: str, action: ApprovalAction):
    session = get_session()
    order = session.query(PurchaseOrder).filter(PurchaseOrder.ebeln == ebeln).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.approval_status = action.action
    log = ApprovalLog(
        ebeln=ebeln,
        action=action.action,
        approver=action.approver,
        comment=action.comment,
    )
    session.add(log)
    session.commit()
    return {"message": f"Order {ebeln} {action.action}", "status": action.action}


@app.get("/approval-log")
def get_approval_log(limit: int = 50):
    session = get_session()
    logs = session.query(ApprovalLog).order_by(ApprovalLog.created_at.desc()).limit(limit).all()
    return [
        {
            "id": l.id,
            "ebeln": l.ebeln,
            "action": l.action,
            "approver": l.approver,
            "comment": l.comment,
            "created_at": l.created_at.isoformat(),
        }
        for l in logs
    ]
