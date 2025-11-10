from __future__ import annotations

from prefect import flow, task
from datetime import datetime, timedelta

from app.data.ohlcv import OHLCVSpec, generate_synth_ohlcv
from app.features.indicators import build_feature_frame
from app.labeling.labels import fwd_return_sign
from app.models.baseline import train_baseline


@task
def task_generate_data():
    end = datetime.utcnow()
    start = end - timedelta(days=30)
    return generate_synth_ohlcv(OHLCVSpec(symbol="JP225", start=start, end=end, freq="60min"))


@task
def task_build_features(df):
    return build_feature_frame(df).shift(1).dropna()


@task
def task_train(feats, df):
    y = fwd_return_sign(df["close"]).reindex(feats.index)
    return train_baseline(feats, y)


@flow(name="flow_train")
def flow_train():
    df = task_generate_data()
    feats = task_build_features(df)
    art = task_train(feats, df)
    return str(art.model_path)


@flow(name="flow_predict")
def flow_predict():
    # Placeholder
    return "ok"


@flow(name="flow_execute")
def flow_execute():
    # Placeholder
    return "ok"


@flow(name="flow_report")
def flow_report():
    # Placeholder
    return "ok"

