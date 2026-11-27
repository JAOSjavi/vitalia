"""Reglas de la foto de perfil (HU-049).

La pantalla la recorta en cuadrado, la reduce y la envía como JPEG. Aquí se comprueba que lo
sea y se le quitan los metadatos: la ubicación del GPS, la cámara y la fecha viajan en ellos.
"""

# Ya reducida en el equipo pesa unas decenas de KB; el tope deja margen.
TAMANO_MAXIMO_DE_LA_FOTO = 1_000_000
TIPO_DE_LA_FOTO = "image/jpeg"

_INICIO = b"\xff\xd8"
_INICIO_DE_LA_IMAGEN = 0xDA
_COMENTARIO = 0xFE
# APP1 a APP15: EXIF, XMP, perfiles de cámara. APP0 (JFIF) solo describe la imagen y se deja.
_METADATOS = range(0xE1, 0xF0)


class FotoInvalida(Exception):
    """No es una foto JPEG o pesa más de lo permitido."""


def foto_limpia(contenido: bytes) -> bytes:
    """Devuelve la misma imagen sin metadatos. Lanza FotoInvalida.

    Un JPEG es una fila de segmentos, cada uno con su marcador y su largo, hasta el que abre la
    imagen comprimida. Se copian todos menos los de metadatos y los comentarios.
    """
    if len(contenido) > TAMANO_MAXIMO_DE_LA_FOTO or not contenido.startswith(_INICIO):
        raise FotoInvalida()
    salida = bytearray(_INICIO)
    posicion = len(_INICIO)
    while posicion + 4 <= len(contenido):
        if contenido[posicion] != 0xFF:
            raise FotoInvalida()
        marcador = contenido[posicion + 1]
        if marcador == 0xFF:
            # Relleno permitido entre segmentos.
            posicion += 1
            continue
        if marcador == _INICIO_DE_LA_IMAGEN:
            salida += contenido[posicion:]
            return bytes(salida)
        largo = int.from_bytes(contenido[posicion + 2 : posicion + 4], "big")
        fin = posicion + 2 + largo
        if largo < 2 or fin > len(contenido):
            raise FotoInvalida()
        if marcador not in _METADATOS and marcador != _COMENTARIO:
            salida += contenido[posicion:fin]
        posicion = fin
    raise FotoInvalida()
