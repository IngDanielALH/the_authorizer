import unittest
from datetime import datetime
from src.core.entities import Account, Transaction
from src.core.repository import InMemoryRepository
from src.core.rules import InsufficientLimitRule, HighFrequencySmallIntervalRule


class TestRules(unittest.TestCase):
    def setUp(self):
        self.repo = InMemoryRepository()
        self.account = Account(active_card=True, available_limit=100)

    def test_insufficient_limit_rule(self):
        rule = InsufficientLimitRule()

        # Caso 1: Saldo suficiente
        tx_ok = Transaction("KFC", 50, datetime.now())
        self.assertIsNone(rule.validate(tx_ok, self.account, self.repo))

        # Caso 2: Saldo insuficiente
        tx_fail = Transaction("Apple", 200, datetime.now())
        self.assertEqual(rule.validate(tx_fail, self.account, self.repo), "insufficient-limit")

    def test_high_frequency_rule(self):
        rule = HighFrequencySmallIntervalRule()
        now = datetime(2023, 1, 1, 10, 0, 0)

        # Llenamos el repo con 3 transacciones recientes
        for _ in range(3):
            self.repo.add_transaction(Transaction("Shop", 10, now))

        # Intentamos una 4ta transacción
        tx_fourth = Transaction("Shop", 10, now)

        # Debe fallar porque ya hay 3
        violation = rule.validate(tx_fourth, self.account, self.repo)
        self.assertEqual(violation, "high-frequency-small-interval")


if __name__ == '__main__':
    unittest.main()