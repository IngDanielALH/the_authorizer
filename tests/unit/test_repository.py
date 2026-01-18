import unittest
from datetime import datetime, timedelta
from src.core.entities import Transaction
from src.core.repository import InMemoryRepository


class TestInMemoryRepository(unittest.TestCase):
    def setUp(self):
        self.repo = InMemoryRepository()

    def test_get_transactions_in_window_filters_correctly(self):
        # Setup: Crear fechas
        now = datetime(2023, 1, 1, 10, 0, 0)
        one_min_ago = now - timedelta(minutes=1)
        three_min_ago = now - timedelta(minutes=3)  # Fuera de la ventana de 2 min

        # Crear transacciones
        tx_now = Transaction("M1", 10, now)
        tx_recent = Transaction("M2", 10, one_min_ago)
        tx_old = Transaction("M3", 10, three_min_ago)

        # Agregar al repo
        self.repo.add_transaction(tx_old)
        self.repo.add_transaction(tx_recent)
        self.repo.add_transaction(tx_now)

        # Act: Pedir transacciones de los últimos 2 minutos
        recent_txs = self.repo.get_transactions_in_window(end_time=now, minutes=2)

        # Assert: Debería traer 2 (now y recent), ignorar la old
        self.assertEqual(len(recent_txs), 2)
        self.assertIn(tx_now, recent_txs)
        self.assertIn(tx_recent, recent_txs)
        self.assertNotIn(tx_old, recent_txs)


if __name__ == '__main__':
    unittest.main()
