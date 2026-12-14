from collections import deque
from dataclasses import replace

from fintech_core.domain.account import Account
from fintech_core.domain.enums import AccountStatus, TransactionStatus, TransactionType
from fintech_core.domain.exceptions import (
    AccountBlockedError,
    FintechCoreError,
    FraudAlertException,
    InvalidAccountError,
    InvalidTransactionError,
)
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

    def _execute_movement(self, transaction: Transaction) -> tuple[Account, ...]:
        if TransactionType.DEPOSIT == transaction.transaction_type:
            if transaction.destination_account_id is None:
                raise InvalidTransactionError("La cuenta destinataria no existe.")

            dest = self.get_account(transaction.destination_account_id)
            dest.deposit(transaction.amount)
            return (dest,)

        elif TransactionType.WITHDRAWAL == transaction.transaction_type:
            if transaction.source_account_id is None:
                raise InvalidTransactionError("La cuenta destinataria no existe.")

            source = self.get_account(transaction.source_account_id)
            total = self._fee_calculator.calculate_total(
                transaction.amount, source.account_type, transaction.transaction_type
            )
            source.withdraw(total)
            return (source,)

        elif TransactionType.TRANSFER == transaction.transaction_type:
            if (
                transaction.source_account_id is None
                or transaction.destination_account_id is None
            ):
                raise InvalidTransactionError(
                    "La cuenta remitente o la cuenta destinataria no existen."
                )

            source = self.get_account(transaction.source_account_id)
            dest = self.get_account(transaction.destination_account_id)

            if dest.status == AccountStatus.BLOCKED:
                raise AccountBlockedError("La cuenta destinatario esta bloqueada.")

            total = self._fee_calculator.calculate_total(
                transaction.amount, source.account_type, transaction.transaction_type
            )
            source.withdraw(total)
            dest.deposit(transaction.amount)

            return (source, dest)

        raise InvalidTransactionError("Tipo de transacción no soportado o inexistente.")

    def process_transaction(self, transaction: Transaction) -> Transaction:
        try:
            self._fraud_engine.evaluate(transaction)
        except FraudAlertException:
            flagged_tx = replace(transaction, status=TransactionStatus.FLAGGED_FRAUD)
            self._ledger.append(flagged_tx)
            if (
                transaction.source_account_id is not None
                and transaction.source_account_id in self._accounts
            ):
                account = self._accounts[transaction.source_account_id]
                account.flag()
                account.record_transaction(flagged_tx)
            raise

        try:
            affected_accounts = self._execute_movement(transaction)
        except FintechCoreError:
            rejected_tx = replace(transaction, status=TransactionStatus.REJECTED)
            self._ledger.append(rejected_tx)
            raise

        approved_tx = replace(transaction, status=TransactionStatus.APPROVED)
        self._ledger.append(approved_tx)
        for account in affected_accounts:
            account.record_transaction(approved_tx)

        return approved_tx

    def process_queue(self) -> list[Transaction]:
        proccesed: list[Transaction] = []
        while self._queue:
            tx = self._queue.popleft()
            proccesed.append(self.process_transaction(tx))
        return proccesed
