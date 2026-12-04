from datetime import date
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .engine import (
    BondTerms,
    DayCount,
    price_bond,
    yield_from_clean_price,
    bond_risk_metrics,
)

app = FastAPI(title="BondForge", version="0.1.0", description="Deterministic fixed-income pricing and analytics")
WEB = Path(__file__).resolve().parents[2] / "web"
app.mount("/static", StaticFiles(directory=WEB), name="static")


class PriceRequest(BaseModel):
    face_value: Decimal = Field(default=Decimal("1000"), gt=0)
    coupon_rate: Decimal = Field(default=Decimal("5.25"), ge=0, le=100)
    yield_rate: Decimal = Field(default=Decimal("4.8"), gt=Decimal("-99"), le=1000)
    frequency: int = Field(default=2)
    issue_date: date = date(2024, 1, 15)
    maturity_date: date = date(2030, 1, 15)
    settlement_date: date = date(2026, 12, 4)
    day_count: DayCount = DayCount.ACT_ACT_ISDA


class YieldRequest(PriceRequest):
    target_clean_price: Decimal = Field(gt=0)


def make_terms(req: PriceRequest) -> BondTerms:
    return BondTerms(req.face_value, req.coupon_rate, req.frequency, req.issue_date,
                     req.maturity_date, req.settlement_date, req.day_count)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", "service": "BondForge"}



@app.post("/api/price")
def price(req: PriceRequest):
    try:
        terms = make_terms(req)
        result = price_bond(terms, req.yield_rate)
        risk = bond_risk_metrics(terms, req.yield_rate)

        result["risk_metrics"] = risk

        return {
            k: (
                [
                    {
                        ck: str(cv) if isinstance(cv, Decimal) else cv
                        for ck, cv in flow.items()
                    }
                    for flow in v
                ]
                if isinstance(v, list)
                else str(v) if isinstance(v, Decimal)
                else {
                    rk: str(rv) if isinstance(rv, Decimal) else rv
                    for rk, rv in v.items()
                } if isinstance(v, dict)
                else v
            )
            for k, v in result.items()
        }
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/yield")
def solve_yield(req: YieldRequest):
    try:
        result = yield_from_clean_price(make_terms(req), req.target_clean_price)
        return {k: str(v) if isinstance(v, Decimal) else v for k, v in result.items()}
    except (ValueError, ArithmeticError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
