import unittest
from datetime import datetime, timedelta
from src.core.entities import Account, Transaction
from src.application.service import AuthorizerService


class TestAuthorizerFlow(unittest.TestCase):
    def setUp(self):
        self.service = AuthorizerService()

    def test_complete_scenario(self):
        # 1. Crear Cuenta
        acc_dto = Account(active_card=True, available_limit=100)
        result = self.service.process(acc_dto)
        self.assertEqual(result.violations, [])
        self.assertEqual(result.account.available_limit, 100)

        # 2. Transacción Exitosa
        time_1 = datetime(2023, 1, 1, 10, 0, 0)
        tx_1 = Transaction("Burger King", 20, time_1)
        result = self.service.process(tx_1)
        self.assertEqual(result.violations, [])
        self.assertEqual(result.account.available_limit, 80)  # 100 - 20

        # 3. Transacción Fallida (Límite Insuficiente)
        tx_fail = Transaction("MacBook", 90, time_1)  # Solo quedan 80
        result = self.service.process(tx_fail)
        self.assertEqual(result.violations, ["insufficient-limit"])
        self.assertEqual(result.account.available_limit, 80)  # No debe cambiar

        # 4. Transacción Duplicada (Mismo merchant/monto/tiempo cercano)
        # Reenviamos tx_1 (Burger King, 20)
        result = self.service.process(tx_1)
        self.assertEqual(result.violations, ["doubled-transaction"])

    def test_account_already_initialized(self):
        acc = Account(True, 100)
        self.service.process(acc)

        # Intentar crearla de nuevo
        result = self.service.process(acc)
        self.assertEqual(result.violations, ["account-already-initialized"])


if __name__ == '__main__':
    unittest.main()