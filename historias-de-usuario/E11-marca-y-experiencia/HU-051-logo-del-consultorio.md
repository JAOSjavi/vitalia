# HU-051 — Logo del consultorio en la aplicación

| Dato | Valor |
|---|---|
| Épica | E11 Marca y experiencia |
| Rol | Paciente, Médico |
| Prioridad | Should (MoSCoW) |
| Estimación | 3 puntos |
| Requisitos | — |
| Origen | D-42 y S-30, bloque 4 |

## Historia

> Como médico, quiero que la aplicación lleve mi logo, para que mis pacientes la reconozcan como de mi consultorio.

## Criterios de aceptación

- **CA-1** · El logo JL, redibujado en vector, aparece en el ingreso, en el registro y en los menús, nítido en el tema claro y en el oscuro.
- **CA-2** · La pestaña del navegador muestra el rombo.
- **CA-3** · Dado que uso el celular, cuando agrego la aplicación a la pantalla de inicio, entonces aparece con el rombo y su nombre.
- **CA-4** · Puesto lado a lado con el original, coinciden la forma, las proporciones y los colores.

## Cómo quedó (27 de noviembre)

- El dueño entregó una versión del logo hecha con Gemini a partir de la foto, con los verdes cambiados por el verde azulado de la app. Esa versión es la fuente: `diseno/marca/logo-gemini.jpg`; la foto original está al lado.
- Opción A de las tres que se mostraron: en los menús, el rombo con "JAIME LOZANO"; en el ingreso, el rombo y "Bienvenido". Vitalia queda solo en la pestaña del navegador (S-30).
- El vector se sacó de la imagen con los guiones de `diseno/marca/` y usa los colores exactos de la app: `#1FB8A6` y `#0A7D72`. Lleva su fondo blanco para leerse sobre el tema oscuro.
- Los archivos están en `pantallas/public/marca/`: el logo completo, el rombo sin texto, el ícono de la pestaña y los del celular, además de `manifest.webmanifest`.

## Tareas y actividades

### T-051.1 Logo en vector

- Trazar el logo a partir de la imagen entregada
- Versión sin texto para los íconos

### T-051.2 Aplicación

- Reemplazar el sello "V" en los menús y el ingreso
- Ícono de la pestaña, ícono para iPhone y manifiesto para instalar en Android

## Relación con otras historias

**Depende de:**

- Ninguna.

**Habilita:**

- Ninguna la tiene como requisito previo.

---

[← Volver a E11](README.md) · [Mapa de relaciones](../RELACIONES.md)
