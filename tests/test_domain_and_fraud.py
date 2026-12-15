from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from fintech_core.domain.account import Account
from fintech_core.domain.enums import TransactionType
from fintech_core.domain.exceptions import (
    AccountBlockedError,
    FraudAlertException,
    InsufficientFundsError,
)
from fintech_core.domain.transaction import Transaction
from fintech_core.fraud.detector import FraudDetectionEngine


def test_withdraw_insufficent_funds_raises_error(bank_account: Account) -> None:
    with pytest.raises(InsufficientFundsError):
        bank_account.withdraw(Decimal("1500.00"))

    assert bank_account.balance == Decimal("1000.00")


def test_blocked_account_rejects_deposit_and_withdrawal(bank_account: Account) -> None:
    bank_account.block()
    with pytest.raises(AccountBlockedError):
        bank_account.deposit(Decimal("100.00"))
    with pytest.raises(AccountBlockedError):
        bank_account.withdraw(Decimal("100.00"))


def test_fraud_engine_flags_rapid_burst(fraud_engine: FraudDetectionEngine) -> None:
    base_time = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)

    for offset in (0, 10, 20):
        tx = Transaction(
            amount=Decimal("100.00"),
            transaction_type=TransactionType.WITHDRAWAL,
            source_account_id="acc-1",
            timestamp=base_time + timedelta(seconds=offset),
        )
        fraud_engine.evaluate(tx)
    fourth_tx = Transaction(
        amount=Decimal("100.00"),
        transaction_type=TransactionType.WITHDRAWAL,
        source_account_id="acc-1",
        timestamp=base_time + timedelta(seconds=30),
    )
    with pytest.raises(FraudAlertException):
        fraud_engine.evaluate(fourth_tx)


def test_fraud_engine_sliding_window_expires_old_events(
    fraud_engine: FraudDetectionEngine,
) -> None:
    base_time = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)

    for offset in (0, 10, 20):
        tx = Transaction(
            amount=Decimal("100.00"),
            transaction_type=TransactionType.WITHDRAWAL,
            source_account_id="acc-1",
            timestamp=base_time + timedelta(seconds=offset),
        )
        fraud_engine.evaluate(tx)

    fourth_tx = Transaction(
        amount=Decimal("100.00"),
        transaction_type=TransactionType.WITHDRAWAL,
        source_account_id="acc-1",
        timestamp=base_time + timedelta(seconds=65),
    )
    fraud_engine.evaluate(fourth_tx)

    fifth_tx = Transaction(
        amount=Decimal("100.00"),
        transaction_type=TransactionType.WITHDRAWAL,
        source_account_id="acc-1",
        timestamp=base_time + timedelta(seconds=66),
    )
    with pytest.raises(FraudAlertException):
        fraud_engine.evaluate(fifth_tx)
