from collections import deque

from fintech_core.domain.account import Account
from fintech_core.domain.exceptions import InvalidAccountError
from fintech_core.domain.transaction import Transaction
from fintech_core.fraud.detector import FraudDetectionEngine
from fintech_core.services.fees import FeeCalculator


class LedgerService:
    def __init__(
        self,
        fraud_engine: FraudDetectionEngine | None = None,
        fee_calculator: FeeCalculator | None = None,
    ) -> None:
        self._accounts: dict[str, Account] = {}
        self._queue: deque[Transaction] = deque()
        self._ledger: list[Transaction] = []
        self._fraud_engine: FraudDetectionEngine = (
            fraud_engine if fraud_engine is not None else FraudDetectionEngine()
        )
        self._fee_calculator: FeeCalculator = (
            fee_calculator if fee_calculator is not None else FeeCalculator()
        )

    @property
    def ledger(self) -> tuple[Transaction, ...]:
        return tuple(self._ledger)

    def register_account(self, account: Account) -> None:
        if account.account_id in self._accounts:
            raise InvalidAccountError("La cuenta ya existe.")

        self._accounts[account.account_id] = account

    def get_account(self, account_id: str) -> Account:
        if account_id not in self._accounts:
            raise InvalidAccountError("La cuenta que busca no existe.")

        return self._accounts[account_id]

    def enqueue(self, transaction: Transaction) -> None:
        self._queue.append(transaction)
