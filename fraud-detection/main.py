import high_amount_rule
import velocity_rule
import geo_anomaly_rule
import json

# ここでは input は直書き。実際は text ファイル読み込みや、リクエストボディ

testJson = """
{"current_tx": {
    "tx_id": "t123",
    "user_id": "u1",
    "amount": 5000,
    "currency": "BRL",
    "country": "BR",
    "merchant_id": "m99",
    "merchant_category": "electronics",
    "channel": "online",
    "timestamp": "2024-03-15T10:30:00",
    "device_fingerprint": "abc123",
    "ip_country": "RU"
  },
  "user_history": [
    {
      "tx_id": "t100",
      "user_id": "u1",
      "amount": 1200,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m50",
      "merchant_category": "groceries",
      "channel": "online",
      "timestamp": "2024-03-01T09:00:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t101",
      "user_id": "u1",
      "amount": 850,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m51",
      "merchant_category": "restaurants",
      "channel": "pos",
      "timestamp": "2024-03-03T12:30:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t102",
      "user_id": "u1",
      "amount": 2500,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m52",
      "merchant_category": "electronics",
      "channel": "online",
      "timestamp": "2024-03-05T14:00:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t103",
      "user_id": "u1",
      "amount": 450,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m53",
      "merchant_category": "groceries",
      "channel": "online",
      "timestamp": "2024-03-07T10:15:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t104",
      "user_id": "u1",
      "amount": 3200,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m54",
      "merchant_category": "travel",
      "channel": "online",
      "timestamp": "2024-03-10T08:45:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t105",
      "user_id": "u1",
      "amount": 620,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m55",
      "merchant_category": "clothing",
      "channel": "online",
      "timestamp": "2024-03-12T16:20:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t106",
      "user_id": "u1",
      "amount": 1800,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m56",
      "merchant_category": "electronics",
      "channel": "online",
      "timestamp": "2024-03-13T11:00:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t107",
      "user_id": "u1",
      "amount": 950,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m57",
      "merchant_category": "restaurants",
      "channel": "pos",
      "timestamp": "2024-03-14T19:30:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t108",
      "user_id": "u1",
      "amount": 1100,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m58",
      "merchant_category": "groceries",
      "channel": "online",
      "timestamp": "2024-03-14T20:00:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t109",
      "user_id": "u1",
      "amount": 720,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m59",
      "merchant_category": "entertainment",
      "channel": "online",
      "timestamp": "2024-03-14T21:15:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t110",
      "user_id": "u1",
      "amount": 500,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m60",
      "merchant_category": "groceries",
      "channel": "online",
      "timestamp": "2024-03-15T10:22:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t111",
      "user_id": "u1",
      "amount": 300,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m61",
      "merchant_category": "restaurants",
      "channel": "online",
      "timestamp": "2024-03-15T10:25:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    },
    {
      "tx_id": "t112",
      "user_id": "u1",
      "amount": 400,
      "currency": "BRL",
      "country": "BR",
      "merchant_id": "m62",
      "merchant_category": "clothing",
      "channel": "online",
      "timestamp": "2024-03-15T10:28:00",
      "device_fingerprint": "abc123",
      "ip_country": "BR"
    }
  ],
  "user_profile": {
    "account_age_days": 120,
    "home_country": "BR",
    "kyc_level": 1,
    "verified_devices": ["abc123"]
  }
}
"""

def main():
    input_data = json.loads(testJson)
    print("Current transaction:", input_data["current_tx"])

    rules = [
        high_amount_rule,
        velocity_rule,
        geo_anomaly_rule,
        #TODO もっと
    ]

    # ルールを評価して結果を収集
    triggered_rules = []
    score = 0

    for rule in rules:
        result = rule.execute(input_data)
        if result is not None:  # ルールに該当した場合
            triggered_rules.append({
                "rule": result.rule,
                "weight": result.weight,
                "details": result.details.__dict__  # dataclassを辞書に変換
            })
            score += result.weight

    # スコアを0-100にクリップ
    risk_score = min(score, 100)

    # アクション判定
    if risk_score >= 70:
        action = "block"
    elif risk_score >= 40:
        action = "challenge"
    elif risk_score >= 20:
        action = "monitor"
    else:
        action = "approve"

    # 結果を出力
    output = {
        "tx_id": input_data["current_tx"]["tx_id"],
        "risk_score": risk_score,
        "triggered_rules": triggered_rules,
        "action": action,
        "reasoning": f"{len(triggered_rules)} rule(s) triggered with total score {risk_score}"
    }

    print("\n=== Fraud Detection Result ===")
    print(json.dumps(output, indent=2, ensure_ascii=False))
    

if __name__ == "__main__":
    main()
