# Diagnóstico de UI/UX antes del rediseño

**Fase del ciclo de vida:** Diseño
**Versión:** 0.5, incompleta · 1 de diciembre de 2026. La revisión se hizo el 27 de noviembre

El dueño del proyecto quiere rediseñar la interfaz y eligió empezar con un diagnóstico de Impeccable (`/impeccable critique`). Este documento guarda lo que salió. **No se cambió nada del diseño ni del código.**

> **Está a medias.** El método pide dos revisiones independientes, y solo terminó la primera:
>
> | Parte | Estado |
> |---|---|
> | A · Revisión de diseño, recorriendo las pantallas | Hecha |
> | B · Detector automático sobre el código y las pantallas | **No se corrió** |
> | Unir las dos, guardar el resultado en `.impeccable/critique/` y decidir por dónde empezar | Pendiente |
>
> El puntaje es de una sola revisión y puede cambiar.

## 1. Resultado

**22 de 40: aceptable.** Necesita mejoras importantes antes de que los usuarios queden contentos.

**¿Se siente hecho para Vitalia? A medias.** Tienen carácter propio las letras (Antonio y Atkinson), la voz, los textos del dominio y los estados con punto y palabra. Lo demás podría ser de otro producto:
- Casi todas las pantallas repiten título, tarjeta con filas y botón.
- El paciente en computador es el celular estirado.
- El elemento destacado, que es la firma del "muro de títulos" (D-34), desaparece cuando no hay nada próximo.

| # | Criterio | Puntaje | Hallazgo principal |
|---|---|---|---|
| 1 | Se ve qué está pasando | 2 | Las cargas dejan la pantalla vacía y las citas vencidas sin marcar no se señalan |
| 2 | Habla como el usuario | 2 | Hay citas pasadas que dicen "Confirmada" y el paciente ve el CUFE y "Ver en Factus" |
| 3 | Control y salida | 2 | Las hojas no tienen botón de cerrar y una cancelación no se puede deshacer |
| 4 | Coherencia | 2 | Lo destructivo se ve como lo principal y la hora se escribe de cuatro formas |
| 5 | Prevención de errores | 2 | La factura se emite sin revisión previa y no existe "¿Olvidó su contraseña?" |
| 6 | Reconocer, no recordar | 3 | En Hoy, tres acciones son solo un icono |
| 7 | Rapidez para quien ya sabe | 2 | No hay atajos de teclado ni precio por tipo de cita |
| 8 | Limpieza | 3 | Sobria, aunque el perfil del paciente es muy largo |
| 9 | Recuperarse de un error | 2 | Si falla el servidor, la app entera queda en una línea que culpa a la conexión |
| 10 | Ayuda | 2 | Buenas ayudas en los campos, pero el teléfono del consultorio casi nunca se ve |

## 2. Lo que ya funciona y conviene conservar

1. **Las letras y los temas.** Antonio y Atkinson tienen papeles claros, y los colores salen de roles. Atkinson está pensada para baja visión.
2. **Los textos.** Trato de usted, consecuencias claras y errores junto a cada campo, con qué hacer.
3. **Los dos recorridos principales.** Agendar va por pasos, con "Su elección" siempre a la vista. La atención guarda el borrador y dice qué falta para cerrar.

## 3. Problemas por importancia

P1 es grave, para corregir antes de publicar. P2 es menor. No apareció ningún P0, es decir, algo que impida usar la app.

### P1 · El elemento destacado desaparece cuando no hay nada próximo

- **Qué pasa:** sin cita, el inicio del paciente queda casi vacío. En Hoy, después de la última cita, no hay tarjeta de "Sigue". Las citas pasadas sin marcar y las atenciones abiertas no se señalan. Se vio un borrador del 3 de noviembre que solo aparecía dentro de la ficha.
- **Por qué importa:** esconde lo urgente del médico, y una historia sin cerrar es un riesgo ante la Resolución 1995. La HU-044 (CA-6) pide avisar en el panel cuando una atención lleva más de 24 horas abierta, y **ese aviso no existe**: Hoy solo avisa si falta el horario, los tipos de cita o los datos del consultorio.
- **Arreglo:** definir el destacado de cada estado. Paciente sin cita: la primera hora libre, para tomarla con un toque, y su última visita. Médico sin siguiente: sus pendientes, es decir, citas sin marcar, atenciones abiertas con su fecha y cobros.
- **Comando:** `/impeccable layout` y `/impeccable onboard`.

### P1 · Lo que no tiene vuelta atrás se ve igual que la acción principal

- **Qué pasa:** "Sí, cancelar" y "Sí, eliminar" usan el mismo botón verde azulado que "Agendar". "Cerrar y firmar" y "Emitir factura" no muestran un resumen antes de confirmar. Después de cancelar no hay mensaje.
- **Por qué importa:** por su aspecto, no se distingue agendar de cancelar. La firma y la factura no se deshacen. **Desde D-40 el cierre tampoco pide contraseña, así que ese resumen pesa más.**
- **Arreglo:** un botón para acciones de peligro. Al firmar, mostrar el paciente, la fecha y el diagnóstico principal. Al cobrar, una vista previa y el aviso de que corregirla exige una nota crédito. Al cancelar, un mensaje con punto verde.
- **Comando:** `/impeccable harden` y `/impeccable clarify`.

### P1 · Letra y áreas de toque pequeñas para adultos mayores

- **Qué pasa:** la barra del celular tiene 6 secciones con letra de 11 px; DESIGN.md promete 5 secciones a 12,5 px. Las horas van en letra condensada y en botones de 48 px, cuando se prometen 52. Los días no muestran el mes. A 375 px, Crear cuenta corta el tipo de documento y parte "Ya tengo cuenta" en tres líneas.
- **Por qué importa:** PRODUCT.md espera muchos pacientes adultos mayores, en celular.
- **Arreglo:** 5 secciones con letra de 13,5 px o más, horas en Atkinson de 18 px y 52 px de alto, días con su mes y botones apilados por debajo de 400 px.
- **Comando:** `/impeccable adapt` y `/impeccable typeset`.

### P1 · Promesas y datos que se contradicen

- **Autorización de IA:** el registro dice "Es opcional y puede cambiarlo después", pero no existe dónde cambiarlo. Es lo que falta de la HU-032, y pesa porque se trata de retirar una autorización de datos de salud.
- **Citas pasadas:** siguen diciendo "Confirmada". Falta un estado "Sin marcar".
- **Historia:** una cita dice "Atendida" mientras Historia dice que no hay atenciones cerradas, sin explicar que la atención sigue abierta.
- **Facturas:** la paciente veía 2 y la médica 1. **No es un cobro doble.** El 1 de diciembre se consultó la base: SETP990035469 es de la cita del 27 de octubre y SETP990035462, de la del 9 de noviembre. Cobro solo muestra las citas de los últimos 30 días, así que la de octubre ya no salía. Hay dos cosas por arreglar: Facturas no muestra la fecha de la cita, y el médico no tiene dónde ver las anteriores.
- **Comando:** `/impeccable clarify` y `/impeccable harden`.

### P2 · La carga y las fallas no tienen diseño

- **Qué pasa:** al cargar, la pantalla queda vacía. Si falla el servidor, una sola línea reemplaza toda la app, sin marca, sin botón para reintentar y sin teléfono, y dice que el problema es la conexión del usuario.
- **Arreglo:** mostrar la forma de la pantalla mientras carga. En la falla, poner la marca, "Intentar de nuevo" y el teléfono, y distinguir "sin internet" de "falla del servidor".
- **Comando:** `/impeccable harden`.

## 4. Qué le falla a cada persona

| Persona | Qué le falla |
|---|---|
| **Paciente adulta mayor, con baja visión y en celular** | Letra de 11 px, horas en letra condensada y días sin mes. Al confirmar la cita no ve la dirección, y el aviso de éxito trae un punto ámbar, como si fuera una advertencia. Cancelar se ve igual que agendar. Los datos obligatorios quedan escondidos en un perfil muy largo. Si olvida la contraseña, no hay salida |
| **Paciente distraído, en celular** | Si recarga a mitad de agendar, vuelve a empezar. Durante ese recorrido desaparece la barra de abajo, y la salida queda arriba, lejos del pulgar |
| **Médico con experiencia** | No hay atajos. "Atender" y "Marcar atendida" van juntos y pesan igual. El precio se escribe en cada cobro. En la atención, el asistente ocupa la mitad del ancho aunque no esté autorizado. A 1280 px, el mes del calendario se desborda hacia los lados |
| **Quien prueba los límites** | Las citas vencidas no cambian de estado. Un borrador de hace semanas muestra la hora sin la fecha. En Datos del consultorio, el menú no marca dónde se está |

**Carga mental.** De 8 puntos fallan 4: grupos de más de 4 elementos, demasiadas opciones a la vez, jerarquía cuando no hay nada próximo y mostrar todo de una vez. El foco único falla a medias. Lo más cargado es el perfil del paciente, con unos 20 controles, y la atención, con 27.

## 5. Detalles menores

- **Factura:** el número SETP se ve más grande que el valor. Debería destacar "$80.000 · Consulta del 9 de noviembre".
- **Calendario:** Día repite la fecha, y Semana no tiene eje de horas. Hay rótulos encima de los títulos, que DESIGN.md prohíbe.
- **Avisos vacíos:** "Todavía no ha subido documentos" lleva punto ámbar y parece una advertencia.
- **Pacientes:** el botón "Agendar cita" se repite en cada fila. Faltan la foto, la edad y la última visita.
- **Configuración:** usa 24 horas y el resto de la app, 12. Los tipos de cita no tienen precio.
- **Agendar:** en computador desaparece el menú. Si solo hay un tipo de cita, el paso 1 sobra.
- **Género:** hay textos que no concuerdan, como "reconocerlo" o "El paciente" para una mujer.
- **Otros:** el selector de tema marca la elección dos veces, los ceros tachados pueden confundir a los pacientes y el icono de chispas es muy común para IA.

## 6. Qué está comprobado y qué no

**Comprobado en el código el 1 de diciembre:**

| Hallazgo | Dónde |
|---|---|
| No existe un botón para acciones de peligro | `comunes/piezas/Boton.tsx` |
| "Sí, cancelar" y "Sí, eliminar" usan el botón principal | `paciente/MisCitas.tsx` y `medico/Bloqueos.tsx` |
| Letra de 11 px en la barra del celular | `paciente/ZonaPaciente.css` |
| Pantalla vacía al cargar | `Rutas.tsx` y `comunes/sesion.tsx` |
| La falla de conexión no tiene botón para reintentar | `comunes/sesion.tsx` |
| La hoja no tiene botón de cerrar ni bloquea el fondo para el teclado | `comunes/piezas/Hoja.tsx` |
| Una pregunta usa la ventana del navegador | `medico/Atencion.tsx` |
| Agendar no conserva lo elegido al recargar | `paciente/Agendar.tsx` |
| "Puede cambiarlo después", sin dónde hacerlo | `paciente/CrearCuenta.tsx` y lo pendiente de la HU-032 |
| Los avisos son ámbar si no se indica otra cosa | `comunes/piezas/Nota.tsx` |
| No hay aviso de atenciones abiertas hace más de 24 horas | `servidor/vitalia/casos_de_uso/ver_agenda_de_hoy.py` |

Las facturas se comprobaron en la base y en `casos_de_uso/cobros.py`.

**Lo demás** es lo que reportó la revisión al recorrer la app, sin una segunda comprobación. Incluye las medidas, los desbordes y los textos cortados.

**Contradicción por revisar:** la revisión dice que la ficha de Rosa mostraba "RE" aunque tiene foto. Ese mismo día, antes de la revisión, la foto sí se vio en la ficha.

**No se vio en el navegador**, porque la base de datos se detuvo a mitad del recorrido:
- El perfil de la médica.
- El panel de la médica a 768 px, que se juzgó solo por el código, y en tema oscuro.

Tampoco se vieron la hoja de cobro, porque todas las citas ya tenían factura, una atención cerrada ni el asistente funcionando, porque la paciente no ha autorizado la IA.

**Sí se vio:** en celular con tema claro, el ingreso, Crear cuenta (paso 1) y las secciones del paciente; en tema oscuro, solo Mis citas. En computador con tema claro, el ingreso, tres pantallas del paciente (Inicio, Agendar y Perfil) y las del panel de la médica que no están en la lista anterior. Datos del consultorio se leyó como texto, sin captura.

## 7. Para terminar el diagnóstico

1. Encender la base, la API y las pantallas (sección 6 de [ESTADO.md](../ESTADO.md)).
2. Correr la parte B: `.claude/skills/impeccable/scripts/impeccable detect --json pantallas/src` y el detector sobre 3 a 5 pantallas. Debe hacerlo una revisión que no haya leído este documento. Las pestañas del navegador comparten la sesión, así que no puede ir al mismo tiempo que otra.
3. Ver las pantallas que faltaron (sección 6).
4. Unir las dos partes y guardar el resultado con `impeccable critique-storage write pantallas/src`.
5. Responder las preguntas de abajo y escribir la decisión del rediseño.

Antes de rediseñar hay que actualizar PRODUCT.md y DESIGN.md, porque Impeccable parte de ellos. Todavía dicen "Vitalia Salud", "No hay logo", "Ajustes" y que la historia se firma con contraseña.

## 8. Preguntas para decidir el rediseño

1. **¿Rediseño completo o por partes?** Completo reemplaza el "muro de títulos" (D-34) y DESIGN.md. Por partes conserva ese mundo y corrige los P1.
2. **¿Qué se destaca cuando no hay nada próximo?** Tanto para el paciente sin cita como para el médico al final del día.
3. **¿La cita podría ser el centro para el paciente?** Cada cita atendida abriría su historia y su factura, y la barra bajaría de 6 a 4 secciones.
4. **¿La letra condensada es solo para mirar?** ¿O también para elegir la hora?
5. **¿Qué debe ver el médico antes de firmar,** para no volver a recorrer toda la atención?
