# Estado del proyecto

**Fecha:** 1 de diciembre de 2026
**Para qué sirve este archivo:** retomar el trabajo sin releer las conversaciones. Léalo primero. El detalle técnico de cada paso del desarrollo está en [estado_desarrollo.md](estado_desarrollo.md).

---

## 1. Qué es Vitalia

Sistema a la medida para **un consultorio médico general privado en Colombia**. Dos usuarios: el **médico**, que hace todo lo del consultorio desde el computador, y el **paciente**, que usa el celular. No se vende a otros consultorios.

Cubre: cuentas, horario y citas de los dos lados, panel del médico, historias clínicas que sube el paciente, un asistente de IA que busca en esos documentos, tratamientos y la historia clínica que el consultorio lleva de cada atención.

## 2. En qué va

| Fase | Estado | Detalle |
|---|---|---|
| **1. Planificación** | Hecha | Alcance, requisitos, marco normativo, 51 historias en 10 épicas, 236 criterios, 121 tareas, 216 puntos |
| **2. Diseño** | Hecha | Arquitectura limpia, modelo de datos con permisos por fila, API, asistente con RAG, pantallas, diagramas, base visual y herramientas |
| **3. Desarrollo** | **En curso** | 30 historias hechas, 14 con algo pendiente y 7 sin empezar, de 51. El 27 de noviembre pasaban 261 pruebas del servidor y 43 de pantallas. Todo corre en el computador con PostgreSQL en Docker; nada se ha publicado. Secciones 2.1 y 3 |
| **4. Pruebas** | Sin iniciar | Se hace en Render contra los criterios de aceptación |
| **5. Despliegue** | Sin iniciar | — |

**Código en GitHub:** https://github.com/JAOSjavi/vitalia (privado). Ramas `master` (hasta el bloque 2), `bloque-3-documentos-e-ia` (hasta las facturas) y `bloque-4-perfil-marca-y-voz` (lo más reciente, subida el 1 de diciembre).

### 2.1 Avance al 1 de diciembre

| Qué | Cuánto |
|---|---|
| Historias escritas | 51, en 10 épicas |
| Hechas | **30** |
| Con algo pendiente | **14** |
| Sin empezar | **7** |
| Planeadas en el bloque 4, todavía sin archivo | 6 (HU-052 a HU-057) |
| Bloque 4 | Etapas 1 y 2 construidas, con detalles por cerrar. La 0 está a medias y faltan de la 3 a la 7 |
| Rediseño de la interfaz | Diagnóstico a medias: 22 de 40 con una sola de las dos revisiones ([diseno/11](diseno/11-diagnostico-ui-ux.md)) |

**Corrección.** Este archivo decía "41 de 51 hechas o casi", una cuenta que venía mal desde antes: son 44. Además, al comparar los criterios con el código, la HU-044, la HU-049 y la HU-051 pasaron de hechas a pendientes. Solo se volvieron a revisar esas tres; las demás siguen como estaban anotadas.

### 2.2 Lo que se hizo desde el 26 de noviembre

| Qué | Commit |
|---|---|
| Facturas del paciente y detalle de la factura. Se subió el bloque 3 y se abrió la [solicitud de cambio 1](https://github.com/JAOSjavi/vitalia/pull/1) | `a6b3fd1`, en GitHub |
| Plan del bloque 4, con las decisiones D-37 a D-42 | `b6ea4a5` |
| Perfil, foto, contraseña, corrección de datos y cierre de la atención sin contraseña | `a8b3ad9` |
| Logo del médico Jaime Lozano, que después se reemplazó | `02bec12` |
| Bitácora en un archivo JSON, en lugar de una pantalla (D-43) | `08a6d4d` |
| Logo de Vitalia (D-44) | `60dd124` |
| Diagnóstico de la interfaz, solo la primera revisión. No cambió código | [diseno/11](diseno/11-diagnostico-ui-ux.md) |

La rama `bloque-4-perfil-marca-y-voz` se subió a GitHub el 1 de diciembre, con los commits del bloque 4 y este avance. Todavía no tiene solicitud de cambio.

Lo que falta, en orden, está en la sección 5.

## 3. Lo que está hecho

### 3.1 Por bloques

| Bloque | Qué quedó | Rama |
|---|---|---|
| **1 · Registro e ingreso** (14 oct) | Roles y matriz de permisos, permisos por fila forzados en todas las tablas, bitácora, cuenta del médico con enlace de un solo uso, registro del paciente en tres pasos con la autorización de datos y la casilla de IA, ingreso con documento y contraseña con bloqueo por intentos, cierre de sesión | `master` |
| **2 · Citas** (26 oct) | Horario semanal, tipos de cita, cálculo de espacios libres, agendar, consultar, mover y cancelar de los dos lados, agenda de hoy con lo que falta configurar, lista y búsqueda de pacientes. Dos citas nunca ocupan el mismo tiempo: lo impide la base | `master` |
| **3 · Documentos y asistente de IA** (27 oct) | Subir PDF, JPG o PNG; leerlos por página; partirlos en fragmentos sin datos de identificación; vectores con Qwen; búsqueda por significado y por palabras dentro de un solo paciente (RAG, D-30); preguntar al asistente con cada cita comprobada contra lo enviado; ficha del paciente; ver y eliminar documentos | `bloque-3-documentos-e-ia` |
| **Interfaz según el lienzo** (27 oct) | Las pantallas se rehicieron copiando la estructura y las medidas del [lienzo](https://claude.ai/artifact/R6WLHr5eAt7FQztseugqQY): el paciente en celular y el médico en computador. Menú del médico, Hoy con la tarjeta de quien sigue y el avance del día, Calendario con día, semana y mes y los festivos de Colombia, inicio y citas del paciente | `bloque-3-documentos-e-ia` |
| **Asistencia y bloqueos** (27 oct) | Marcar atendida o no asistió y corregirlo el mismo día (HU-018). Bloquear horas o días: lo bloqueado deja de ofrecerse y un bloqueo que tapa citas pide moverlas o cancelarlas antes (HU-009) | `bloque-3-documentos-e-ia` |
| **IA con NVIDIA** (3 nov) | Las respuestas del asistente y la lectura de fotos pueden ir a otro proveedor con el formato de OpenAI; hoy van a NVIDIA mientras Alibaba no habilita Qwen (D-32). Los vectores siguen en Qwen | `bloque-3-documentos-e-ia` |
| **De vuelta a Qwen** (3 nov) | NVIDIA dejó de responder (su modelo grande no contesta en 2 minutos) y Alibaba ya habilitó `qwen3.7-plus` y `qwen-vl-ocr-2025-11-20`. Las respuestas y la lectura volvieron a Qwen con solo la configuración de `servidor/.env`; la de NVIDIA queda comentada. Se le pide a Qwen que no razone antes de responder: el primer texto llega en unos 4 s en vez de 14 | `bloque-3-documentos-e-ia` |
| **Historia clínica del consultorio** (3 nov) | Campos de medicina general adaptados del modelo de oftalmología que entregó el dueño, con la norma de cada uno ([diseno/10](diseno/10-historia-clinica.md), D-33). El médico abre la atención desde Hoy o la ficha, escribe con el asistente al lado y el borrador se guarda solo, completa la identificación, cierra y firma con su contraseña; lo cerrado no cambia y se corrige con notas aclaratorias. La ficha muestra la historia. El paciente ve sus atenciones cerradas en la nueva sección Historia. La zona del paciente ahora también se adapta a computador | `bloque-3-documentos-e-ia` |
| **Factura electrónica con Factus** (10 nov) | El botón Cobro emite la factura de una cita atendida con Factus, en su ambiente de pruebas (D-35). El médico escribe el valor y cómo pagó; Vitalia arma la factura estándar sin IVA, la DIAN la valida y queda guardado el número, el CUFE y el enlace de consulta. Una sola factura por cita, que no cambia; el PDF se abre desde la lista. Al emitirla se abre su detalle: número, estado ante la DIAN, paciente, concepto, fechas, medio de pago, total, CUFE y los botones Ver PDF, Consultar en la DIAN y Ver en Factus. El paciente tiene la nueva sección **Facturas** (celular y computador) con sus facturas y el mismo detalle; la base no le deja ver las de otros. Cerrar y firmar una atención deja al paciente como atendido y listo para cobrar, aunque se cierre antes de la hora de la cita o desde la ficha sin cita (en ese caso se marca su cita de hoy o la más reciente sin marcar de los últimos 30 días). Sin credenciales en `servidor/.env` las facturas son de mentira y la pantalla lo avisa. `uv run python -m vitalia.principal probar-factus` revisa las credenciales. Probado contra el sandbox el 10 de noviembre: la DIAN validó la factura SETP990035461 de un paciente inventado, con CUFE, enlace público y PDF. Análisis en [planificacion/factura-electronica-viabilidad.html](planificacion/factura-electronica-viabilidad.html) | `bloque-3-documentos-e-ia` |
| **Sugerencias para la historia** (10 nov) | En la atención, "Completar con los documentos" propone antecedentes personales y familiares, alergias, factores de riesgo y enfermedad actual con lo que dicen los documentos del paciente (HU-047, D-36). Usa `qwen3.7-plus` en modo JSON y la misma búsqueda del asistente; cada dato llega con su documento, página y frase, y solo se muestra si la frase está tal cual en lo enviado. Nada se guarda hasta que el médico pulsa Usar, Agregar al texto o Reemplazar. No sugiere diagnóstico, plan, fórmula, órdenes ni identificación. Con Hernando (paciente 1): los cinco campos correctos, con el dato más reciente, en unos 20 s | `bloque-3-documentos-e-ia` |
| **Perfil** (27 nov, bloque 4, etapa 1) | Cada usuario tiene su perfil (HU-048, D-37): el paciente lo abre desde Perfil, con su foto, en la barra del celular, y desde un bloque abajo en el menú en computador; el médico, desde su bloque de abajo, que ya existía. Sale el círculo de Inicio y la entrada Ajustes del médico; la apariencia pasó al perfil. En el perfil: los datos (el paciente cambia teléfono y correo confirmando con su contraseña; nombre, documento y fecha de nacimiento solo los corrige el médico), los datos para la historia clínica que el paciente puede completar él mismo (HU-041), la foto con recorte en cuadrado (HU-049: se reduce en el equipo y el servidor le quita la ubicación y los demás metadatos; la ven el paciente y el médico; el servidor también les deja a los pacientes ver la del médico, pero ninguna pantalla la muestra todavía), el cambio de contraseña con sus reglas a la vista, que cierra las demás sesiones (HU-050), y salir. Cinco fallos de contraseña en una hora bloquean los cambios. La foto del paciente aparece en Hoy y en la ficha. En la ficha, "Corregir datos" deja al médico cambiar cualquier dato; la bitácora guarda el antes y el después, y un documento de otra cuenta no se repite y dice de quién es (HU-040). Cerrar una atención ya no pide la contraseña (D-40). Migración 0014 | `bloque-4-perfil-marca-y-voz` |
| **Marca** (27 nov, bloque 4, etapa 2) | Logo propio de Vitalia (HU-051, D-44), entregado por el dueño y hecho con Gemini: un techo en tres tonos de verde azulado, una M unida a dos manos, la palabra y dos hojas. Se pasó a vector con los tonos del acento de la app; en las pantallas el negro toma el color del texto, así se lee en el tema oscuro. En los menús y el ingreso va el techo con la M junto a "Vitalia"; la pestaña y los íconos del celular (32 a 512) usan el mismo dibujo, y la aplicación se puede agregar a la pantalla de inicio. Reemplazó al logo del médico Jaime Lozano, que se borró (D-42). Falta ponerlo en Crear cuenta. Fuente y guiones en `diseno/marca/` | `bloque-4-perfil-marca-y-voz` |
| **Bitácora en JSON** (27 nov) | La bitácora no tiene pantalla (D-43): `uv run python -m vitalia.principal exportar-bitacora --desde AAAA-MM-DD --hasta AAAA-MM-DD [--documento N] [--salida archivo.jsonl]` la saca a un archivo JSON de líneas, un registro por línea, con quién actuó, el paciente, la acción y la hora de Colombia. Por defecto, los últimos 30 días. La tabla sigue siendo la fuente y no se puede modificar; la orden lee con la identidad sistema (migración 0015). Salió "Bitácora · Pronto" del menú. Los archivos exportados no entran al repositorio | `bloque-4-perfil-marca-y-voz` |
| **Iconos y hovers** (27 oct) | Iconos de Hugeicons en trazo redondeado, elegidos entre siete bibliotecas (D-31). Respuesta sutil al pasar el cursor en todos los botones: color y sombra en 150 ms y elevación de 1 px | `bloque-3-documentos-e-ia` |
| **Mundo visual nuevo** (3 nov) | Rediseño con Impeccable (D-34): el dueño eligió el "muro de títulos" en la página de decisión. Lo que sigue se presenta en un mosaico con borde verde azulado (la próxima cita del paciente, quien sigue en Hoy); títulos en Antonio; tema claro y oscuro en la nueva pestaña Ajustes de los dos usuarios, que por defecto sigue al dispositivo. Movimiento: el mosaico de lo que sigue enciende su borde al aparecer, la fila señalada crece y las vecinas bajan, los botones se hunden al presionar y el cambio de tema se funde. Ninguna pantalla cambió de estructura. El contrato está en `.impeccable/surfaces/` y el sistema en `DESIGN.md` | `bloque-3-documentos-e-ia` |

### 3.2 Por historia

| Estado | Historias |
|---|---|
| **Hechas** | HU-001, HU-002, HU-004, HU-006, HU-007, HU-036 · HU-008, HU-009, HU-010, HU-011, HU-012, HU-013, HU-014, HU-015, HU-016, HU-017, HU-018, HU-021, HU-023 · HU-028, HU-029, HU-031, HU-033, HU-034 · HU-042, HU-045, HU-047 · HU-048, HU-050 · HU-037 |
| **Hechas con algo pendiente** | HU-026 (reemplazada por D-35: factura con Factus en el ambiente de pruebas; faltan la nota crédito para anular, el precio por tipo de cita y la factura del sector salud) · HU-003 (falta aceptar una versión nueva del texto y verla en el perfil) · HU-020 (falta la tarjeta de tratamiento) · HU-022 (falta mostrar el tiempo libre y crear la cita tocando un espacio) · HU-025 (faltan los tratamientos en la ficha) · HU-027 (los archivos van a una carpeta local; falta R2 con enlace firmado de 15 minutos) · HU-030 (el documento abre en otra pestaña en su página; falta el visor propio con la frase resaltada) · HU-032 (la casilla está en el registro; falta cambiarla después y que al autorizar se lean los documentos pendientes) · HU-040 (falta el aviso al correo anterior cuando el médico cambia el correo o el documento, CA-5; espera el servicio de correo) · HU-041 (falta la lista oficial de municipios; hoy se escribe a mano) · HU-043 (falta cargar el CIE-10 oficial completo; hay 110 frecuentes) · HU-044 (faltan el aviso de atenciones abiertas hace más de 24 horas, CA-6, y que la atención cerrada entre al asistente, CA-7) · HU-049 (ninguna pantalla del paciente muestra la foto del médico, CA-3) · HU-051 (falta el logo en Crear cuenta, CA-1) |
| **Sin empezar** | HU-005 recuperar contraseña · HU-019 avisos por correo · HU-024 registrar paciente desde el panel · HU-035 resumen del paciente · HU-038 y HU-039 tratamientos · HU-046 copia de la historia clínica en PDF |

### 3.3 Lo que se probó

- **Servidor** (27 nov): 261 pruebas en verde contra PostgreSQL 18 con `pgvector` en Docker, una o más por criterio de aceptación. Las 15 migraciones se aplican, se deshacen y se vuelven a aplicar.
- **Pantallas** (27 nov, con el logo de Vitalia): 43 pruebas en verde y construcción sin errores.
- **Perfil, marca y bitácora** (27 nov):
  - **En el navegador:** abrir el perfil de los dos usuarios, poner una foto con su recorte y verla en el menú y en la ficha, y abrir la corrección de datos sin guardarla. La barra del celular con Perfil, sin desplazamiento lateral. El logo de Vitalia en el menú y el ingreso en tema oscuro, y en el ingreso en celular con tema claro.
  - **Contra la base de Docker:** la orden `exportar-bitacora`, con y sin el documento de un paciente.
  - **Solo con pruebas automáticas:** cambiar la contraseña y el contacto, guardar una corrección, completar la identificación, quitar la foto y cerrar una atención sin contraseña.
  - **Sin probar:** tomar la foto con la cámara e instalar la aplicación, las dos en un celular de verdad.
- **En el navegador**, contra la API y la base de Docker: registro e ingreso; agendar, mover y cancelar; Hoy con asistencia; calendario en sus tres vistas; bloquear un día con citas (las lista y no guarda) y sin citas (guarda y aparece); subir documentos y verlos; ficha del paciente.
- **Historia clínica, en el navegador** contra la API y la base de Docker (3 nov): abrir la atención desde la ficha, guardado del borrador al salir de cada campo, temperatura imposible marcada en rojo, búsqueda CIE-10 y diagnóstico principal, cierre rechazado con la lista de lo que faltaba, identificación completada, cierre y firma con contraseña, vista de solo lectura y nota aclaratoria; el paciente la ve en celular (lista y detalle) y en computador (lado a lado). La pantalla de atención en celular, con pestañas Atención y Asistente, sin desplazamiento lateral.
- **Sugerencias para la historia, con Qwen** (10 nov), en la atención abierta de Hernando: los cinco campos coinciden con su tercer control (losartán, amlodipino y atorvastatina; ibuprofeno con angioedema; exfumador desde el 05/07/2026), sin traer datos de otros pacientes. La primera versión de las instrucciones tardaba casi 60 s porque el modelo copiaba párrafos enteros como frase; con frases cortas baja a unos 20 s. Si el modelo recorta una frase con "...", cada pedazo se comprueba aparte. En el navegador: pedir, usar en un campo vacío, reemplazar en uno con texto y descartar; el borrador se guarda solo al usar. Sin desplazamiento lateral en celular.
- **El asistente:** la búsqueda se midió con Qwen y 12 historias clínicas inventadas: trajo los 16 datos esperados entre los 12 fragmentos y 14 entre los 3 primeros. **Las respuestas se midieron el 3 de noviembre con NVIDIA (D-32)** con las 20 preguntas del README de las historias de prueba: 19 bien, cero inventos, abstención correcta en las 5 sin respuesta y en las 2 de diagnóstico, y aislamiento por paciente correcto. En la de la radiografía de rodilla citó la orden en el control 2 cuando está en el 3; la comprobación de citas la marcó como no verificada. 38 de 46 citas coinciden letra por letra; las demás juntan renglones de una lista. Unos 15 segundos por respuesta en el plan gratuito.

## 4. Lo que se necesita del dueño del proyecto

En orden de urgencia. Ninguna clave pasa por el chat ni entra al repositorio: todas van en `servidor/.env`.

| # | Qué | Para qué | Cómo |
|---|---|---|---|
| 0 | **Poner en `FACTUS_MUNICIPIO` el código DANE del municipio del consultorio** | Factus lo exige en cada factura; hoy va Bogotá (11001) | Las credenciales del sandbox ya están en `servidor/.env` y Factus las aceptó el 10 de noviembre |
| 1 | **Poner `master` como rama principal en GitHub** | Que el repositorio abra en la rama estable | GitHub → `vitalia` → Settings → Default branch → `master` → Update |
| 2 | **Volver a medir el asistente con Qwen** | Alibaba ya habilitó `qwen3.7-plus` y el modelo de lectura (3 nov). Falta correr las 20 preguntas de prueba con Qwen y las dos fotos | [README de las historias de prueba](documentos-de-prueba/historias-clinicas/README.md) |
| 3 | **Dos fotos con datos inventados**: una hoja impresa y un texto corto escrito a mano | Medir la lectura de fotos con IA | Se le entregan los datos para copiar |
| 4 | **Crear la base en Render** (PostgreSQL 18, región Virginia) | Publicar y correr las pruebas de la fase 4 | Paso a paso en la sección 3 de [herramientas y entrega](diseno/09-herramientas-y-entrega.md). El plan gratuito vence a los 30 días |
| 5 | **Crear el espacio en Cloudflare R2** (`vitalia-dev`, con una clave limitada a ese espacio) | Guardar los documentos fuera del computador y abrirlos con enlace firmado | Misma sección 3 |
| 6 | **Tablero Kanban en Jira** | Seguir las historias. El proyecto que existe es de tipo Scrum | No frena el código |
| 7 | **Un abogado y un médico** | Antes de usar datos reales (sección 9) | No frenan el desarrollo |
| 8 | **Decidir el rediseño de la interfaz** | Saber si es completo o por partes | Después de terminar el diagnóstico. Preguntas en la sección 8 de [diseno/11](diseno/11-diagnostico-ui-ux.md) |
| 9 | **Comprar un dominio** | Publicar la aplicación y entrar con Google (etapas 3 y 5) | — |
| 10 | **Cuenta de Twilio**, con un número colombiano para el agente | SMS y agente de voz (etapas 4 y 6) | El número pide un comprobante de dirección en su ciudad |
| 11 | **Proyecto en Google Cloud** | Entrar con Google (etapa 5) | También hace falta una página de privacidad publicada |
| 12 | **Confirmar ElevenLabs y crear la cuenta** | Agente de voz (etapa 6) | Se recomendó en lugar de Dapta y sigue como supuesto (S-29) |
| 13 | **Revisar el lienzo** | El tablero "Paciente · Inicio" del artefacto quedó borrado salvo la barra de abajo. La copia completa está en `diseno/lienzo/Main.dc.html`. Decir si se borró a propósito | — |

## 5. Lo que sigue

**Bloque 4.** El orden, las historias y sus criterios están en [planificacion/06-bloque-4.md](planificacion/06-bloque-4.md), y las decisiones van de D-37 a D-44. Todo está en la rama `bloque-4-perfil-marca-y-voz`.

| Etapa | Estado | Qué falta |
|---|---|---|
| 0 · Bases | A medias | Unir el bloque 3 a `master`. Escribir el borrador de la versión 2 del texto de autorización antes de la etapa 4 |
| 1 · Perfil | Construida | Mostrarle al paciente la foto del médico (HU-049), el aviso al correo anterior (HU-040) y la lista de municipios (HU-041) |
| 2 · Marca | Construida | El logo en Crear cuenta (HU-051) y probar la instalación en un celular, cuando la aplicación esté publicada |
| 3 · Despliegue | Sin empezar | Cuentas de Render y Cloudflare, y un dominio |
| 4 · Ingreso por SMS | Sin empezar | Etapa 3 y cuenta de Twilio |
| 5 · Ingreso con Google | Sin empezar | Etapa 3 y proyecto en Google Cloud |
| 6 · Agente de voz | Sin empezar | Etapas 3 y 4, cuenta de ElevenLabs y número colombiano en Twilio |
| 7 · Detalles de interfaz | Sin empezar | Elegirlos. Varios coinciden con el diagnóstico, así que conviene decidirlos junto con el rediseño |

### 5.1 Inmediato, sin depender de nadie

1. **Confirmar que las pruebas automáticas pasen con el bloque 4.** Corren en cada subida, y el resultado está en la pestaña Actions de GitHub. Su solicitud de cambio se abre después de unir el bloque 3.
2. **Unir el bloque 3 a `master`** con la [solicitud de cambio 1](https://github.com/JAOSjavi/vitalia/pull/1). Sigue abierta, con sus dos pruebas en verde y sin conflictos.
3. **Corregir lo que quedó incompleto:**
   - **HU-049:** el perfil del médico dice que sus pacientes ven su foto en el inicio, y **eso hoy es falso**. Hay que mostrarla o quitar la frase.
   - **HU-051:** poner el logo en Crear cuenta.
   - **HU-044:** avisar en Hoy cuando una atención lleva más de 24 horas abierta (CA-6).
4. **Terminar el diagnóstico de la interfaz y decidir el rediseño.** Los pasos y las preguntas están en las secciones 7 y 8 de [diseno/11](diseno/11-diagnostico-ui-ux.md).
5. **Poner al día los documentos:**
   - `PRODUCT.md` y `DESIGN.md`, antes de rediseñar. Todavía dicen "Vitalia Salud", "No hay logo", "Ajustes" y que la historia se firma con contraseña.
   - El [modelo de datos](diseno/02-modelo-de-datos.md) y la [API](diseno/03-api.md), que no incluyen el perfil, las fotos ni la exportación de la bitácora (migraciones 0014 y 0015).
   - [estado_desarrollo.md](estado_desarrollo.md), que llega hasta el 3 de noviembre.
6. **Decidir qué hacer con los archivos que no están en git** y que tampoco tienen otra copia:
   - `auditoria-normativa-salud-vitalia.md` y `errores-criticos-y-requisitos-legales.md`.
   - `.github/agents`, `.github/hooks` y `.github/skills`.
   - `.impeccable/config.json`, `.impeccable/mocks`, `.impeccable/review` y `pantallas/.impeccable`.
   - `servidor/pytest-of-Javier`, una carpeta que dejan las pruebas.
7. **Terminar lo que el bloque 3 dejó a medias:**
   - Cambiar la autorización de IA desde el perfil o desde Mis documentos, y que al autorizar entren a la cola los documentos sin leer y los legibles (HU-032). **El registro ya le promete al paciente que puede cambiarla.**
   - Resumen del paciente en la ficha (HU-035): un resumen por documento al indexarlo y uno del paciente hecho con esos resúmenes.
   - Visor propio de documentos con la frase citada resaltada (HU-030).
8. **Completar el calendario:** mostrar el tiempo libre y crear una cita tocando un espacio (HU-022, CA-1 y CA-2).

### 5.2 Medir el asistente con Qwen

9. Correr las preguntas del [README de las historias de prueba](documentos-de-prueba/historias-clinicas/README.md) contra el asistente y medir: cero inventos, origen correcto en al menos nueve de cada diez respuestas y abstención en las preguntas de diagnóstico.
10. Medir la lectura de las dos fotos.

### 5.3 Cuando existan Render y R2

11. Adaptador de R2 con enlace firmado de 15 minutos (HU-027). Hoy los archivos van a `servidor/.archivos/` con un adaptador que cumple el mismo puerto.
12. Conectar a Render, crear `vitalia_api` sin privilegios, activar `pgvector` y correr las pruebas contra esa base. Despeja si los permisos por fila funcionan allá.
13. Publicar la API y las pantallas en Render como un solo servicio, en la misma dirección (etapa 3 del [bloque 4](planificacion/06-bloque-4.md)), y comprobar el ingreso. Esa preparación se analizó el 17 de noviembre, pero no se ha escrito ningún archivo de despliegue.

### 5.4 Historias que faltan, en este orden

| Orden | Historias | Necesita |
|---|---|---|
| 1 | Tratamientos: registrarlos y que el paciente los vea (HU-038, HU-039) | — |
| 2 | Registrar un paciente desde el panel (HU-024) y avisarle al correo anterior cuando cambien sus datos (HU-040, CA-5) | Un servicio de correo |
| 3 | Recuperar la contraseña por SMS (HU-005, D-39) y avisos por correo de cambios en la cita (HU-019) | HU-005 va con la etapa 4 del bloque 4. HU-019, un servicio de correo |
| 4 | Lo que falta de la historia clínica: copia en PDF para el paciente (HU-046), CIE-10 oficial completo, lista de municipios, y que las atenciones cerradas entren al asistente | El médico que revise los campos ([diseno/10](diseno/10-historia-clinica.md)). Las atenciones entran al asistente solo si el paciente aceptó la versión 2 del texto de IA, que falta escribir |
| 5 | Lo que falta de la factura: nota crédito, precio por tipo de cita, municipios | La factura del sector salud espera la pregunta 6 del marco normativo |

## 6. Cómo levantar todo en el computador

1. Abrir Docker Desktop.
2. En la raíz del proyecto: `docker compose up -d` (PostgreSQL 18 con `pgvector`).
3. En `servidor/`: `uv run alembic upgrade head` y luego `uv run uvicorn --factory vitalia.principal:crear --port 8000`.
4. En `pantallas/`: `npm run dev -- --port 5174 --strictPort`. Abrir http://localhost:5174.

Cuentas de prueba en la base de Docker, con datos inventados: la médica con cédula 52345678 y la paciente Rosa Elena Duarte con cédula 41652318. Las contraseñas están en `servidor/pruebas/conftest.py` y `pantallas/src/paciente/CrearCuenta.test.tsx`. Hay además cuatro pacientes con las 12 historias de prueba ya subidas e indexadas. Para empezar de cero: `docker compose down -v`.

**Si la aplicación dice "No se pudo conectar",** puede que la base esté apagada, porque no se enciende sola con el computador. Se enciende con `docker compose up -d` en la raíz.

**Archivos de la bitácora.** En `servidor/` quedaron dos exportaciones de prueba, `bitacora-*.jsonl`, con datos inventados. Git no las guarda y se pueden borrar.

**Si Docker Desktop se cierra al arrancar** con "An unexpected error occurred", la causa es un archivo de conexión viejo que queda tras apagar el computador sin cerrar Docker (`engine.sock`, en `AppData\Local\docker-secrets-engine`). Se arregla pulsando **Quit**, renombrando esa carpeta (por ejemplo a `docker-secrets-engine.viejo`) y abriendo Docker otra vez; Docker crea una nueva. **Nunca "Reset to factory defaults"**: borra la base con los pacientes de prueba. Pasó el 26 y el 27 de noviembre.

Si después de instalar un paquete las pantallas salen en blanco, hay que reiniciar `npm run dev`. Los demás comandos están en la sección 5 de [estado_desarrollo.md](estado_desarrollo.md).

## 7. Decisiones que definen el producto

| Tema | Cómo quedó |
|---|---|
| Tecnología | Python con FastAPI, PostgreSQL, React con Vite y TypeScript, archivos en Cloudflare R2 y Qwen (Alibaba, Singapur) detrás de un adaptador intercambiable |
| Base para programar | PostgreSQL 18 en Docker con la imagen `pgvector/pgvector:pg18-trixie` (D-29) |
| Asistente | Busca fragmentos (RAG) en los documentos del paciente y, cuando exista E9, en sus atenciones cerradas; siempre de un solo paciente, con `pgvector` en la misma base. Cada cita se comprueba contra lo enviado (D-30) |
| Código | Arquitectura limpia: dominio, casos de uso, adaptadores y entrada. Rápido, midiendo antes de optimizar (D-19) |
| Ingreso | Tipo y número de documento más contraseña. El documento identifica; nunca hace de contraseña (D-20) |
| Cuentas | Solo adultos (D-21, D-22) |
| Historia clínica | Dentro del sistema, con lo mínimo de la Resolución 1995 de 1999 para medicina general. Lo cerrado no se modifica (D-24, D-33) |
| Aspecto | Muro de títulos con acento verde azulado, tema claro y oscuro elegible en Perfil (D-34, reemplaza en lo visual a D-18 y D-25). Cada pantalla conserva la estructura del lienzo. El médico, en computador; el paciente, en celular y también en computador (D-33). Sistema en [DESIGN.md](DESIGN.md) |
| Iconos | Hugeicons, trazo redondeado (D-31, reemplaza D-26) |
| Marca | Vitalia, con el logo que entregó el dueño (D-44) |
| Firma de la atención | La sesión del médico con su nombre y su registro, sin volver a pedir la contraseña (D-40). Sigue abierta la pregunta 7 para el abogado |
| Bitácora | En la base, sin cambios ni borrados. Se consulta exportándola a JSON (D-43) |

Todas las decisiones (D-01 a D-44) y supuestos están en [04-decisiones-y-supuestos.md](planificacion/04-decisiones-y-supuestos.md).

## 8. Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Alcance, requisitos, marco normativo, decisiones y Kanban | [planificacion/](planificacion/) |
| 51 historias con criterios y tareas, y su orden | [historias-de-usuario/](historias-de-usuario/) y [RELACIONES.md](historias-de-usuario/RELACIONES.md) |
| Arquitectura, modelo de datos, API, asistente, pantallas, diagramas, base visual y herramientas | [diseno/01](diseno/01-arquitectura.md) a [diseno/09](diseno/09-herramientas-y-entrega.md) |
| Cómo se construye el asistente, paso a paso | [diseno/07-como-se-construye-el-asistente.md](diseno/07-como-se-construye-el-asistente.md) |
| Copia de los tableros del lienzo | [diseno/lienzo/](diseno/lienzo/) |
| Plan del bloque 4, por etapas | [planificacion/06-bloque-4.md](planificacion/06-bloque-4.md) |
| Diagnóstico de la interfaz antes del rediseño, a medias | [diseno/11-diagnostico-ui-ux.md](diseno/11-diagnostico-ui-ux.md) |
| Fuente del logo y guiones para regenerarlo | [diseno/marca/](diseno/marca/) |
| Campos de la historia clínica de medicina general y su norma | [diseno/10-historia-clinica.md](diseno/10-historia-clinica.md) |
| Historias clínicas inventadas para probar el asistente, con sus preguntas | [documentos-de-prueba/historias-clinicas/](documentos-de-prueba/historias-clinicas/) |
| Servidor: capas, migraciones (`0001` a `0015`) y pruebas | `servidor/` |
| Pantallas | `pantallas/`. Colores y temas en `src/comunes/estilos/variables.css`, movimiento en `src/comunes/estilos/hovers.css`, tema en `src/comunes/tema.ts`, iconos en `src/comunes/iconos.tsx` |
| Pruebas automáticas de GitHub | `.github/workflows/pruebas.yml` |
| Detalle técnico de cada paso del desarrollo | [estado_desarrollo.md](estado_desarrollo.md) |

**Fuera del repositorio**

| Qué | Enlace |
|---|---|
| Código | https://github.com/JAOSjavi/vitalia |
| Lienzo de diseño, la referencia de las pantallas | https://claude.ai/artifact/R6WLHr5eAt7FQztseugqQY |
| Prototipo navegable (comportamiento, versión del 13 de octubre) | https://claude.ai/artifact/4MN2vq99tcrQBzUWDJ4pEy |

El artefacto "Vitalia Salud", de agosto, es el demo de la versión anterior y no es referencia.

## 9. Antes de usar datos reales

Todo se construye y se prueba con datos inventados. Para atender pacientes reales hace falta:

1. **La respuesta del abogado** a las preguntas 2 (datos fuera de Colombia), 5 (envío del Resumen Digital de Atención) y 7 (firma de la historia clínica) del [marco normativo](planificacion/03-marco-normativo.md), y su revisión de los textos de autorización (versión 1 en `servidor/migraciones/textos/`; falta escribir la versión 2, con las atenciones y con Google, Twilio y ElevenLabs si se usan).
2. **Contrato de tratamiento de datos** con Alibaba, Render y Cloudflare, y con Google, Twilio y ElevenLabs cuando entren.
3. **Un médico que revise los campos** de la historia clínica.
4. **Respaldo de largo plazo:** la historia clínica se conserva 15 años y Render restaura pocos días.
5. **Cerrar el acceso a la base** a las direcciones que la necesitan y pasarla al plan pago.

## 10. Lo que no está verificado

| Tema | Situación |
|---|---|
| Servicios en la nube | Nada ha corrido contra Render ni R2. De Qwen solo los vectores |
| Respuestas del asistente con Qwen | Responden desde el 3 de noviembre; falta medirlas con las 20 preguntas de prueba. Con NVIDIA (D-32) fueron 19 de 20 bien |
| Lectura de fotos | El adaptador existe; sin medir con fotos reales |
| Pruebas automáticas de GitHub | Pasaron con el bloque 3, en la solicitud de cambio 1. Con el bloque 4 corrieron por primera vez al subir la rama, el 1 de diciembre; falta confirmar el resultado |
| Historias marcadas como hechas | El 1 de diciembre solo se compararon con el código la HU-044, la HU-049 y la HU-051, y a las tres les faltaba algo. Conviene revisar las demás antes de la fase de Pruebas |
| Diagnóstico de la interfaz | Falta el detector automático, y varios hallazgos no tienen una segunda comprobación ([diseno/11](diseno/11-diagnostico-ui-ux.md), sección 6) |
| Apagado de la base el 27 de noviembre | A las 5:33 p. m. recibió una orden de apagado normal, en plena revisión. No se sabe qué la envió |
| Permisos por fila en Render | Falta confirmar que el usuario por defecto no sea superusuario, porque ese se salta los permisos |
| `pgvector` en Render | Su documentación dice que se activa; sin probar |
| `pypdfium2` | Lee bien las 12 historias de prueba; falta probarlo con PDF de otras fuentes |
| Búsqueda del asistente | Medida con 12 historias; falta con más volumen y documentos de otras fuentes |
| Campos clínicos de la historia clínica | Adaptados de un modelo de oftalmología a medicina general ([diseno/10](diseno/10-historia-clinica.md)). Falta que los revise un médico |
| Nombres del CIE-10 | Los 110 diagnósticos frecuentes se escribieron a mano; falta compararlos con la tabla oficial de SISPRO |
| Memoria del servicio más pequeño de Render (512 MB) para leer escaneados | Sin medir |
| Proyecto de resolución que reemplazaría la 1995 de 1999 | Publicado el 22 de julio de 2026; al 13 de octubre no estaba expedido |

## 11. Reglas que no se pueden olvidar

- **Solo datos inventados o anonimizados** hasta cumplir la sección 9.
- Lo que sube el paciente son antecedentes. La historia clínica de las atenciones del consultorio va aparte, en la épica E9.
- Una atención cerrada y un tratamiento guardado no se modifican ni se borran.
- El asistente ayuda a leer, no diagnostica ni escribe la historia clínica.
- Sin autorización del paciente no hay asistente, no se indexa nada y las fotos no se envían al proveedor. Al retirarla se borran sus fragmentos.
- Ninguna clave entra al repositorio ni pasa por el chat.
- Toda tabla nace con su permiso por fila en la misma migración.
- Cada pantalla copia la estructura y las medidas de su tablero del lienzo; lo que todavía no existe se omite y se dice, no se inventa.

## 12. Forma de trabajo acordada

- Kanban sobre las cinco fases del ciclo de vida; primero las bases, después el código.
- Solo lo útil: sin funciones "por si acaso" ni pantallas de verificación. Se construye por historias.
- Pocas preguntas: se decide, se escribe el supuesto y se corrige sobre el documento. Los gustos visuales se deciden viendo opciones lado a lado.
- Al construir el asistente, cada paso se explica con su código real, de forma sencilla.
- Los commits van solo a nombre del dueño del proyecto, sin coautor, y en español.
- Al terminar una sesión se actualiza este archivo.
