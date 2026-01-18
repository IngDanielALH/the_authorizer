from typing import List
from src.core.entities import Account, Transaction, AuthorizationResult
from src.core.repository import InMemoryRepository
from src.application.strategies import AccountInitializationStrategy, TransactionProcessingStrategy
from src.core.rules import (
    AccountNotInitializedRule,
    CardNotActiveRule,
    InsufficientLimitRule,
    HighFrequencySmallIntervalRule,
    DoubledTransactionRule
)


class AuthorizerService:
    def __init__(self):
        # 1. Instanciamos el Estado (Repositorio)
        # En una app real, esto podría venir inyectado desde main.py
        self.repository = InMemoryRepository()

        # 2. Configuramos las Reglas de Negocio para Transacciones
        # Aquí definimos el ORDEN de validación.
        transaction_rules = [
            AccountNotInitializedRule(),
            CardNotActiveRule(),
            InsufficientLimitRule(),
            HighFrequencySmallIntervalRule(),
            DoubledTransactionRule()
        ]

        # 3. Preparamos las Estrategias ("Los Especialistas")
        self.account_strategy = AccountInitializationStrategy()
        self.transaction_strategy = TransactionProcessingStrategy(rules=transaction_rules)

    def process(self, dto) -> AuthorizationResult:
        """
        Método único de entrada. Recibe un DTO (Account o Transaction)
        y decide a quién delegar el trabajo.
        """

        # RUTA A: Es una creación de cuenta
        if isinstance(dto, Account):
            return self.account_strategy.execute(dto, self.repository)

        # RUTA B: Es una transacción
        if isinstance(dto, Transaction):
            return self.transaction_strategy.execute(dto, self.repository)

        # Caso borde (por si acaso llega algo raro)
        raise ValueError(f"DTO no soportado: {type(dto)}")