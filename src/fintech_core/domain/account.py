import uuid
from decimal import Decimal

from fintech_core.domain.enums import AccountStatus, AccountType
from fintech_core.domain.exceptions import (
    AccountBlockedError,
    InsufficientFundsError,
    InvalidAccountError,
    InvalidTransactionError,
)
from fintech_core.domain.transaction import Transaction


class Account:
    def __init__(
        self,
        owner: str,
        account_id: str | None = None,
        account_type: AccountType = AccountType.BANK_ACCOUNT,
        initial_balance: Decimal = Decimal("0.00"),
    ) -> None:
        if owner.strip() == "":
            raise InvalidAccountError(
                "El dueño de la cuenta debe tener un nombre válido."
            )

        if not isinstance(initial_balance, Decimal):
            raise InvalidAccountError("El valor debe ser de tipo Decimal.")

        if initial_balance < Decimal("0"):
            raise InvalidAccountError("El saldo inicial no puede ser negativo.")

        self._owner = owner.strip()
        self._balance = initial_balance
        self._status = AccountStatus.ACTIVE
        self._transactions: list[Transaction] = []
        self._account_id: str = (
            account_id if account_id is not None else str(uuid.uuid4())
        )
        self._account_type = account_type

    @property
    def account_id(self) -> str:
        return self._account_id

    @property
    def owner(self) -> str:
        return self._owner

    @property
    def account_type(self) -> AccountType:
        return self._account_type

    @property
    def balance(self) -> Decimal:
        return self._balance

    @property
    def status(self) -> AccountStatus:
        return self._status

    @property
    def transactions(self) -> tuple[Transaction, ...]:
        return tuple(self._transactions)

    def _validate_operation(self, amount: Decimal) -> None:
        if self._status == AccountStatus.BLOCKED:
            raise AccountBlockedError("La cuenta esta bloqueada.")

        if not isinstance(amount, Decimal) or amount <= Decimal("0"):
            raise InvalidTransactionError("El monto debe ser un número mayor a 0.")

    def deposit(self, amount: Decimal) -> None:
        self._validate_operation(amount)
        self._balance += amount

    def withdraw(self, amount: Decimal) -> None:
        self._validate_operation(amount)
        if amount > self._balance:
            raise InsufficientFundsError("No hay saldo suficiente.")

        self._balance -= amount

    def block(self) -> None:
        self._status = AccountStatus.BLOCKED

    def flag(self) -> None:
        self._status = AccountStatus.FLAGGED

    def activate(self) -> None:
        self._status = AccountStatus.ACTIVE

    def record_transaction(self, transaction: Transaction) -> None:
        self._transactions.append(transaction)
