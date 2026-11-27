"""Arma los SVG, los íconos PNG y la pieza de React del logo de Vitalia a partir de los polígonos.

Uso: python -I armar.py <polígonos .json> <carpeta pública> <archivo LogoVitalia.tsx>
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

CLARO, MEDIO, OSCURO = "#1FB8A6", "#14998C", "#0A7D72"  # escala del acento de la app (D-34)
NEGRO, BLANCO = "#201F1E", "#FFFFFF"

datos = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
publica, componente = Path(sys.argv[2]), Path(sys.argv[3])



def caja(*partes, margen=20, cuadrada=False):
    """La caja que encierra esas partes, con margen; cuadrada y centrada si se pide."""
    puntos = [p for parte in partes for lazo in datos[parte] for p in lazo]
    x0, y0 = min(p[0] for p in puntos), min(p[1] for p in puntos)
    x1, y1 = max(p[0] for p in puntos), max(p[1] for p in puntos)
    w, h = x1 - x0 + 2 * margen, y1 - y0 + 2 * margen
    if cuadrada:
        lado = max(w, h)
        return (round((x0 + x1 - lado) / 2), round((y0 + y1 - lado) / 2), round(lado), round(lado))
    return (round(x0 - margen), round(y0 - margen), round(w), round(h))


# El logo completo y el ícono: el techo con la M y las manos, centrado en un cuadrado.
COMPLETO = caja("verde", "manos", "texto", "hojas")
ICONO = caja("verde", "manos", cuadrada=True)
print("cajas", COMPLETO, ICONO)


def camino(lazos):
    return "".join("M" + " ".join(f"{x:.1f} {y:.1f}" for x, y in l) + "Z" for l in lazos)


D = {nombre: camino(lazos) for nombre, lazos in datos.items()}


def svg(caja, partes_negras, tinta=NEGRO, titulo="Vitalia"):
    x, y, w, h = caja
    negro = "".join(D[p] for p in partes_negras)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" role="img" '
        f'aria-label="{titulo}"><defs><clipPath id="v"><path d="{D["verde"]}"/></clipPath></defs>'
        f'<path fill="{CLARO}" d="{D["verde"]}"/><g clip-path="url(#v)">'
        f'<path fill="{MEDIO}" d="{D["medio"]}"/><path fill="{OSCURO}" d="{D["oscuro"]}"/></g>'
        f'<path fill="{tinta}" fill-rule="evenodd" d="{negro}"/></svg>\n'
    )


publica.mkdir(parents=True, exist_ok=True)
(publica / "logo-vitalia.svg").write_text(svg(COMPLETO, ["manos", "texto", "hojas"]), encoding="utf-8")
(publica / "icono-vitalia.svg").write_text(svg(ICONO, ["manos"]), encoding="utf-8")


def mascara(lazos, escala, origen, lado):
    total = Image.new("1", (lado, lado), 0)
    for lazo in lazos:
        capa = Image.new("1", (lado, lado), 0)
        ImageDraw.Draw(capa).polygon(
            [((x - origen[0]) * escala, (y - origen[1]) * escala) for x, y in lazo], fill=1
        )
        total = ImageChops.logical_xor(total, capa)
    return total.convert("L")


def png(lado, margen, fondo, nombre):
    """El ícono dibujado a 4x y reducido. margen: fracción libre a cada lado."""
    grande = lado * 4
    x, y, w, h = ICONO
    escala = grande * (1 - 2 * margen) / w
    origen = (x - grande * margen / escala, y - grande * margen / escala)
    lienzo = Image.new("RGBA", (grande, grande), fondo or (0, 0, 0, 0))
    verde = mascara(datos["verde"], escala, origen, grande)
    lienzo.paste(CLARO, mask=verde)
    lienzo.paste(MEDIO, mask=ImageChops.multiply(mascara(datos["medio"], escala, origen, grande), verde))
    lienzo.paste(OSCURO, mask=ImageChops.multiply(mascara(datos["oscuro"], escala, origen, grande), verde))
    lienzo.paste(NEGRO, mask=mascara(datos["manos"], escala, origen, grande))
    lienzo.resize((lado, lado), Image.Resampling.LANCZOS).save(publica / nombre)


png(32, 0.0, None, "favicon-32.png")
png(180, 0.12, BLANCO, "apple-touch-icon.png")
png(192, 0.08, BLANCO, "icono-192.png")
png(512, 0.08, BLANCO, "icono-512.png")
png(512, 0.18, BLANCO, "icono-512-recortable.png")  # Android lo recorta en círculo

# La pieza de React: el negro toma el color del texto, así se lee en el tema claro y el oscuro.
cajas = {"completo": COMPLETO, "icono": ICONO}
tsx = f'''// Generado por diseno/marca/armar.py a partir de diseno/marca/logo-vitalia.jpg. No editar a mano.
// El logo de Vitalia (D-44): el verde azulado en la escala del acento y el negro en el color del
// texto, para que se lea en el tema claro y en el oscuro.

const VERDE = "{D["verde"]}";
const MEDIO = "{D["medio"]}";
const OSCURO = "{D["oscuro"]}";
const MANOS = "{D["manos"]}";
const TEXTO = "{D["texto"]}";
const HOJAS = "{D["hojas"]}";

const CAJAS = {{ completo: "{" ".join(map(str, COMPLETO))}", icono: "{" ".join(map(str, ICONO))}" }};

/** "icono": el techo con la M y las manos, para menús y espacios pequeños. "completo": con la palabra y las hojas. */
export function LogoVitalia({{
  version = "icono",
  className,
  titulo,
}}: {{
  version?: "icono" | "completo";
  className?: string;
  /** Sin título es decorativo: el nombre ya está escrito al lado. */
  titulo?: string;
}}) {{
  const recorte = `logo-vitalia-${{version}}`;
  return (
    <svg
      viewBox={{CAJAS[version]}}
      className={{className}}
      role={{titulo ? "img" : undefined}}
      aria-label={{titulo}}
      aria-hidden={{titulo ? undefined : true}}
    >
      <defs>
        <clipPath id={{recorte}}>
          <path d={{VERDE}} />
        </clipPath>
      </defs>
      <path fill="{CLARO}" d={{VERDE}} />
      <g clipPath={{`url(#${{recorte}})`}}>
        <path fill="{MEDIO}" d={{MEDIO}} />
        <path fill="{OSCURO}" d={{OSCURO}} />
      </g>
      <path fill="currentColor" fillRule="evenodd" d={{version === "completo" ? MANOS + TEXTO + HOJAS : MANOS}} />
    </svg>
  );
}}
'''
componente.write_text(tsx, encoding="utf-8")
for f in sorted(publica.iterdir()):
    print(f.name, f.stat().st_size)
print(componente.name, componente.stat().st_size)
