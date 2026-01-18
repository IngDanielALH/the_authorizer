from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


@dataclass(frozen=True)
class Account:
    active_card: bool
    available_limit: int


@dataclass(frozen=True)
class Transaction:
    merchant: str
    amount: int
    time: datetime


@dataclass(frozen=True)
class AuthorizationResult:
    """
    Objeto que encapsula la respuesta del sistema.
    Contiene el estado final de la cuenta y la lista de violaciones (si las hubo).
    """
    account: Optional[Account]
    violations: List[str]
