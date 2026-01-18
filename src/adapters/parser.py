import json
from datetime import datetime
from typing import Union
from src.core.entities import Account, Transaction


class JsonParser:
    @staticmethod
    def parse_line(line: str) -> Union[Account, Transaction, None]:
        try:
            data = json.loads(line)

            # Caso 1: Es una creación de cuenta
            if "account" in data:
                acc_data = data["account"]
                return Account(
                    active_card=acc_data["active-card"],
                    available_limit=acc_data["available-limit"]
                )

            # Caso 2: Es una transacción
            if "transaction" in data:
                tx_data = data["transaction"]

                # Manejo de Fechas:
                # El formato esperado es: "2019-02-13T10:00:00.000Z"
                # strptime es la forma más compatible entre versiones de Python
                # La 'Z' indica UTC.
                time_str = tx_data["time"]
                # Eliminamos la 'Z' para parsear y luego podríamos asignar timezone,
                # pero para comparar intervalos simples, parsearlo así es suficiente
                # siempre que todas vengan en Z.
                dt_object = datetime.strptime(time_str.replace("Z", ""), "%Y-%m-%dT%H:%M:%S.%f")

                return Transaction(
                    merchant=tx_data["merchant"],
                    amount=tx_data["amount"],
                    time=dt_object
                )

            # Si es un JSON válido pero no tiene las llaves esperadas
            return None

        except (json.JSONDecodeError, KeyError, ValueError):
            # Si el JSON está roto o faltan campos obligatorios, retornamos None
            # En producción, aquí agregarías un log de error.
            return None
