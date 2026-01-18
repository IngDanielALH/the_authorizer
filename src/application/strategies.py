from abc import ABC, abstractmethod
from typing import List
from src.core.entities import Account, Transaction, AuthorizationResult
from src.core.repository import InMemoryRepository


# 1. La Interfaz (Contrato)
class OperationStrategy(ABC):
    """
    Define el contrato que deben seguir todas las operaciones.
    El Servicio (Contexto) no sabe qué estrategia está ejecutando,
    solo sabe que puede llamar a 'execute'.
    """

    @abstractmethod
    def execute(self, dto, repository: InMemoryRepository) -> AuthorizationResult:
        pass


# 2. Estrategia de Creación de Cuenta
class AccountInitializationStrategy(OperationStrategy):
    def execute(self, account_dto: Account, repository: InMemoryRepository) -> AuthorizationResult:
        # Paso A: Verificar Regla de Negocio "AccountAlreadyInitialized"
        current_account = repository.get_account()

        if current_account is not None:
            # VIOLACIÓN: La cuenta ya existe.
            # Retornamos el estado ACTUAL (sin cambios) y el error.
            return AuthorizationResult(current_account, ["account-already-initialized"])

        # Paso B: Éxito - Guardar nueva cuenta
        repository.save_account(account_dto)
        return AuthorizationResult(account_dto, [])


# 3. Estrategia de Procesamiento de Transacción
class TransactionProcessingStrategy(OperationStrategy):
    def __init__(self, rules: List):
        # Inyección de Dependencias:
        # Esta estrategia recibe una lista de Reglas (Validadores).
        # Así, si mañana agregas una regla nueva, NO modificas esta clase.
        self.rules = rules

    def execute(self, transaction_dto: Transaction, repository: InMemoryRepository) -> AuthorizationResult:
        violations = []
        current_account = repository.get_account()

        # Paso A: Ejecutar todas las reglas (Chain of Responsibility / Validadores)
        for rule in self.rules:
            # Nota: Definiremos la interfaz 'validate' en el siguiente paso
            violation = rule.validate(transaction_dto, current_account, repository)
            if violation:
                violations.append(violation)

        # Paso B: Si hay violaciones, rechazamos.
        if violations:
            # Retornamos el estado actual SIN cambios
            # Nota: Si current_account es None (no inicializada), devolvemos Account(active=False, limit=0) o similar
            # para cumplir con el contrato de salida, o simplemente None según requiera el presenter.
            return AuthorizationResult(current_account, violations)

        # Paso C: Éxito - Aplicar Efectos (Mutar Estado)
        # 1. Descontar dinero (Crear nueva instancia de Account porque es inmutable)
        new_balance = current_account.available_limit - transaction_dto.amount
        new_account_state = Account(current_account.active_card, new_balance)

        # 2. Guardar nuevo estado y agregar al historial
        repository.save_account(new_account_state)
        repository.add_transaction(transaction_dto)

        return AuthorizationResult(new_account_state, [])