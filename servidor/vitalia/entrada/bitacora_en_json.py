"""La bitácora como JSON de líneas: un registro por línea, liviano y fácil de buscar (D-43).

Se abre con cualquier editor; para buscar, por ejemplo, todo lo de un paciente basta con
buscar su documento.
"""

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from vitalia.casos_de_uso.puertos import EntradaDeBitacora
from vitalia.dominio.cuentas import COLOMBIA


def como_diccionario(entrada: EntradaDeBitacora) -> dict[str, Any]:
    return {
        "fecha": entrada.fecha.astimezone(COLOMBIA).isoformat(timespec="seconds"),
        "rol": entrada.rol,
        "usuario": entrada.usuario,
        "paciente": entrada.paciente,
        "documento_paciente": entrada.documento_paciente,
        "accion": entrada.accion,
        "objeto": entrada.objeto,
        "detalle": entrada.detalle,
    }


def escribir(entradas: Sequence[EntradaDeBitacora], ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8", newline="\n") as archivo:
        for entrada in entradas:
            archivo.write(json.dumps(como_diccionario(entrada), ensure_ascii=False) + "\n")
