"""Pasa el logo de Jaime Lozano a SVG: contornos con precisión de subpíxel, sin instalar nada.

Uso: python -I vectorizar.py <imagen> <carpeta de salida>
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CLARO, OSCURO, NEGRO = "#1FB8A6", "#0A7D72", "#201F1E"  # tonos de la app (D-34) y el negro del logo
CORTE_X = 999.0  # columna donde el verde azulado pasa de claro a oscuro
UMBRAL = 0.5

imagen = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
salida = Path(sys.argv[2])
r, g, b = imagen[..., 0], imagen[..., 1], imagen[..., 2]

# Campos continuos entre 0 y 1: el borde queda donde valen 0.5, entre dos píxeles.
campo_verde = np.clip((g - r) / 100.0, 0, 1)
maximo = np.maximum(np.maximum(r, g), b)
campo_negro = np.clip((255.0 - maximo) / (255.0 - 32.0), 0, 1)
campo_negro[(g - r) > 25] = 0  # lo verde azulado no es negro


def contornos(campo: np.ndarray) -> list[list[tuple[float, float]]]:
    f = np.pad(campo, 1)
    dentro = f > UMBRAL
    tl, tr = dentro[:-1, :-1], dentro[:-1, 1:]
    br, bl = dentro[1:, 1:], dentro[1:, :-1]
    caso = tl * 8 + tr * 4 + br * 2 + bl * 1
    ys, xs = np.nonzero((caso > 0) & (caso < 15))

    def punto(arista):
        tipo, y, x = arista
        if tipo == "h":  # entre (y, x) y (y, x+1)
            a, c = f[y, x], f[y, x + 1]
            return (x + (UMBRAL - a) / (c - a), float(y))
        a, c = f[y, x], f[y + 1, x]  # entre (y, x) y (y+1, x)
        return (float(x), y + (UMBRAL - a) / (c - a))

    vecinos: dict = {}

    def unir(a1, a2):
        vecinos.setdefault(a1, []).append(a2)
        vecinos.setdefault(a2, []).append(a1)

    for y, x in zip(ys.tolist(), xs.tolist()):
        c = int(caso[y, x])
        arriba, abajo = ("h", y, x), ("h", y + 1, x)
        izquierda, derecha = ("v", y, x), ("v", y, x + 1)
        tabla = {
            1: [(izquierda, abajo)], 2: [(abajo, derecha)], 3: [(izquierda, derecha)],
            4: [(arriba, derecha)], 5: [(arriba, derecha), (izquierda, abajo)],
            6: [(arriba, abajo)], 7: [(arriba, izquierda)], 8: [(arriba, izquierda)],
            9: [(arriba, abajo)], 10: [(arriba, izquierda), (abajo, derecha)],
            11: [(arriba, derecha)], 12: [(izquierda, derecha)], 13: [(derecha, abajo)],
            14: [(izquierda, abajo)],
        }
        for a1, a2 in tabla[c]:
            unir(a1, a2)

    lazos, vistos = [], set()
    for inicio in vecinos:
        if inicio in vistos:
            continue
        lazo, previo, actual = [inicio], None, inicio
        vistos.add(inicio)
        while True:
            siguientes = [v for v in vecinos[actual] if v != previo]
            if not siguientes:
                break
            siguiente = siguientes[0]
            if siguiente == inicio:
                break
            if siguiente in vistos:
                break
            vistos.add(siguiente)
            lazo.append(siguiente)
            previo, actual = actual, siguiente
        if len(lazo) > 8:
            # Del arreglo con relleno a coordenadas de la imagen: centro de píxel en +0.5.
            lazos.append([(px - 1 + 0.5, py - 1 + 0.5) for px, py in map(punto, lazo)])
    return lazos


def simplificar(puntos, tolerancia):
    """Ramer-Douglas-Peucker sobre una línea abierta."""
    if len(puntos) < 3:
        return puntos
    p = np.asarray(puntos)
    a, c = p[0], p[-1]
    d = c - a
    largo = np.hypot(*d)
    if largo == 0:
        distancias = np.hypot(*(p - a).T)
    else:
        distancias = np.abs(d[0] * (p[:, 1] - a[1]) - d[1] * (p[:, 0] - a[0])) / largo
    i = int(np.argmax(distancias))
    if distancias[i] > tolerancia:
        return simplificar(puntos[: i + 1], tolerancia)[:-1] + simplificar(puntos[i:], tolerancia)
    return [puntos[0], puntos[-1]]


def cerrado(lazo, tolerancia=0.45):
    p = np.asarray(lazo)
    lejos = int(np.argmax(np.hypot(*(p - p[0]).T)))
    mitad1 = simplificar(lazo[: lejos + 1], tolerancia)
    mitad2 = simplificar(lazo[lejos:] + [lazo[0]], tolerancia)
    return mitad1[:-1] + mitad2[:-1]


def caja(lazo):
    p = np.asarray(lazo)
    return p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max()


def camino(lazos):
    partes = []
    for lazo in lazos:
        pts = " ".join(f"{x:.1f} {y:.1f}" for x, y in lazo)
        partes.append(f"M{pts}Z")
    return "".join(partes).replace(" -", "-")


verdes = [cerrado(l) for l in contornos(campo_verde)]
negros = [cerrado(l) for l in contornos(campo_negro)]
# Quita motas: lazos diminutos que deja la compresión JPEG.
verdes = [l for l in verdes if (lambda c: (c[2] - c[0]) * (c[3] - c[1]))(caja(l)) > 400]
negros = [l for l in negros if (lambda c: (c[2] - c[0]) * (c[3] - c[1]))(caja(l)) > 60]

grupos = {"monograma": [], "texto": [], "alas": []}
for lazo in negros:
    x0, y0, x1, y1 = caja(lazo)
    centro_y = (y0 + y1) / 2
    if 1080 <= centro_y <= 1225:
        grupos["texto"].append(lazo)
    elif centro_y < 1080:
        grupos["monograma"].append(lazo)
    else:
        grupos["alas"].append(lazo)

print("lazos verdes", len(verdes), "puntos", sum(map(len, verdes)))
for nombre, lazos in grupos.items():
    print(nombre, len(lazos), "lazos,", sum(map(len, lazos)), "puntos")

CAJA = "40 40 1920 1920"


def svg(con_texto: bool) -> str:
    negro = grupos["monograma"] + grupos["alas"] + (grupos["texto"] if con_texto else [])
    verde = camino(verdes)
    titulo = "Jaime Lozano" if con_texto else "JL, Jaime Lozano"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{CAJA}" role="img" aria-label="{titulo}">'
        f"<defs><clipPath id=\"izq\"><rect x=\"0\" y=\"0\" width=\"{CORTE_X}\" height=\"2000\"/></clipPath>"
        f"<clipPath id=\"der\"><rect x=\"{CORTE_X}\" y=\"0\" width=\"{2000 - CORTE_X}\" height=\"2000\"/></clipPath></defs>"
        f'<path clip-path="url(#izq)" fill="{CLARO}" fill-rule="evenodd" d="{verde}"/>'
        f'<path clip-path="url(#der)" fill="{OSCURO}" fill-rule="evenodd" d="{verde}"/>'
        f'<path fill="{NEGRO}" fill-rule="evenodd" d="{camino(negro)}"/>'
        "</svg>\n"
    )


salida.mkdir(parents=True, exist_ok=True)
(salida / "logo-jaime-lozano.svg").write_text(svg(True), encoding="utf-8")
(salida / "logo-jl.svg").write_text(svg(False), encoding="utf-8")
(salida / "poligonos.json").write_text(
    json.dumps({"verdes": verdes, **grupos}), encoding="utf-8"
)
for nombre in ("logo-jaime-lozano.svg", "logo-jl.svg"):
    print(nombre, (salida / nombre).stat().st_size, "bytes")
