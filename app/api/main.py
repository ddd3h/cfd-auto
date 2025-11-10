from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel
from prometheus_client import CollectorRegistry, generate_latest, CONTENT_TYPE_LATEST
from prometheus_client import Counter
from fastapi.responses import Response
import pandas as pd

from app.utils.config import load_config
from app.features.indicators import build_feature_frame
from app.models.baseline import load_model, predict_proba_all
from app.models.decision import decide_actions_from_proba


app = FastAPI(title="CFD Autotrade API", version="0.1.0")

_registry = CollectorRegistry()
orders_total = Counter("orders_total", "Total orders received", registry=_registry)


class Bar(BaseModel):
    ts: str
    open: float
    high: float
    low: float
    close: float
    volume: float | None = None


class PredictRequest(BaseModel):
    symbol: str
    timeframe: str
    bars: list[Bar]


@app.get("/health")
def health():
    cfg = load_config()
    return {"status": "ok", "timezone": cfg.timezone, "bars": cfg.bars}


@app.get("/metrics")
def metrics():
    data = generate_latest(_registry)
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)


@app.post("/predict")
def predict(req: PredictRequest):
    # Build features and use latest model if available; otherwise fallback to slope heuristic.
    df = pd.DataFrame([b.model_dump() for b in req.bars]).set_index("ts")
    df.index = pd.to_datetime(df.index)
    try:
        feats = build_feature_frame(df).shift(1).dropna()
        if len(feats) == 0:
            raise ValueError("insufficient features")
        model = load_model()
        proba_all = predict_proba_all(model, feats)
        actions = decide_actions_from_proba(proba_all, classes=list(proba_all.columns))
        last_action = int(actions.iloc[-1])
        last_proba = proba_all.iloc[-1].to_dict()
        return {"symbol": req.symbol, "action": last_action, "proba": last_proba}
    except Exception:
        # Heuristic fallback
        prob = 0.5
        action = 0
        if len(df) >= 3:
            slope = (df["close"].iloc[-1] - df["close"].iloc[-3])
            if slope > 0:
                prob = 0.6
                action = 1
            elif slope < 0:
                prob = 0.6
                action = -1
        return {"symbol": req.symbol, "action": action, "proba": {"heuristic": prob}}


class SignalRequest(BaseModel):
    symbol: str
    timeframe: str
    bars: list[Bar]


@app.post("/signal")
def signal(req: SignalRequest):
    out = predict(PredictRequest.model_validate(req.model_dump()))
    # Include human-readable action
    mapping = {-1: "sell", 0: "hold", 1: "buy"}
    act = out.get("action", 0)
    out["action_text"] = mapping.get(act, "hold")
    return out


class Order(BaseModel):
    symbol: str
    side: str  # buy/sell
    qty: float
    price: float | None = None
    dry_run: bool = True


@app.post("/orders")
def orders(order: Order):
    orders_total.inc()
    # Placeholder responds success without actual broker
    return {"accepted": True, "dry_run": order.dry_run}
