from dataclasses import dataclass
from typing import Optional
from datetime import datetime, timedelta


@dataclass
class VelocityDetails:
    """velocityルール固有の詳細情報"""
    tx_count_last_hour: int
    tx_count_last_10min: int
    triggered_by: str  # "1hour" or "10min"
    current_timestamp: str


@dataclass
class RuleResult:
    """ルール評価結果の共通形式"""
    rule: str
    weight: int
    details: VelocityDetails


def execute(input) -> Optional[RuleResult]:
    """
    取引頻度(velocity)検知ルール
    - 直近1時間に5件以上、または直近10分に3件以上
    weight=25
    """
    current_tx = input["current_tx"]
    user_history = input["user_history"]

    # 現在の取引タイムスタンプを解析
    current_timestamp = datetime.fromisoformat(current_tx["timestamp"].replace('Z', '+00:00'))

    # 1時間前と10分前の時刻を計算
    one_hour_ago = current_timestamp - timedelta(hours=1)
    ten_min_ago = current_timestamp - timedelta(minutes=10)

    # 直近の取引をカウント
    tx_count_last_hour = 0
    tx_count_last_10min = 0

    for tx in user_history:
        tx_timestamp = datetime.fromisoformat(tx["timestamp"].replace('Z', '+00:00'))

        if tx_timestamp >= one_hour_ago:
            tx_count_last_hour += 1

        if tx_timestamp >= ten_min_ago:
            tx_count_last_10min += 1

    # ルール判定
    triggered_by = None

    if tx_count_last_10min >= 3:
        triggered_by = "10min"
    elif tx_count_last_hour >= 5:
        triggered_by = "1hour"

    if triggered_by:
        details = VelocityDetails(
            tx_count_last_hour=tx_count_last_hour,
            tx_count_last_10min=tx_count_last_10min,
            triggered_by=triggered_by,
            current_timestamp=current_tx["timestamp"]
        )
        return RuleResult(
            rule="velocity",
            weight=25,
            details=details
        )

    return None  # ルールに該当しない場合
