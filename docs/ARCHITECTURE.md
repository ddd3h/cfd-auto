# アーキテクチャ概要

- data: 市場データ取得/保存（本MVPはシンセティック生成）
- features: テクニカル指標（EMA/RSI/MACD/ATR）
- labeling: 先行リターン符号・簡易トリプルバリア
- models: ベースライン分類器（MVPはsklearnベース）
- backtest: 手数料/スリッページ込みの簡易検証
- exec: モックブローカー/リスク管理
- api: FastAPI `/health` `/predict` `/signal` `/orders`
- ops: Prefectフロー雛形（train/predict/execute/report）

すべての生成物は `/data` に保存（Composeで `./cfd-autotrade-data` をマウント）。
