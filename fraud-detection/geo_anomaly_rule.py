from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime, timedelta


@dataclass
class GeoAnomalyDetails:
    """geo_anomalyルール固有の詳細情報"""
    ip_country: str
    country: str
    countries_mismatch: bool
    past_30days_ip_countries: List[str]
    is_new_ip_country: bool


@dataclass
class RuleResult:
    """ルール評価結果の共通形式"""
    rule: str
    weight: int
    details: GeoAnomalyDetails


def execute(input) -> Optional[RuleResult]:
    """
    地理的異常検知ルール
    - ip_country と country が異なる
    - かつ過去30日にその ip_country からのアクセスがない
    weight=40
    """
    current_tx = input["current_tx"]
    user_history = input["user_history"]

    ip_country = current_tx["ip_country"]
    country = current_tx["country"]

    # ip_countryとcountryが同じ場合は異常なし
    if ip_country == country:
        return None

    # 現在の取引タイムスタンプを解析
    current_timestamp = datetime.fromisoformat(current_tx["timestamp"].replace('Z', '+00:00'))
    thirty_days_ago = current_timestamp - timedelta(days=30)

    # 過去30日間のip_countryを収集
    past_ip_countries = set()

    for tx in user_history:
        tx_timestamp = datetime.fromisoformat(tx["timestamp"].replace('Z', '+00:00'))

        if tx_timestamp >= thirty_days_ago:
            past_ip_countries.add(tx["ip_country"])

    # 現在のip_countryが過去30日間に存在するかチェック
    is_new_ip_country = ip_country not in past_ip_countries

    # ルール判定: ip_countryとcountryが異なり、かつ新しいip_country
    if is_new_ip_country:
        details = GeoAnomalyDetails(
            ip_country=ip_country,
            country=country,
            countries_mismatch=True,
            past_30days_ip_countries=sorted(list(past_ip_countries)),
            is_new_ip_country=is_new_ip_country
        )
        return RuleResult(
            rule="geo_anomaly",
            weight=40,
            details=details
        )

    return None  # ルールに該当しない場合
