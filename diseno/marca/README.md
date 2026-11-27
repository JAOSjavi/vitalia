# Marca

El logo del médico Jaime Lozano (D-42, HU-051).

| Archivo | Qué es |
|---|---|
| `logo-foto-original.png` | La foto del logo que entregó el dueño el 26 de noviembre |
| `logo-gemini.jpg` | La versión redibujada con Gemini, con los colores de la app. Es la fuente del vector |
| `vectorizar.py` | Saca los contornos de la imagen con precisión de subpíxel y deja sus polígonos |
| `fondo_e_iconos.py` | Arma los SVG con el fondo blanco y dibuja los íconos PNG |

Para volver a generarlos, con el Python del computador (necesita Pillow y numpy):

```
python -I vectorizar.py logo-gemini.jpg salida
python -I fondo_e_iconos.py salida ../../pantallas/public/marca
```

Los colores salen de la app: `#1FB8A6` el tono claro y `#0A7D72` el oscuro (D-34). La carpeta `salida` es de trabajo y no entra al repositorio.
