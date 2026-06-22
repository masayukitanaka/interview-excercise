
## 課題

リアルタイム不正取引検知エンジンを実装してください。
入力された取引について、複数のルールを評価し、リスクスコアと
推奨アクションを返します。

入力:
```
  current_tx = {
    "tx_id": "t123",
    "user_id": "u1",
    "amount": 5000,
    "currency": "BRL",
    "country": "BR",
    "merchant_id": "m99",
    "merchant_category": "electronics",
    "channel": "online" | "pos" | "atm",
    "timestamp": "2024-03-15T10:30:00",
    "device_fingerprint": "abc123",
    "ip_country": "RU"
  }
  user_history = [過去90日の取引(同じ形式)...]
  user_profile = {
    "account_age_days": 120,
    "home_country": "BR",
    "kyc_level": 1 | 2 | 3,
    "verified_devices": ["abc123", ...]
  }
```

検知ルール(各ルールは weight を持つ):
1. high_amount (weight=30):
   - 金額が過去90日の取引額の95パーセンタイル以上
   - ただし取引数が10件未満の新規ユーザーは weight=15 に減衰
2. velocity (weight=25):
   - 直近1時間に5件以上、または直近10分に3件以上
3. geo_anomaly (weight=40):
   - ip_country と country が異なる
   - かつ過去30日にその ip_country からのアクセスがない
4. unverified_device (weight=20):
   - device_fingerprint が verified_devices に含まれない
   - kyc_level が 1 ならさらに +10
5. merchant_pattern (weight=15):
   - 過去30日に一度も使っていない merchant_category
   - かつ金額が同category他ユーザー平均の3倍以上
   - (他ユーザー平均は引数で渡される)
6. dormant_account (weight=35):
   - 直近30日に取引なし、かつ今回の取引が500以上
7. structuring (weight=50):
   - 直近24時間に、報告閾値(10000)を下回るギリギリの取引
     (8000〜9999)が3件以上
   - これは"分割取引による報告逃れ"の典型パターン

出力:
```
  {
    "tx_id": "t123",
    "risk_score": 75,   # 0-100、各ルールのweight合計をクリップ
    "triggered_rules": [
      {"rule": "geo_anomaly", "weight": 40, "details": {...}},
      {"rule": "high_amount", "weight": 30, "details": {...}}
    ],
    "action": "block" | "challenge" | "monitor" | "approve",
    "reasoning": "human-readable explanation"
  }
```

アクション判定:
- score >= 70: block
- score >= 40: challenge (2FA要求)
- score >= 20: monitor (承認するがフラグ)
- それ未満: approve

ルール設計の要件:
- 新しいルールを追加するときに既存コードに触らずに済む構造にする
- ルールごとに detail オブジェクトの形が異なるので、それを
  型として明示する(dataclass / TypedDict / pydantic 等)
- ルールはステートレスで純粋関数として書く
- 評価順は決定的にする(ルール名のアルファベット順)

エッジケース:
- user_history が空(新規ユーザー)でも例外を出さずに動作する
- パーセンタイル計算は取引数が少ない場合の取り扱いを考える
- structuringルールは"閾値の95-100%の範囲"が条件で、これは
  ハードコードではなく設定可能にする


## 質問事項

- コードは実行しますか？データはどうしますか？
- 単体テストは書きますか？
- 設定の方法はコードに書いていいですか？環境変数にしますか？
- コードはどの程度防御的にしますか？（=不正値チェックなどの必要性）
- 「既存コードに触らずに済む」どの程度？環境変数で設定するとか？


## 純粋関数の要件

1. 同じ入力に対して常に同じ出力を返す
2. 副作用がない
3. 外部状態に依存しない
4. 戻り値の型が一貫している

