# API

- GET `/health`: 稼働確認
- POST `/predict`: 入力=最新バー群、出力=`{"action": -1|0|1, "proba": {"-1": p, "0": p, "1": p}}`
- POST `/signal`: ルール/モデル適用の３択アクション。`action_text` を付与（buy/sell/hold）
- POST `/orders`: 新規/決済（ドライラン可）
