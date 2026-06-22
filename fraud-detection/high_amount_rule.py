from dataclasses import dataclass
from typing import Optional
import numpy as np


@dataclass
class HighAmountDetails:
    """high_amountルール固有の詳細情報"""
    current_amount: float
    percentile_95: Optional[float]
    tx_count: int
    is_new_user: bool


@dataclass
class RuleResult:
    """ルール評価結果の共通形式"""
    rule: str
    weight: int
    details: HighAmountDetails


def execute(input) -> Optional[RuleResult]:
    """
    高額取引検知ルール
    - 金額が過去90日の取引額の95パーセンタイル以上
    - ただし取引数が10件未満の新規ユーザーは weight=15 に減衰
    """
    current_tx = input["current_tx"]
    user_history = input["user_history"]

    current_amount = current_tx["amount"]
    tx_count = len(user_history)
    is_new_user = tx_count < 10

    # 過去90日の取引額を取得
    if tx_count > 0:
        past_amounts = [tx["amount"] for tx in user_history]
        percentile_95 = float(np.percentile(past_amounts, 95))
    else:
        # 新規ユーザーの場合、該当しない
        return None

    # ルール判定: 現在の取引額が95パーセンタイル以上
    if current_amount >= percentile_95:
        weight = 15 if is_new_user else 30
        details = HighAmountDetails(
            current_amount=current_amount,
            percentile_95=percentile_95,
            tx_count=tx_count,
            is_new_user=is_new_user
        )
        return RuleResult(
            rule="high_amount",
            weight=weight,
            details=details
        )

    return None  # ルールに該当しない場合