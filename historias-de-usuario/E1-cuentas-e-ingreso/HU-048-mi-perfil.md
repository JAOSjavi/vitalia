# HU-048 — Mi perfil

| Dato | Valor |
|---|---|
| Épica | E1 Cuentas e ingreso |
| Rol | Paciente, Médico |
| Prioridad | Must (MoSCoW) |
| Estimación | 3 puntos |
| Requisitos | RF-03 |
| Origen | D-37, bloque 4 |

## Historia

> Como paciente o médico, quiero mi perfil a la mano en el menú, para ver y cambiar mis datos y mi cuenta sin buscarlos.

## Criterios de aceptación

- **CA-1** · Dado que uso computador, cuando miro el menú, entonces abajo veo mi foto o mis iniciales y mi nombre, y al tocarlo se abre mi perfil.
- **CA-2** · Dado que soy paciente y uso el celular, cuando miro la barra de abajo, entonces la última sección es Perfil, con mi foto o mis iniciales.
- **CA-3** · Dado que abro mi perfil, entonces encuentro mis datos, mi foto, el cambio de contraseña, la apariencia y el botón de salir. Las formas de ingreso aparecen cuando existan (HU-052 y HU-053).
- **CA-4** · Inicio ya no tiene el círculo de perfil y el menú del médico ya no tiene Ajustes aparte.

## Tareas y actividades

### T-048.1 Menú

- Bloque de perfil abajo en el menú del paciente en computador
- Sección Perfil en la barra del paciente en celular, en lugar de Ajustes
- El bloque del médico abre su perfil; sale la entrada Ajustes

### T-048.2 Pantalla de perfil

- Datos de la cuenta: los del paciente según HU-040 y HU-041; los del médico con su registro profesional
- Apariencia, que antes estaba en Ajustes
- Botón de salir

## Relación con otras historias

**Depende de:**

- [HU-004 Ingreso con contraseña](HU-004-ingreso-con-contrasena.md)

**Habilita:**

- [HU-049 Foto de perfil](HU-049-foto-de-perfil.md)
- [HU-050 Cambiar la contraseña](HU-050-cambiar-la-contrasena.md)

---

[← Volver a E1](README.md) · [Mapa de relaciones](../RELACIONES.md)
