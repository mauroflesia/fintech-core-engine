import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal

from fintech_core.domain.enums import TransactionStatus, TransactionType
from fintech_core.domain.exceptions import InvalidTransactionError


@dataclass(frozen=True)
class Transaction:
    amount: Decimal
    transaction_type: TransactionType
    status: TransactionStatus = TransactionStatus.PENDING
    source_account_id: str | None = None
    destination_account_id: str | None = None
    transaction_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if not isinstance(self.amount, Decimal):
            raise InvalidTransactionError("El valor debe ser de tipo Decimal.")

        if self.amount <= Decimal("0"):
            raise InvalidTransactionError("El valor debe ser mayor a 0.")

        if self.transaction_type == TransactionType.TRANSFER:
            if self.source_account_id is None or self.destination_account_id is None:
                raise InvalidTransactionError(
                    "El ID del remitente y del destinatario deben ser válidos."
                )

            if self.source_account_id == self.destination_account_id:
                raise InvalidTransactionError(
                    "El ID del remitente y del destinatario son iguales."
                )
