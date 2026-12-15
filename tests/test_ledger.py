from decimal import Decimal

import pytest

from fintech_core.domain.account import Account
from fintech_core.domain.enums import AccountStatus, TransactionStatus, TransactionType
from fintech_core.domain.exceptions import AccountBlockedError, FraudAlertException
from fintech_core.domain.transaction import Transaction
from fintech_core.services.ledger import LedgerService


def test_transfer_applies_fee_and_records_in_ledger(
    ledger_service: LedgerService, bank_account: Account, wallet_account: Account
) -> None:
    tx = Transaction(
        amount=Decimal("100.00"),
        transaction_type=TransactionType.TRANSFER,
        source_account_id=bank_account.account_id,
        destination_account_id=wallet_account.account_id,
    )
    result = ledger_service.process_transaction(tx)
    assert result.status == TransactionStatus.APPROVED
    assert bank_account.balance == Decimal("898.40")
    assert wallet_account.balance == Decimal("600.00")
    assert len(ledger_service.ledger) == 1


def test_transfer_to_blocked_account_is_atomic_and_records_rejected(
    ledger_service: LedgerService, bank_account: Account, wallet_account: Account
) -> None:
    wallet_account.block()
    tx = Transaction(
        amount=Decimal("100.00"),
        transaction_type=TransactionType.TRANSFER,
        source_account_id=bank_account.account_id,
        destination_account_id=wallet_account.account_id,
    )
    with pytest.raises(AccountBlockedError):
        ledger_service.process_transaction(tx)
    assert bank_account.balance == Decimal("1000.00")
    assert wallet_account.balance == Decimal("500.00")
    assert (
        len(ledger_service.ledger) == 1
        and ledger_service.ledger[0].status == TransactionStatus.REJECTED
    )


def test_fraud_alert_flags_account_and_records_in_ledger(
    ledger_service: LedgerService, bank_account: Account
) -> None:
    tx = Transaction(
        amount=Decimal("6000.00"),
        transaction_type=TransactionType.WITHDRAWAL,
        source_account_id=bank_account.account_id,
    )
    with pytest.raises(FraudAlertException):
        ledger_service.process_transaction(tx)
    assert bank_account.status == AccountStatus.FLAGGED
    assert bank_account.balance == Decimal("1000.00")
    assert ledger_service.ledger[0].status == TransactionStatus.FLAGGED_FRAUD


def test_process_queue_executes_in_fifo_order(
    ledger_service: LedgerService, bank_account: Account
) -> None:
    tx1 = Transaction(
        amount=Decimal("200.00"),
        transaction_type=TransactionType.DEPOSIT,
        destination_account_id=bank_account.account_id,
    )
    tx2 = Transaction(
        amount=Decimal("100.00"),
        transaction_type=TransactionType.WITHDRAWAL,
        source_account_id=bank_account.account_id,
    )
    ledger_service.enqueue(tx1)
    ledger_service.enqueue(tx2)
    processed = ledger_service.process_queue()
    assert len(processed) == 2
    assert processed[0].transaction_id == tx1.transaction_id
    assert processed[1].transaction_id == tx2.transaction_id
    assert bank_account.balance == Decimal("1098.40")
