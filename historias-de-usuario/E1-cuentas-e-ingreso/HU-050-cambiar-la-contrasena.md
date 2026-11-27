# HU-050 — Cambiar la contraseña

| Dato | Valor |
|---|---|
| Épica | E1 Cuentas e ingreso |
| Rol | Paciente, Médico |
| Prioridad | Must (MoSCoW) |
| Estimación | 2 puntos |
| Requisitos | RF-03, RNF-04 |
| Origen | D-37, bloque 4 |

## Historia

> Como paciente o médico, quiero cambiar mi contraseña, para mantener segura mi cuenta.

## Criterios de aceptación

- **CA-1** · Dado que escribo mi contraseña actual y la nueva, cuando la actual no coincide, entonces no cambia nada y me lo dice.
- **CA-2** · Mientras escribo la nueva, veo cuáles de las reglas del registro ya cumple.
- **CA-3** · Dado que la cambio, cuando termina, entonces se cierran mis otras sesiones y la de este equipo sigue abierta.
- **CA-4** · El cambio queda en la bitácora, sin la contraseña.

## Tareas y actividades

### T-050.1 Servidor

- Verificar la contraseña actual con la función de la base que entrega solo la propia
- Guardar la nueva con Argon2 y anular las demás sesiones en la misma transacción
- Tope de intentos fallidos por hora

### T-050.2 Pantalla

- Contraseña actual, nueva y su repetición, con las reglas a la vista

## Relación con otras historias

**Depende de:**

- [HU-048 Mi perfil](HU-048-mi-perfil.md)

**Habilita:**

- Ninguna la tiene como requisito previo.

---

[← Volver a E1](README.md) · [Mapa de relaciones](../RELACIONES.md)
