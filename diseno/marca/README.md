# Marca

El logo de Vitalia (D-44, HU-051): un techo en tres tonos de verde azulado, una M que se une a dos manos abiertas, la palabra "vitalia" y dos hojas.

| Archivo | Qué es |
|---|---|
| `logo-vitalia.jpg` | La imagen que entregó el dueño el 27 de noviembre, hecha con Gemini. Es la fuente del vector |
| `vectorizar.py` | Saca los contornos de la imagen con precisión de subpíxel y deja sus polígonos en un JSON |
| `armar.py` | Arma los SVG, los íconos PNG y la pieza `LogoVitalia.tsx` de las pantallas |

Para volver a generarlos, con el Python del computador (necesita Pillow y numpy):

```
python -I vectorizar.py logo-vitalia.jpg poligonos.json
python -I armar.py poligonos.json ../../pantallas/public/marca ../../pantallas/src/comunes/piezas/LogoVitalia.tsx
```

`poligonos.json` es de trabajo y no entra al repositorio.

**Colores.** Los tres tonos se llevaron a la escala del acento de la app (D-34): `#1FB8A6`, `#14998C` y `#0A7D72`; Gemini había usado `#4CBEB7`, `#2B9C98` y `#197574`. En las pantallas el negro toma el color del texto, para que el logo se lea en el tema oscuro; en los archivos sueltos y los íconos es `#201F1E`.

**Versiones.** En los menús, el ingreso y los íconos va el techo con la M y las manos (`icono-vitalia.svg`). El logo completo, con la palabra y las hojas, es `logo-vitalia.svg`.
