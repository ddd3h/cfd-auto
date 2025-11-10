from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import yaml


@dataclass
class SpreadModel:
    type: str
    params: dict


@dataclass
class RiskConfig:
    per_trade_max_loss_pct: float
    daily_stop_pct: float
    max_drawdown_pct: float


@dataclass
class AppConfig:
    timezone: str
    bars: list[str]
    assets: list[dict]
    fees: dict
    spread_model: SpreadModel
    slippage: dict
    risk: RiskConfig
    halt_windows: list[dict]


def load_config(path: str | Path = "config/config.yaml") -> AppConfig:
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    return AppConfig(
        timezone=cfg["timezone"],
        bars=list(cfg["bars"]),
        assets=list(cfg["assets"]),
        fees=dict(cfg["fees"]),
        spread_model=SpreadModel(**cfg["spread_model"]),
        slippage=dict(cfg["slippage"]),
        risk=RiskConfig(**cfg["risk"]),
        halt_windows=list(cfg.get("halt_windows", [])),
    )


def data_dir() -> Path:
    root = Path(os.environ.get("DATA_DIR", "/data"))
    root.mkdir(parents=True, exist_ok=True)
    return root
