"""An empty account that a test keeps in its pre-state."""

from execution_testing import Account


class EmptyAccount(Account):
    """An account without nonce, balance, code and storage that stays."""

    def __bool__(self) -> bool:
        """Count as present, so the empty account is kept in the pre-state."""
        return True
