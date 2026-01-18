from abc import ABC, abstractmethod
from typing import Optional
from src.core.entities import Account, Transaction
from src.core.repository import InMemoryRepository


# 1. La Interfaz (Contrato)
class TransactionRule(ABC):
    """
    Interface para cualquier regla de negocio que valide una transacción.
    Retorna el string de la violación si falla, o None si pasa.
    """

    @abstractmethod
    def validate(self, transaction: Transaction, account: Optional[Account], repository: InMemoryRepository) -> \
            Optional[str]:
        pass


# --- REGLAS DE ESTADO DE CUENTA ---

class AccountNotInitializedRule(TransactionRule):
    def validate(self, transaction: Transaction, account: Optional[Account], repository: InMemoryRepository) -> \
            Optional[str]:
        if account is None:
            return "account-not-initialized"
        return None


class CardNotActiveRule(TransactionRule):
    def validate(self, transaction: Transaction, account: Optional[Account], repository: InMemoryRepository) -> \
            Optional[str]:
        # Si no hay cuenta, esta regla no aplica (ya falló la anterior) o retornamos None para no crashear
        if account is None:
            return None

        if not account.active_card:
            return "card-not-active"
        return None


class InsufficientLimitRule(TransactionRule):
    def validate(self, transaction: Transaction, account: Optional[Account], repository: InMemoryRepository) -> \
            Optional[str]:
        if account is None:
            return None

        if transaction.amount > account.available_limit:
            return "insufficient-limit"
        return None


# --- REGLAS DE TIEMPO / HISTORIAL (La parte divertida) ---

class HighFrequencySmallIntervalRule(TransactionRule):
    def validate(self, transaction: Transaction, account: Optional[Account], repository: InMemoryRepository) -> \
            Optional[str]:
        # Regla: No más de 3 transacciones en un intervalo de 2 minutos.

        # 1. Obtener transacciones de los últimos 2 minutos
        recent_transactions = repository.get_transactions_in_window(
            end_time=transaction.time,
            minutes=2
        )

        # 2. Contar. Nota: La transacción actual AÚN NO está en el repo,
        # así que si ya hay 3, con esta serían 4. -> RECHAZAR.
        if len(recent_transactions) >= 3:
            return "high-frequency-small-interval"

        return None


class DoubledTransactionRule(TransactionRule):
    def validate(self, transaction: Transaction, account: Optional[Account], repository: InMemoryRepository) -> \
            Optional[str]:
        # Regla: No más de 1 transacción con mismo merchant y amount en 2 minutos.

        recent_transactions = repository.get_transactions_in_window(
            end_time=transaction.time,
            minutes=2
        )

        for past_tx in recent_transactions:
            if past_tx.merchant == transaction.merchant and past_tx.amount == transaction.amount:
                return "doubled-transaction"

        return None
