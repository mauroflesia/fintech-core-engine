from decimal import ROUND_HALF_UP, Decimal

from fintech_core.domain.enums import AccountType, TransactionType
from fintech_core.domain.exceptions import InvalidTransactionError


class FeeCalculator:
    BANK_COMMISSION_RATE = Decimal("0.01")
    WALLET_COMMISSION_RATE = Decimal("0.005")
    TAX_RATE = Decimal("0.006")
    CENTS = Decimal("0.01")

    def _validate_amount(self, amount: Decimal) -> None:
        if not isinstance(amount, Decimal) or amount <= Decimal("0"):
            raise InvalidTransactionError(
                "El monto debe ser de tipo Decimal y mayor a 0"
            )

    def _round(self, value: Decimal) -> Decimal:
        return value.quantize(self.CENTS, rounding=ROUND_HALF_UP)

    def calculate_commission(
        self,
        amount: Decimal,
        account_type: AccountType,
        transaction_type: TransactionType,
    ) -> Decimal:
        self._validate_amount(amount)
        if transaction_type == TransactionType.DEPOSIT:
            return Decimal("0.00")

        if account_type == AccountType.BANK_ACCOUNT:
            return self._round(amount * self.BANK_COMMISSION_RATE)

        if account_type == AccountType.DIGITAL_WALLET:
            return self._round(amount * self.WALLET_COMMISSION_RATE)

    def calculate_tax(
        self, amount: Decimal, transaction_type: TransactionType
    ) -> Decimal:
        self._validate_amount(amount)
        if transaction_type == TransactionType.DEPOSIT:
            return Decimal("0.00")
        else:
            return self._round(amount * self.TAX_RATE)

    def calculate_total(
        self,
        amount: Decimal,
        account_type: AccountType,
        transaction_type: TransactionType,
    ) -> Decimal:
        commission = self.calculate_commission(amount, account_type, transaction_type)
        tax = self.calculate_tax(amount, transaction_type)
        return amount + commission + tax
