"""Pasa el logo de Vitalia a vector: contornos con precisión de subpíxel, sin instalar nada.

Uso: python -I vectorizar.py <imagen del logo> <archivo de polígonos .json>

El verde azulado tiene tres tonos con bordes nítidos. Se traza la silueta de todo el verde con
precisión de subpíxel y, encima, cada tono más oscuro; al dibujarlos se recortan con la silueta.
Lo negro se divide en tres partes: la M con las manos, la palabra "vitalia" y las hojas.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

UMBRAL = 0.5
imagen = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
r, g, b = imagen[..., 0], imagen[..., 1], imagen[..., 2]

campo_verde = np.clip((g - r) / 100.0, 0, 1)
maximo = np.maximum(np.maximum(r, g), b)
campo_negro = np.clip((255.0 - maximo) / (255.0 - 39.0), 0, 1)
campo_negro[(g - r) > 25] = 0

# Tono de cada píxel verde: 0 claro, 1 medio, 2 oscuro (el más cercano en el canal verde).
TONOS_G = np.array([190.0, 156.0, 117.0])
es_verde = (g - r) > 30
tono = np.argmin(np.abs(g[..., None] - TONOS_G), axis=-1)
tono = np.where(es_verde, tono, -1)
# Se extiende unos píxeles hacia afuera para que cada capa pase un poco la silueta y el recorte
# la deje exacta, sin un hilo del tono de abajo en el borde.
for _ in range(6):
    vacio = tono < 0
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        vecino = np.roll(np.roll(tono, dy, axis=0), dx, axis=1)
        tono = np.where(vacio & (vecino >= 0) & (tono < 0), vecino, tono)


def contornos(campo):
    f = np.pad(campo, 1)
    dentro = f > UMBRAL
    caso = dentro[:-1, :-1] * 8 + dentro[:-1, 1:] * 4 + dentro[1:, 1:] * 2 + dentro[1:, :-1] * 1
    ys, xs = np.nonzero((caso > 0) & (caso < 15))

    def punto(arista):
        tipo, y, x = arista
        if tipo == "h":
            a, c = f[y, x], f[y, x + 1]
            return (x + (UMBRAL - a) / (c - a), float(y))
        a, c = f[y, x], f[y + 1, x]
        return (float(x), y + (UMBRAL - a) / (c - a))

    vecinos = {}

    def unir(a1, a2):
        vecinos.setdefault(a1, []).append(a2)
        vecinos.setdefault(a2, []).append(a1)

    for y, x in zip(ys.tolist(), xs.tolist()):
        arriba, abajo, izq, der = ("h", y, x), ("h", y + 1, x), ("v", y, x), ("v", y, x + 1)
        tabla = {1: [(izq, abajo)], 2: [(abajo, der)], 3: [(izq, der)], 4: [(arriba, der)],
                 5: [(arriba, der), (izq, abajo)], 6: [(arriba, abajo)], 7: [(arriba, izq)],
                 8: [(arriba, izq)], 9: [(arriba, abajo)], 10: [(arriba, izq), (abajo, der)],
                 11: [(arriba, der)], 12: [(izq, der)], 13: [(der, abajo)], 14: [(izq, abajo)]}
        for a1, a2 in tabla[int(caso[y, x])]:
            unir(a1, a2)

    lazos, vistos = [], set()
    for inicio in vecinos:
        if inicio in vistos:
            continue
        lazo, previo, actual = [inicio], None, inicio
        vistos.add(inicio)
        while True:
            siguientes = [v for v in vecinos[actual] if v != previo]
            if not siguientes or siguientes[0] == inicio or siguientes[0] in vistos:
                break
            vistos.add(siguientes[0])
            lazo.append(siguientes[0])
            previo, actual = actual, siguientes[0]
        if len(lazo) > 8:
            lazos.append([(px - 0.5, py - 0.5) for px, py in map(punto, lazo)])
    return lazos


def simplificar(puntos, tolerancia):
    if len(puntos) < 3:
        return puntos
    p = np.asarray(puntos)
    a, c = p[0], p[-1]
    d = c - a
    largo = np.hypot(*d)
    dist = (np.hypot(*(p - a).T) if largo == 0
            else np.abs(d[0] * (p[:, 1] - a[1]) - d[1] * (p[:, 0] - a[0])) / largo)
    i = int(np.argmax(dist))
    if dist[i] > tolerancia:
        return simplificar(puntos[: i + 1], tolerancia)[:-1] + simplificar(puntos[i:], tolerancia)
    return [puntos[0], puntos[-1]]


def cerrado(lazo, tolerancia=0.45):
    p = np.asarray(lazo)
    lejos = int(np.argmax(np.hypot(*(p - p[0]).T)))
    return (simplificar(lazo[: lejos + 1], tolerancia)[:-1]
            + simplificar(lazo[lejos:] + [lazo[0]], tolerancia)[:-1])


def area(lazo):
    p = np.asarray(lazo)
    return (p[:, 0].max() - p[:, 0].min()) * (p[:, 1].max() - p[:, 1].min())


def trazar(campo, minimo, tolerancia=0.45):
    return [l for l in (cerrado(l, tolerancia) for l in contornos(campo)) if area(l) > minimo]


verde = trazar(campo_verde, 400)
# Los tonos son bordes nítidos entre píxeles: se suavizan un poco más.
medio = trazar((tono >= 1).astype(float), 400, 0.8)
oscuro = trazar((tono == 2).astype(float), 400, 0.8)
negros = trazar(campo_negro, 60)
partes = {"manos": [], "texto": [], "hojas": []}
for lazo in negros:
    centro = (min(y for _, y in lazo) + max(y for _, y in lazo)) / 2
    partes["manos" if centro < 1043 else "texto" if centro < 1254 else "hojas"].append(lazo)

datos = {"verde": verde, "medio": medio, "oscuro": oscuro, **partes}
Path(sys.argv[2]).write_text(json.dumps(datos), encoding="utf-8")
for nombre, lazos in datos.items():
    print(f"{nombre}: {len(lazos)} lazos, {sum(map(len, lazos))} puntos")
