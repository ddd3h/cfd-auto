# TODO (initial)

## P1: 最小構成
- [ ] データレイヤ: OHLCV取得→TimescaleDB/Parquet保存（30m/1hリサンプリング）
- [ ] 特徴量: EMA/RSI/MACD/BB/ATR/ADXのバー確定計算
- [ ] ラベリング: 先行リターン符号 + トリプルバリア（閾値はATR倍率）
- [ ] モデル: LightGBM分類 + SHAP可視化
- [ ] バックテスト: スプレッド/手数料/スリッページ、WF検証
- [ ] 執行: 楽天CFDモック + リスク管理(ATRストップ/日次-2%)
- [ ] API: FastAPI `/predict` `/signal` `/orders` 最小
- [ ] オーケストレーション: Prefectフロー（train/predict/execute）
- [ ] 監視: MLflow, Grafanaダッシュボード雛形

## P2: 運用性
- [ ] Docker化 + Makefile（dev-up/backtest/paper/live）
- [ ] CI: lint/format/test、mainでimage build
- [ ] ドキュメント: README, ARCHITECTURE, API
- [ ] 例外処理: メンテ時間/約定拒否/タイムアウトの再試行

## P3: 拡張
- [ ] レジーム判定 + メタラベリング
- [ ] 指標カレンダーに基づく取引停止ウィンドウ
- [ ] マルチ銘柄PF + リスク配分（目標ボラ）
