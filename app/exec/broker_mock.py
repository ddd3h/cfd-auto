from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import csv

from app.utils.config import data_dir


@dataclass
class Order:
    ts: datetime
    symbol: str
    side: str
    qty: float
    price: float


class PaperBroker:
    def __init__(self):
        self.out = data_dir() / "paper" / "fills.csv"
        self.out.parent.mkdir(parents=True, exist_ok=True)
        if not self.out.exists():
            with open(self.out, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["ts", "symbol", "side", "qty", "price"]) 

    def place(self, order: Order) -> None:
        with open(self.out, "a", newline="") as f:
            w = csv.writer(f)
            w.writerow([order.ts.isoformat(), order.symbol, order.side, order.qty, order.price])

