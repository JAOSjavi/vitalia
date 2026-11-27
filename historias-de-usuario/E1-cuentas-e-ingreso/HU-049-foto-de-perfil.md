# HU-049 — Foto de perfil

| Dato | Valor |
|---|---|
| Épica | E1 Cuentas e ingreso |
| Rol | Paciente, Médico |
| Prioridad | Should (MoSCoW) |
| Estimación | 3 puntos |
| Requisitos | RF-03 |
| Origen | D-37 y S-31, bloque 4 |

## Historia

> Como paciente o médico, quiero poner mi foto, para que el otro me reconozca.

## Criterios de aceptación

- **CA-1** · Dado que elijo una foto JPG o PNG de hasta 5 MB, cuando la ajusto al cuadro y guardo, entonces aparece en mi perfil y en el menú.
- **CA-2** · Dado que uso el celular, cuando elijo la foto, entonces puedo tomarla con la cámara.
- **CA-3** · La foto del paciente la ven él y el médico, en Hoy y en la ficha; la del médico la ven sus pacientes. Nadie más.
- **CA-4** · Dado que quito mi foto, cuando confirmo, entonces vuelven mis iniciales y el archivo se borra.
- **CA-5** · La foto se guarda reducida y sin los datos de ubicación que agrega la cámara.

## Tareas y actividades

### T-049.1 Guardar la foto

- Tabla de fotos con permisos por fila: cada uno la suya; el médico ve las de sus pacientes y los pacientes la del médico
- Archivo en el mismo almacenamiento de los documentos (HU-027)
- Anotación en la bitácora al poner o quitar la foto

### T-049.2 Pantallas

- Elegir o tomar la foto, ajustarla al cuadro y reducirla en el equipo antes de enviarla
- Una sola pieza que muestra la foto o las iniciales, en el menú, el perfil, Hoy y la ficha

## Relación con otras historias

**Depende de:**

- [HU-048 Mi perfil](HU-048-mi-perfil.md)
- [HU-027 Almacenamiento privado](../E5-historias-clinicas-del-paciente/HU-027-almacenamiento-privado-con-enlace-temporal.md)

**Habilita:**

- Ninguna la tiene como requisito previo.

---

[← Volver a E1](README.md) · [Mapa de relaciones](../RELACIONES.md)
