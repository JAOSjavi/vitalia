"""Sacar la bitácora a un archivo, por fechas y por paciente (HU-037, CA-4, D-43).

No tiene pantalla: la corre quien administra el servidor con la orden exportar-bitacora.
"""

from datetime import date, datetime, time, timedelta

from vitalia.casos_de_uso.puertos import EntradaDeBitacora, UnidadDeTrabajo
from vitalia.dominio.cuentas import COLOMBIA, DatosInvalidos
from vitalia.dominio.identidad import SISTEMA


class ExportarBitacora:
    def __init__(self, unidad: UnidadDeTrabajo) -> None:
        self._unidad = unidad

    async def ejecutar(
        self, desde: date, hasta: date, documento: str | None = None
    ) -> list[EntradaDeBitacora]:
        """Del primer momento de "desde" al último de "hasta", en la hora de Colombia."""
        if hasta < desde:
            raise DatosInvalidos({"hasta": "La fecha final va después de la inicial"})
        inicio = datetime.combine(desde, time(), tzinfo=COLOMBIA)
        fin = datetime.combine(hasta + timedelta(days=1), time(), tzinfo=COLOMBIA)
        documento = documento.strip().replace(".", "").replace(" ", "") if documento else None
        async with self._unidad.abrir(SISTEMA) as trabajo:
            return await trabajo.bitacora.exportar(inicio, fin, documento or None)
