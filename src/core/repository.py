from datetime import datetime, timedelta
from typing import List, Optional
from src.core.entities import Account, Transaction


class InMemoryRepository:
    def __init__(self):
        self._account: Optional[Account] = None
        self._transactions: List[Transaction] = []

    def save_account(self, account: Account) -> None:
        """Guarda o actualiza la cuenta."""
        self._account = account

    def get_account(self) -> Optional[Account]:
        """Obtiene el estado actual de la cuenta."""
        return self._account

    def add_transaction(self, transaction: Transaction) -> None:
        """Agrega una transacción exitosa al historial."""
        self._transactions.append(transaction)

    def get_history(self) -> List[Transaction]:
        """Devuelve todo el historial (útil para debug)."""
        return self._transactions

    def get_transactions_in_window(self, end_time: datetime, minutes: int) -> List[Transaction]:
        """
        OPTIMIZACIÓN: Devuelve solo las transacciones ocurridas en los últimos N minutos.
        Esto evita que las Reglas tengan que iterar sobre transacciones de hace 10 años.
        """
        start_time = end_time - timedelta(minutes=minutes)

        # En un escenario real con millones de datos, aquí usaríamos búsqueda binaria
        # o simplemente iteraríamos de atrás hacia adelante hasta salir del rango.
        # Por ahora, un filtro simple es suficiente.
        recent_txs = [
            tx for tx in self._transactions
            if tx.time >= start_time
        ]
        return recent_txs

    def clear(self):
        """Para limpiar estado entre tests."""
        self._account = None
        self._transactions = []