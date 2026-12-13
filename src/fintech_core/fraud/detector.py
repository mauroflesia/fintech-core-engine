from collections import deque
from datetime import datetime, timedelta
from decimal import Decimal

from fintech_core.domain.exceptions import FraudAlertException
from fintech_core.domain.transaction import Transaction


class FraudDetectionEngine:
    def __init__(
        self,
        max_transactions: int = 3,
        window_seconds: int = 60,
        max_amount: Decimal = Decimal("10000.00"),
    ) -> None:
        if max_transactions <= 0:
            raise ValueError("Las transacciones no pueden ser menores a cero.")

        if window_seconds <= 0:
            raise ValueError("Los segundos no pueden ser menores a cero.")

        if not isinstance(max_amount, Decimal) or max_amount <= Decimal("0"):
            raise ValueError("El monto debe ser de tipo decimal y mayor a cero.")

        self._max_transactions = max_transactions
        self._window_seconds = window_seconds
        self._max_amount = max_amount
        self._windows: dict[str, deque[datetime]] = {}

    def evaluate(self, transaction: Transaction) -> None:
        if transaction.amount > self._max_amount:
            raise FraudAlertException(
                "El monto de la transacción supera al máximo permitido."
            )

        if transaction.source_account_id is None:
            return

        account_id = transaction.source_account_id

        if account_id not in self._windows:
            self._windows[account_id] = deque()
        window = self._windows[account_id]
        cutoff = transaction.timestamp - timedelta(seconds=self._window_seconds)
        while window and window[0] < cutoff:
            window.popleft()
        if len(window) >= self._max_transactions:
            raise FraudAlertException("Se superó el limite de operaciones.")
        window.append(transaction.timestamp)
