"""Reglas de las cuentas: documento, contraseña, mayoría de edad y datos de registro."""

import re
from dataclasses import dataclass, replace
from datetime import date, timedelta, timezone
from typing import Literal

TipoDocumento = Literal["CC", "CE", "PA", "PT"]
TIPOS_DE_DOCUMENTO: tuple[TipoDocumento, ...] = ("CC", "CE", "PA", "PT")
EDAD_MINIMA = 18
LARGO_MINIMO_DE_LA_CONTRASENA = 8

# Colombia no cambia la hora en el año.
COLOMBIA = timezone(timedelta(hours=-5), "Colombia")


class DatosInvalidos(Exception):
    """Uno o varios campos no sirven. Trae un mensaje para mostrar por cada campo."""

    def __init__(self, campos: dict[str, str]) -> None:
        super().__init__("Datos inválidos: " + ", ".join(campos))
        self.campos = campos


class MenorDeEdad(Exception):
    pass


class DocumentoYaRegistrado(Exception):
    pass


class AutorizacionDesactualizada(Exception):
    """El texto que la persona aceptó ya no es el vigente."""


class YaHayMedico(Exception):
    pass


class EnlaceInvalido(Exception):
    """El enlace no existe, ya se usó o venció."""


class ContrasenaActualIncorrecta(Exception):
    """La contraseña que confirma un cambio de la cuenta no coincide (HU-040, HU-050)."""


class DemasiadosIntentos(Exception):
    """Se equivocó demasiadas veces con la contraseña en la última hora."""


class DocumentoDeOtroPaciente(Exception):
    """El médico quiso darle a un paciente el documento que ya tiene otro (HU-040, CA-4)."""

    def __init__(self, paciente_id: str | None) -> None:
        super().__init__("El documento ya es de otra cuenta")
        self.paciente_id = paciente_id


# Fallos de contraseña permitidos en una hora al confirmar cambios de la cuenta.
FALLOS_POR_HORA = 5


@dataclass(frozen=True)
class Documento:
    tipo: TipoDocumento
    numero: str


@dataclass(frozen=True)
class DatosDelPaciente:
    documento: Documento
    nombres: str
    apellidos: str
    fecha_nacimiento: date
    telefono: str
    correo: str


@dataclass(frozen=True)
class DatosDelMedico:
    documento: Documento
    nombres: str
    apellidos: str
    correo: str


def normalizar_documento(documento: Documento) -> Documento:
    """Quita espacios, puntos y guiones: 41.652.318 y 41 652 318 son el mismo documento."""
    return replace(documento, numero=re.sub(r"[\s.\-]", "", documento.numero).upper())


def falta_del_documento(documento: Documento) -> str | None:
    if documento.tipo == "CC":
        if not re.fullmatch(r"\d{3,10}", documento.numero):
            return "La cédula debe tener entre 3 y 10 números"
    elif not re.fullmatch(r"[0-9A-Z]{3,20}", documento.numero):
        return "El número debe tener entre 3 y 20 letras o números"
    return None


def faltas_de_la_contrasena(contrasena: str, documento: Documento) -> list[str]:
    faltas = []
    if len(contrasena) < LARGO_MINIMO_DE_LA_CONTRASENA:
        faltas.append(f"Debe tener al menos {LARGO_MINIMO_DE_LA_CONTRASENA} caracteres")
    if not any(caracter.isdigit() for caracter in contrasena):
        faltas.append("Debe incluir al menos un número")
    # El documento identifica a la persona; nunca hace de contraseña (D-20).
    if documento.numero and documento.numero in re.sub(r"[\s.\-]", "", contrasena).upper():
        faltas.append("No puede contener su número de documento")
    return faltas


def edad(fecha_nacimiento: date, hoy: date) -> int:
    cumplio = (hoy.month, hoy.day) >= (fecha_nacimiento.month, fecha_nacimiento.day)
    return hoy.year - fecha_nacimiento.year - (0 if cumplio else 1)


def revisar_paciente(datos: DatosDelPaciente, contrasena: str, hoy: date) -> DatosDelPaciente:
    """Normaliza y revisa el registro. Lanza DatosInvalidos o MenorDeEdad."""
    return _revisar_datos_del_paciente(datos, hoy, contrasena)


def revisar_correccion(datos: DatosDelPaciente, hoy: date) -> DatosDelPaciente:
    """Lo que el médico corrige de un paciente: las mismas reglas del registro (HU-040, CA-3)."""
    return _revisar_datos_del_paciente(datos, hoy, None)


def revisar_contacto(telefono: str | None, correo: str) -> tuple[str | None, str]:
    """El teléfono y el correo que cambia el propio usuario (HU-040, CA-1).

    Sin teléfono es el médico, que no lo tiene en su cuenta. Lanza DatosInvalidos.
    """
    telefono = None if telefono is None else _telefono_limpio(telefono)
    correo = correo.strip().lower()
    campos: dict[str, str] = {}
    if telefono is not None and not re.fullmatch(r"\+?\d{7,15}", telefono):
        campos["telefono"] = "Escriba un teléfono de 7 a 15 números"
    if not _correo_valido(correo):
        campos["correo"] = "Escriba un correo válido"
    if campos:
        raise DatosInvalidos(campos)
    return telefono, correo


def revisar_contrasena_nueva(nueva: str, documento: Documento) -> None:
    """Las mismas reglas del registro (HU-050, CA-2). Lanza DatosInvalidos."""
    if faltas := faltas_de_la_contrasena(nueva, documento):
        raise DatosInvalidos({"nueva": ". ".join(faltas)})


def _revisar_datos_del_paciente(
    datos: DatosDelPaciente, hoy: date, contrasena: str | None
) -> DatosDelPaciente:
    datos = replace(
        datos,
        documento=normalizar_documento(datos.documento),
        nombres=datos.nombres.strip(),
        apellidos=datos.apellidos.strip(),
        telefono=_telefono_limpio(datos.telefono),
        correo=datos.correo.strip().lower(),
    )
    campos = _faltas_comunes(datos.documento, datos.nombres, datos.apellidos, datos.correo)
    if not re.fullmatch(r"\+?\d{7,15}", datos.telefono):
        campos["telefono"] = "Escriba un teléfono de 7 a 15 números"
    if datos.fecha_nacimiento > hoy:
        campos["fecha_nacimiento"] = "La fecha de nacimiento no puede ser futura"
    if contrasena is not None and (faltas := faltas_de_la_contrasena(contrasena, datos.documento)):
        campos["contrasena"] = ". ".join(faltas)
    if campos:
        raise DatosInvalidos(campos)
    if edad(datos.fecha_nacimiento, hoy) < EDAD_MINIMA:
        raise MenorDeEdad()
    return datos


def _telefono_limpio(telefono: str) -> str:
    return re.sub(r"[\s\-()]", "", telefono)


def _correo_valido(correo: str) -> bool:
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", correo) is not None


def revisar_medico(datos: DatosDelMedico, contrasena: str) -> DatosDelMedico:
    datos = replace(
        datos,
        documento=normalizar_documento(datos.documento),
        nombres=datos.nombres.strip(),
        apellidos=datos.apellidos.strip(),
        correo=datos.correo.strip().lower(),
    )
    campos = _faltas_comunes(datos.documento, datos.nombres, datos.apellidos, datos.correo)
    if faltas := faltas_de_la_contrasena(contrasena, datos.documento):
        campos["contrasena"] = ". ".join(faltas)
    if campos:
        raise DatosInvalidos(campos)
    return datos


def _faltas_comunes(
    documento: Documento, nombres: str, apellidos: str, correo: str
) -> dict[str, str]:
    campos: dict[str, str] = {}
    if falta := falta_del_documento(documento):
        campos["numero_documento"] = falta
    if not nombres:
        campos["nombres"] = "Escriba sus nombres"
    if not apellidos:
        campos["apellidos"] = "Escriba sus apellidos"
    if not _correo_valido(correo):
        campos["correo"] = "Escriba un correo válido"
    return campos
