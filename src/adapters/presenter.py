import json
from dataclasses import asdict
from src.core.entities import AuthorizationResult, Account


class JsonPresenter:
    @staticmethod
    def to_json(result: AuthorizationResult) -> str:
        """
        Convierte el resultado de dominio a la estructura JSON requerida.
        Mapea snake_case (Python) a kebab-case (JSON).
        """
        output = {
            "account": {},
            "violations": result.violations
        }

        if result.account:
            output["account"] = {
                "active-card": result.account.active_card,
                "available-limit": result.account.available_limit
            }

        # Nota: Si result.account es None (ej. fallo al inicializar),
        # se imprime "account": {} según convenciones habituales,
        # o se mantiene vacío.

        return json.dumps(output)