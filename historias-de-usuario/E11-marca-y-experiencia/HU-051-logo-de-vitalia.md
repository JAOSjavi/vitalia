# HU-051 — Logo de Vitalia en la aplicación

| Dato | Valor |
|---|---|
| Épica | E11 Marca y experiencia |
| Rol | Paciente, Médico |
| Prioridad | Should (MoSCoW) |
| Estimación | 3 puntos |
| Requisitos | — |
| Origen | D-44, bloque 4 (reemplaza a D-42) |

## Historia

> Como dueño del proyecto, quiero que la aplicación lleve el logo propio de Vitalia, para que se reconozca y no parezca genérica.

## Criterios de aceptación

- **CA-1** · El logo, redibujado en vector, aparece en el ingreso, en el registro y en los menús junto al nombre Vitalia, nítido en el tema claro y en el oscuro.
- **CA-2** · La pestaña del navegador muestra el ícono del logo.
- **CA-3** · Dado que uso el celular, cuando agrego la aplicación a la pantalla de inicio, entonces aparece con el ícono y el nombre Vitalia.
- **CA-4** · Puesto lado a lado con la imagen entregada, coinciden la forma y las proporciones; los colores son los del acento de la app.

## Cómo quedó (27 de noviembre)

- El dueño entregó el logo hecho con Gemini: un techo en tres tonos de verde azulado, una M que se une a dos manos abiertas, la palabra "vitalia" y dos hojas. Está en `diseno/marca/logo-vitalia.jpg`.
- Se pasó a vector con los guiones de `diseno/marca/`. Los tres tonos se llevaron a la escala del acento de la app: `#1FB8A6`, `#14998C` y `#0A7D72`.
- En los menús, el ingreso y los íconos va el techo con la M y las manos; el logo completo queda en `pantallas/public/marca/logo-vitalia.svg`. En las pantallas el negro toma el color del texto, así se lee en el tema oscuro.
- Reemplazó al logo del médico Jaime Lozano, que estuvo unas horas (D-42).
- **Falta** el logo en Crear cuenta (CA-1) y probar la instalación en un celular de verdad (CA-3).

## Tareas y actividades

### T-051.1 Logo en vector

- Trazar el logo a partir de la imagen entregada
- Versión del techo con la M para los espacios pequeños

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
