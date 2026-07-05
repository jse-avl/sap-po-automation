from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime, timezone

DATABASE_URL = "sqlite:///./sap_data.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class PurchaseRequisition(Base):
    __tablename__ = "eban"

    id = Column(Integer, primary_key=True, index=True)
    banfn = Column(String(10), unique=True, nullable=False)
    matnr = Column(String(18), default="")
    maktx = Column(String(40), default="")
    menge = Column(Float, default=0)
    meins = Column(String(3), default="EA")
    lfdat = Column(String(10), default="")
    ekorg = Column(String(4), default="1000")
    werks = Column(String(4), default="1000")
    bsart = Column(String(4), default="NB")
    status = Column(String(20), default="open")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class PurchaseOrder(Base):
    __tablename__ = "ekko"

    id = Column(Integer, primary_key=True, index=True)
    ebeln = Column(String(10), unique=True, nullable=False)
    banfn = Column(String(10), default="")
    matnr = Column(String(18), default="")
    maktx = Column(String(40), default="")
    menge = Column(Float, default=0)
    meins = Column(String(3), default="EA")
    netpr = Column(Float, default=0)
    waers = Column(String(3), default="USD")
    ekorg = Column(String(4), default="1000")
    werks = Column(String(4), default="1000")
    lifnr = Column(String(10), default="")
    approval_status = Column(String(20), default="pending")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ApprovalLog(Base):
    __tablename__ = "approval_log"

    id = Column(Integer, primary_key=True, index=True)
    ebeln = Column(String(10), nullable=False)
    action = Column(String(20), nullable=False)
    approver = Column(String(40), default="system")
    comment = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


def init_db():
    Base.metadata.create_all(bind=engine)


def get_session():
    return SessionLocal()
