import sys
from src.adapters.parser import JsonParser
from src.adapters.presenter import JsonPresenter
from src.application.service import AuthorizerService


def main():
    # 1. Inicialización (Composition Root)
    # Instanciamos el servicio que ya contiene el repositorio y las reglas.
    authorizer = AuthorizerService()

    # 2. Loop de Procesamiento (Stream)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        # A. Adaptador de Entrada (Raw String -> DTO)
        dto = JsonParser.parse_line(line)

        # Si la línea no es válida (JSON roto o estructura desconocida), la ignoramos
        if not dto:
            continue

        # B. Capa de Aplicación (Procesamiento)
        # El servicio orquesta la lógica y actualiza el estado si es necesario
        result = authorizer.process(dto)

        # C. Adaptador de Salida (DTO -> JSON String)
        output_json = JsonPresenter.to_json(result)

        # D. Salida (Stdout)
        print(output_json)


if __name__ == "__main__":
    main()