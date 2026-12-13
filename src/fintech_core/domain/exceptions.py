class FintechCoreError(Exception):
    pass


class InsufficientFundsError(FintechCoreError):
    pass


class AccountBlockedError(FintechCoreError):
    pass


class FraudAlertException(FintechCoreError):
    pass


class InvalidTransactionError(FintechCoreError):
    pass


class InvalidAccountError(FintechCoreError):
    pass
