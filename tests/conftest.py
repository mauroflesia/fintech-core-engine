from decimal import Decimal

import pytest

from fintech_core.domain.account import Account
from fintech_core.domain.enums import AccountType
from fintech_core.fraud.detector import FraudDetectionEngine
from fintech_core.services.fees import FeeCalculator
from fintech_core.services.ledger import LedgerService


@pytest.fixture
def bank_account() -> Account:
    return Account(
        owner="Alice",
        account_type=AccountType.BANK_ACCOUNT,
        initial_balance=Decimal("1000.00"),
    )


@pytest.fixture
def wallet_account() -> Account:
    return Account(
        owner="Bob",
        account_type=AccountType.DIGITAL_WALLET,
        initial_balance=Decimal("500.00"),
    )


@pytest.fixture
def fee_calculator() -> FeeCalculator:
    return FeeCalculator()


@pytest.fixture
def fraud_engine() -> FraudDetectionEngine:
    return FraudDetectionEngine(
        max_transactions=3, window_seconds=60, max_amount=Decimal("5000.00")
    )


@pytest.fixture
def ledger_service(
    bank_account: Account,
    wallet_account: Account,
    fraud_engine: FraudDetectionEngine,
    fee_calculator: FeeCalculator,
) -> LedgerService:
    service = LedgerService(fraud_engine=fraud_engine, fee_calculator=fee_calculator)
    service.register_account(bank_account)
    service.register_account(wallet_account)
    return service
