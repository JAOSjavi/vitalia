"""Agrega el fondo blanco del rombo al SVG y dibuja los íconos PNG desde los mismos contornos.

Uso: python -I fondo_e_iconos.py <carpeta de salida de vectorizar.py> <carpeta pública>
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

CLARO, OSCURO, NEGRO, BLANCO = "#1FB8A6", "#0A7D72", "#201F1E", "#FFFFFF"
CORTE_X = 999.0
CAJA = (40, 40, 1920, 1920)  # x, y, ancho, alto: la del viewBox

entrada, publica = Path(sys.argv[1]), Path(sys.argv[2])
datos = json.loads((entrada / "poligonos.json").read_text(encoding="utf-8"))
verdes = [[tuple(p) for p in l] for l in datos["verdes"]]


def envolvente(puntos):
    """Casco convexo (cadena monótona): la silueta del rombo, con sus esquinas redondas."""
    pts = sorted(set(puntos))

    def cruz(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    abajo, arriba = [], []
    for p in pts:
        while len(abajo) >= 2 and cruz(abajo[-2], abajo[-1], p) <= 0:
            abajo.pop()
        abajo.append(p)
    for p in reversed(pts):
        while len(arriba) >= 2 and cruz(arriba[-2], arriba[-1], p) <= 0:
            arriba.pop()
        arriba.append(p)
    return abajo[:-1] + arriba[:-1]


silueta = envolvente([p for l in verdes for p in l])


def camino(lazos):
    return "".join("M" + " ".join(f"{x:.1f} {y:.1f}" for x, y in l) + "Z" for l in lazos)


def svg(con_texto: bool) -> str:
    negros = datos["monograma"] + datos["alas"] + (datos["texto"] if con_texto else [])
    verde = camino(verdes)
    titulo = "Jaime Lozano" if con_texto else "JL, Jaime Lozano"
    x, y, w, h = CAJA
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" role="img" aria-label="{titulo}">'
        f'<defs><clipPath id="izq"><rect width="{CORTE_X}" height="2000"/></clipPath>'
        f'<clipPath id="der"><rect x="{CORTE_X}" width="{2000 - CORTE_X}" height="2000"/></clipPath></defs>'
        f'<path fill="{BLANCO}" d="{camino([silueta])}"/>'
        f'<path clip-path="url(#izq)" fill="{CLARO}" fill-rule="evenodd" d="{verde}"/>'
        f'<path clip-path="url(#der)" fill="{OSCURO}" fill-rule="evenodd" d="{verde}"/>'
        f'<path fill="{NEGRO}" fill-rule="evenodd" d="{camino([[tuple(p) for p in l] for l in negros])}"/>'
        "</svg>\n"
    )


publica.mkdir(parents=True, exist_ok=True)
(publica / "logo-jaime-lozano.svg").write_text(svg(True), encoding="utf-8")
(publica / "logo-jl.svg").write_text(svg(False), encoding="utf-8")


def mascara(lazos, escala, desplazamiento, lado):
    """Relleno par-impar: cada lazo invierte lo que tapa, así los huecos quedan vacíos."""
    total = Image.new("L", (lado, lado), 0)
    for lazo in lazos:
        capa = Image.new("L", (lado, lado), 0)
        ImageDraw.Draw(capa).polygon(
            [((x - desplazamiento[0]) * escala, (y - desplazamiento[1]) * escala) for x, y in lazo],
            fill=255,
        )
        total = ImageChops.logical_xor(total.convert("1"), capa.convert("1")).convert("L")
    return total


def icono(lado: int, relleno: float, fondo: str | None, nombre: str):
    """El ícono sin texto, centrado con un margen; se dibuja a 4x y se reduce para suavizar."""
    grande = lado * 4
    util = grande * (1 - 2 * relleno)
    escala = util / CAJA[2]
    margen = grande * relleno
    desplazamiento = (CAJA[0] - margen / escala, CAJA[1] - margen / escala)
    lienzo = Image.new("RGBA", (grande, grande), fondo or (0, 0, 0, 0))
    negros = [[tuple(p) for p in l] for l in datos["monograma"] + datos["alas"]]
    m_blanco = mascara([silueta], escala, desplazamiento, grande)
    m_verde = mascara(verdes, escala, desplazamiento, grande)
    m_negro = mascara(negros, escala, desplazamiento, grande)
    corte = int((CORTE_X - desplazamiento[0]) * escala)
    izquierda = Image.new("L", (grande, grande), 0)
    ImageDraw.Draw(izquierda).rectangle([0, 0, corte, grande], fill=255)
    derecha = ImageChops.invert(izquierda)
    lienzo.paste(BLANCO, mask=m_blanco)
    lienzo.paste(CLARO, mask=ImageChops.multiply(m_verde, izquierda))
    lienzo.paste(OSCURO, mask=ImageChops.multiply(m_verde, derecha))
    lienzo.paste(NEGRO, mask=m_negro)
    lienzo.resize((lado, lado), Image.Resampling.LANCZOS).save(publica / nombre)
    print(nombre, lado)


icono(32, 0.02, None, "favicon-32.png")
icono(180, 0.10, "#FFFFFF", "apple-touch-icon.png")
icono(192, 0.06, None, "icono-192.png")
icono(512, 0.06, None, "icono-512.png")
# Android recorta los íconos "maskable" en círculo: el logo va dentro del 80 % central.
icono(512, 0.16, "#FFFFFF", "icono-512-recortable.png")
for f in sorted(publica.iterdir()):
    print(f.name, f.stat().st_size)
