from decimal import Decimal

import pytest

from fintech_core.domain.enums import AccountType, TransactionType
from fintech_core.services.fees import FeeCalculator


@pytest.mark.parametrize(
    ("amount", "account_type", "transaction_type", "expected"),
    [
        (
            Decimal("100.00"),
            AccountType.BANK_ACCOUNT,
            TransactionType.DEPOSIT,
            Decimal("0.00"),
        ),
        (
            Decimal("100.00"),
            AccountType.BANK_ACCOUNT,
            TransactionType.TRANSFER,
            Decimal("1.00"),
        ),
        (
            Decimal("100.00"),
            AccountType.DIGITAL_WALLET,
            TransactionType.TRANSFER,
            Decimal("0.50"),
        ),
        (
            Decimal("125.50"),
            AccountType.DIGITAL_WALLET,
            TransactionType.WITHDRAWAL,
            Decimal("0.63"),
        ),
    ],
)
def test_calculate_commission(
    fee_calculator: FeeCalculator,
    amount: Decimal,
    account_type: AccountType,
    transaction_type: TransactionType,
    expected: Decimal,
) -> None:
    commission = fee_calculator.calculate_commission(
        amount, account_type, transaction_type
    )
    assert commission == expected


@pytest.mark.parametrize(
    ("amount", "account_type", "transaction_type", "expected_total"),
    [
        (
            Decimal("200.00"),
            AccountType.BANK_ACCOUNT,
            TransactionType.DEPOSIT,
            Decimal("200.00"),
        ),
        (
            Decimal("100.00"),
            AccountType.BANK_ACCOUNT,
            TransactionType.TRANSFER,
            Decimal("101.60"),
        ),
        (
            Decimal("100.00"),
            AccountType.DIGITAL_WALLET,
            TransactionType.WITHDRAWAL,
            Decimal("101.10"),
        ),
    ],
)
def test_calculate_total_with_tax(
    fee_calculator: FeeCalculator,
    amount: Decimal,
    account_type: AccountType,
    transaction_type: TransactionType,
    expected_total: Decimal,
) -> None:
    total = fee_calculator.calculate_total(amount, account_type, transaction_type)
    assert total == expected_total
