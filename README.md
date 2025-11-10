# CFD Autotrade (Rakuten)
- 30m/1h テクニカル主体の自動売買。データ→学習→バックテスト→発注→監視を一体化

## セットアップ
1) `cp .env.example .env` を編集（API/DB）
2) `make dev-up`
3) `make backtest`

## 主要コマンド
- `make paper` ペーパー運用
- `make live` 本番（--dry-runで安全確認）
- `make learn` 学習モード（リアルタイム自己学習のデモ）

## 構成
- docs/ARCHITECTURE.md 参照

## 戦略ロジック（MVP）
- 3分足中心、移動平均（5/25/75）、RSI/MACD/ATR、ボリュームZスコア、価格帯別出来高（POC/距離/HHI）を特徴量化
- ３択アクション: buy(+1)/hold(0)/sell(-1)。確信度とマージンに基づきholdで見送り
- バックテストはポジションベースでコストは売買時のみ控除

## モード
- 学習モード: `make learn` — 注文せず、仮想結果を記録しながらオンラインでモデル更新
- ペーパー: `make paper` — モックブローカーで約定ログのみ
- 本番: `make live` — ラッパ差し替えで実運用（現状はプレースホルダ）
