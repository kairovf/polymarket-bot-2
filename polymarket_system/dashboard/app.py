from fastapi import FastAPI
from polymarket_system.db import SessionLocal
from polymarket_system.models import OrderRecord, PnLRecord

app = FastAPI(title="Polymarket Quant Dashboard")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/pnl")
def pnl() -> dict:
    with SessionLocal() as session:
        rec = session.query(PnLRecord).order_by(PnLRecord.timestamp.desc()).first()
        if not rec:
            return {"realized": 0.0, "unrealized": 0.0, "total": 0.0}
        return {"realized": rec.realized, "unrealized": rec.unrealized, "total": rec.total}


@app.get("/orders/open")
def open_orders() -> list[dict]:
    with SessionLocal() as session:
        rows = session.query(OrderRecord).filter(OrderRecord.status == "OPEN").all()
        return [
            {
                "order_id": row.order_id,
                "market_id": row.market_id,
                "side": row.side,
                "price": row.price,
                "size": row.size,
            }
            for row in rows
        ]
