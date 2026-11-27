# Bloque 4 · Perfil, marca, ingreso y agente de voz

**Fase del ciclo de vida:** Planificación
**Versión:** 1.0 · 26 de noviembre de 2026

Plan de lo que pidió el dueño del proyecto el 26 de noviembre: un perfil completo, el logo del médico, entrar con Google o con SMS y un agente de voz que gestione citas por teléfono. Las decisiones están en [04-decisiones-y-supuestos.md](04-decisiones-y-supuestos.md), de D-37 a D-42 y de S-28 a S-31.

Las historias van aquí con sus criterios principales. Su archivo en `historias-de-usuario/` se escribe cuando la etapa entra a Planificación en el [tablero](05-kanban.md).

---

## 1. Lo pedido y cómo quedó

| Pedido | Cómo quedó | Decisión |
|---|---|---|
| Actualizar datos, poner foto, cambiar contraseña | Pantalla Perfil para los dos usuarios. El paciente cambia su contacto y su dirección; lo que identifica la historia clínica solo lo corrige el médico | D-37 |
| El perfil abajo en el menú, no solo en Inicio | Bloque abajo en el menú del médico y en el del paciente en computador. En el celular, Ajustes pasa a ser Perfil | D-37 |
| Entrar con Google | Solo a una cuenta que ya existe, vinculada desde el perfil | D-38 |
| Entrar con SMS | Código de 6 dígitos al celular registrado. También sirve para recuperar la contraseña | D-39 |
| Quitar la firma con contraseña | El cierre de la atención se confirma sin escribir la contraseña | D-40 |
| Agendar con una llamada | Agente de voz para pacientes registrados, solo para citas | D-41 |
| Logo propio | El logo del médico Jaime Lozano | D-42 |
| Detalles de interfaz | Tres van dentro de las historias; los demás se eligen (sección 3, etapa 7) | — |

## 2. Orden

| Etapa | Qué | Depende de | Lo que se necesita del dueño |
|---|---|---|---|
| 0 | Bases, sin código | — | — |
| 1 | Perfil | 0 | — |
| 2 | Marca | 0 | El archivo original del logo, si existe |
| 3 | Despliegue | 0 | Cuentas de Render y de Cloudflare, y un dominio |
| 4 | Ingreso por SMS | 3 | Cuenta de Twilio |
| 5 | Ingreso con Google | 1 y 3 | Proyecto en Google Cloud |
| 6 | Agente de voz | 3 y 4 | Cuenta de ElevenLabs y un número colombiano en Twilio |
| 7 | Detalles elegidos | — | Elegir cuáles |

**Por qué este orden.** Perfil y marca no dependen de nadie y se ven de inmediato. El despliegue va antes de SMS, Google y voz por tres razones: el agente consulta la API de Vitalia por internet, Google en producción exige dominio y página de privacidad, y publicada la aplicación se prueba desde el celular. La base gratuita de Render vence a los 30 días de creada, así que se crea al empezar la etapa 3 y no antes.

## 3. Etapas

### Etapa 0 · Bases

1. Guardar en un commit el trabajo pendiente de facturas (migración 0013, Mis facturas y el detalle de la factura) con sus pruebas en verde, y unir el bloque 3 a `master` (sección 5.1 de [ESTADO.md](../ESTADO.md)).
2. Escribir los archivos de las historias de cada etapa al empezarla, con las épicas nuevas E10 Agente de voz y E11 Marca y experiencia cuando les toque, y actualizar [RELACIONES.md](../historias-de-usuario/RELACIONES.md) y el total de [01-alcance-y-flujo.md](01-alcance-y-flujo.md).
3. Antes de la etapa 4, el borrador de la versión 2 del texto de autorización, con los encargados nuevos (Google, Twilio, ElevenLabs y el modelo de lenguaje del agente), para el abogado. Esa versión ya hacía falta para que las atenciones entren al asistente (D-30). Las etapas 1 a 3 no suman encargados.

### Etapa 1 · Perfil

HU-048, HU-049, HU-050 y lo que falta de HU-040 y HU-041:
- **HU-040, del lado del paciente:** cambiar su teléfono y su correo, y ver sin poder editar lo que identifica la historia clínica (CA-1 y CA-2).
- **HU-040, del lado del médico:** corregir los datos desde la ficha (CA-3 y CA-4).
- **HU-041:** que el paciente complete sus datos desde el perfil, con la lista oficial de municipios.

También va aquí el cierre de la atención sin contraseña (D-40), que es un cambio pequeño en la pantalla de atención y en su caso de uso.

### Etapa 2 · Marca

HU-051. Antes de construir, se muestran opciones lado a lado:
- El logo en el ingreso y en el menú.
- El acento de la aplicación: el verde azulado actual frente a los verdes del logo (S-30).

La foto que llegó es pequeña y está borrosa. Con el archivo original queda exacto; sin él, se redibuja a partir de la foto.

### Etapa 3 · Despliegue

Lo que quedó revisado el 17 de noviembre, antes de pausar:

- **Un solo servicio web en Render** con la API y las pantallas en la misma dirección. Así la cookie de sesión funciona sin configurar CORS y sin un dominio aparte para la API.
- **Las migraciones corren al arrancar el servicio.** La orden previa al despliegue de Render solo existe en los planes pagos.
- **`vitalia_api` debe existir antes de la primera migración**, porque las migraciones le dan permisos por nombre. Render crea usuarios desde su panel. Falta confirmar que el usuario de Render no se salte los permisos por fila.
- **`pgvector`:** Render lo trae desde PostgreSQL 13 y la migración 0005 lo activa.
- **Los archivos van a R2 en esta misma etapa (HU-027).** El servicio gratuito se duerme a los 15 minutos sin uso y borra sus archivos locales al reiniciar, así que los documentos y las fotos se perderían.
- **Uvicorn debe leer las cabeceras del proxy de Render.** Sin ellas, el bloqueo por intentos ve siempre la misma dirección para todos los equipos.
- **Dominio propio.** Lo pide Google, y el agente de voz y los SMS enlazan a él.

Tareas: imagen de Docker, archivo de Render, adaptador de R2, primer despliegue y las pruebas de la fase 4 contra los criterios de aceptación.

### Etapa 4 · Ingreso por SMS

HU-052 y HU-005 ajustada: el mismo código sirve para entrar y para definir una contraseña nueva.

### Etapa 5 · Ingreso con Google

HU-053.

### Etapa 6 · Agente de voz (E10)

HU-054 a HU-057. Así funciona una llamada:

1. El paciente marca el número de Twilio y ElevenLabs contesta.
2. Al empezar, ElevenLabs le pasa a Vitalia el número que llama. Vitalia solo responde si es de un paciente, sin entregar datos, y abre una sesión de llamada.
3. El agente pide el documento y Vitalia lo compara en el servidor. Si llaman desde otro número, Vitalia manda un código por SMS al celular registrado. Hasta ese momento las herramientas no devuelven nada.
4. Con la identidad comprobada, el agente usa las herramientas de Vitalia: horarios libres, agendar, próxima cita, mover y cancelar. Cada una pasa por los mismos casos de uso y permisos por fila que la aplicación, con el paciente como identidad.
5. Cada llamada queda en la bitácora, marcada "por teléfono".

Vitalia no guarda el audio. Se prueba con el personal llamando desde sus celulares, con pacientes inventados.

### Etapa 7 · Detalles para elegir

Tres detalles van dentro de las historias porque salen casi gratis:
- La foto del paciente en Hoy y en la ficha (HU-049).
- El ícono para instalar la aplicación en el celular (HU-051).
- El código del SMS que el celular propone solo (HU-052).

Los demás se eligen:

| Detalle | Para | Por qué | Tamaño |
|---|---|---|---|
| Agregar la cita al calendario del celular | Paciente | No se le olvida; hoy no existe | Pequeño |
| "Cómo llegar" con enlace al mapa | Paciente | Inicio muestra la dirección, pero sin enlace | Pequeño |
| Confirmar asistencia el día anterior ("Sí voy" o "Necesito moverla") | Paciente y médico | Baja las inasistencias; el médico lo ve en Hoy | Mediano |
| Letra más grande en Perfil | Paciente | Pacientes mayores | Pequeño |
| Aviso antes de que venza la sesión, con "seguir aquí" | Médico | No pierde lo que escribe en una atención | Pequeño |
| Línea de "ahora" en el calendario y aviso de atraso en Hoy | Médico | Ve de un vistazo si va tarde | Pequeño |
| Buscar paciente con Ctrl+K desde cualquier pantalla | Médico | Menos clics entre consultas | Pequeño |
| Mostrar la forma de la pantalla mientras carga | Los dos | No queda en blanco al abrir | Pequeño |

## 4. Historias nuevas

| ID | Historia | Épica | Rol | Puntos |
|---|---|---|---|---|
| HU-048 | Mi perfil | E1 | Paciente, Médico | 3 |
| HU-049 | Foto de perfil | E1 | Paciente, Médico | 3 |
| HU-050 | Cambiar la contraseña | E1 | Paciente, Médico | 2 |
| HU-051 | Logo del consultorio en la aplicación | E11 | Paciente, Médico | 3 |
| HU-052 | Entrar con un código por SMS | E1 | Paciente, Médico | 5 |
| HU-053 | Entrar con Google | E1 | Paciente, Médico | 5 |
| HU-054 | Identificar a quien llama | E10 | Paciente | 5 |
| HU-055 | Agendar una cita por teléfono | E10 | Paciente | 5 |
| HU-056 | Consultar, mover y cancelar por teléfono | E10 | Paciente | 3 |
| HU-057 | Número y configuración del agente | E10 | Sistema | 3 |
| **Total** | | | | **37** |

Se suman las que ya existían y se completan aquí: HU-005, HU-027, HU-040 y HU-041.

### HU-048 · Mi perfil

> Como paciente o médico, quiero mi perfil a la mano en el menú, para ver y cambiar mis datos y mi cuenta sin buscarlos.

- **CA-1** · Dado que uso computador, cuando miro el menú, entonces abajo veo mi foto o mis iniciales y mi nombre, y al tocarlo se abre mi perfil.
- **CA-2** · Dado que soy paciente y uso el celular, cuando miro la barra de abajo, entonces la última sección es Perfil, con mi foto o mis iniciales.
- **CA-3** · Dado que abro mi perfil, entonces encuentro mis datos, mi foto, el cambio de contraseña, la apariencia, las formas de ingreso y el botón de salir.
- **CA-4** · Inicio ya no tiene el círculo de perfil y el menú del médico ya no tiene Ajustes aparte.

### HU-049 · Foto de perfil

> Como paciente o médico, quiero poner mi foto, para que el otro me reconozca.

- **CA-1** · Dado que elijo una foto JPG o PNG de hasta 5 MB, cuando la ajusto al cuadro y guardo, entonces aparece en mi perfil y en el menú.
- **CA-2** · Dado que uso el celular, cuando elijo la foto, entonces puedo tomarla con la cámara.
- **CA-3** · La foto del paciente la ven él y el médico, en Hoy y en la ficha; la del médico la ven sus pacientes. Nadie más.
- **CA-4** · Dado que quito mi foto, cuando confirmo, entonces vuelven mis iniciales y el archivo se borra.
- **CA-5** · La foto se guarda reducida y sin los datos de ubicación que agrega la cámara.

### HU-050 · Cambiar la contraseña

> Como paciente o médico, quiero cambiar mi contraseña, para mantener segura mi cuenta.

- **CA-1** · Dado que escribo mi contraseña actual y la nueva, cuando la actual no coincide, entonces no cambia nada y me lo dice.
- **CA-2** · Mientras escribo la nueva, veo cuáles de las reglas del registro ya cumple.
- **CA-3** · Dado que la cambio, cuando termina, entonces se cierran mis otras sesiones y la de este equipo sigue abierta.
- **CA-4** · El cambio queda en la bitácora, sin la contraseña.

### HU-051 · Logo del consultorio en la aplicación

> Como médico, quiero que la aplicación lleve mi logo, para que mis pacientes la reconozcan como de mi consultorio.

- **CA-1** · El logo JL, redibujado en vector, aparece en el ingreso, en el registro y en los menús, nítido en el tema claro y en el oscuro.
- **CA-2** · La pestaña del navegador muestra el rombo.
- **CA-3** · Dado que uso el celular, cuando agrego la aplicación a la pantalla de inicio, entonces aparece con el rombo y su nombre.
- **CA-4** · Puesto lado a lado con el original, coinciden la forma, las proporciones y los colores.

### HU-052 · Entrar con un código por SMS

> Como paciente o médico, quiero entrar con un código que me llega al celular, para no depender de recordar la contraseña.

- **CA-1** · Dado que elijo "Entrar con código" y escribo mi documento, cuando lo pido, entonces llega un código de 6 dígitos al celular registrado.
- **CA-2** · Dado que escribo el código dentro de los 5 minutos, cuando lo envío, entonces entro, y ese código y los anteriores dejan de servir.
- **CA-3** · Dado que el código venció o no coincide, cuando lo envío, entonces se rechaza y puedo pedir otro después de 60 segundos. Hay un tope de envíos por documento y por hora, y los fallos cuentan para el bloqueo de ingreso (S-07 y S-24).
- **CA-4** · Dado que el documento no está registrado, cuando pido el código, entonces veo el mismo mensaje que si lo estuviera.
- **CA-5** · Dado que llega el SMS, cuando estoy en la casilla del código, entonces el celular lo propone solo.

### HU-053 · Entrar con Google

> Como paciente o médico, quiero entrar con mi cuenta de Google, para entrar con un toque.

- **CA-1** · Dado que estoy en mi perfil, cuando vinculo mi cuenta de Google confirmando con mi contraseña, entonces queda vinculada. Una cuenta de Google se vincula a una sola cuenta de Vitalia.
- **CA-2** · Dado que la vinculé, cuando elijo "Entrar con Google" en el ingreso, entonces vuelvo de Google dentro de mi cuenta.
- **CA-3** · Dado que esa cuenta de Google no está vinculada, cuando intento entrar, entonces me dice que entre primero con mi documento y la vincule desde el perfil. No se crea ninguna cuenta.
- **CA-4** · Dado que la quiero quitar, cuando la desvinculo desde el perfil, entonces deja de servir para entrar.
- **CA-5** · Vitalia solo le pide a Google el identificador de la cuenta y el correo.

### HU-054 · Identificar a quien llama

> Como paciente, quiero que el agente me reconozca por mi número y mi documento, para que nadie maneje mis citas por mí.

- **CA-1** · Dado que llamo desde mi celular registrado, cuando digo mi número de documento, entonces el agente me lo repite, me saluda por mi nombre y sigue.
- **CA-2** · Dado que llamo desde otro número, cuando digo mi documento, entonces me llega un código por SMS al celular registrado y el agente me pide decirlo.
- **CA-3** · Dado que el documento no coincide o el código falla tres veces, entonces el agente no da ningún dato y termina la llamada con amabilidad.
- **CA-4** · Dado que no estoy registrado, cuando el agente lo detecta, entonces me ofrece enviar por SMS el enlace para crear la cuenta.
- **CA-5** · La comprobación la hace Vitalia en el servidor. Antes de ella, ninguna herramienta devuelve datos.

### HU-055 · Agendar una cita por teléfono

> Como paciente registrado, quiero agendar una cita llamando, para no tener que abrir la aplicación.

- **CA-1** · Dado que pido una cita, cuando el agente me pregunta el tipo, entonces me ofrece los horarios libres más cercanos, con las mismas reglas de la aplicación: horario, anticipación y bloqueos.
- **CA-2** · Dado que elijo uno, cuando el agente me repite tipo, día y hora, entonces la cita se crea solo si confirmo.
- **CA-3** · Dado que otra persona tomó ese horario durante la llamada, cuando confirmo, entonces el agente me lo dice y me ofrece el siguiente.
- **CA-4** · Al crearse, me llega un SMS con el día, la hora y la dirección.
- **CA-5** · La cita aparece en mi aplicación y en la agenda del médico, marcada "por teléfono".

### HU-056 · Consultar, mover y cancelar por teléfono

> Como paciente registrado, quiero saber, mover o cancelar mi cita llamando, para resolverlo sin la aplicación.

- **CA-1** · Dado que pregunto por mi cita, entonces el agente me dice la próxima, con día, hora y tipo.
- **CA-2** · Dado que pido moverla o cancelarla, cuando confirmo, entonces se hace con las mismas reglas de la aplicación (S-03). Si ya no se puede, me lo explica.
- **CA-3** · Dado que pregunto algo de salud o de mi historia clínica, entonces el agente me dice que eso lo trata el médico en la consulta.

### HU-057 · Número y configuración del agente

> Como sistema, necesito el número y el agente configurados, para que las llamadas lleguen y usen Vitalia de forma segura.

- **CA-1** · Un número colombiano de Twilio está conectado al agente de ElevenLabs.
- **CA-2** · Al contestar, el agente se presenta como asistente automático del consultorio y avisa cómo se tratan los datos de la llamada.
- **CA-3** · Habla en español, con una voz elegida entre opciones, y cuelga a los 8 minutos como máximo.
- **CA-4** · Las herramientas de Vitalia solo aceptan peticiones firmadas con el secreto compartido con ElevenLabs.
- **CA-5** · Vitalia no guarda el audio. En ElevenLabs se guarda lo mínimo que permita el plan.
- **CA-6** · Cada llamada queda en la bitácora: quién llamó, qué hizo y cómo terminó.

## 5. Costos

Lo que publica cada proveedor al 26 de noviembre de 2026. Se confirma al crear cada cuenta.

| Servicio | Para qué | Cómo cobra |
|---|---|---|
| Render | API, pantallas y base | Plan gratuito con límites. La base gratuita vence a los 30 días |
| Cloudflare R2 | Documentos y fotos | Por espacio usado; tiene un nivel gratuito |
| Dominio | Dirección propia | Pago anual |
| Twilio | Número del agente y SMS | Mensualidad del número, minutos entrantes y cada SMS |
| ElevenLabs | Agente de voz | Por minuto de conversación, unos 0,08 USD según su página (las fuentes no coinciden), más el plan |
| Google | Entrar con Google | Sin costo |
| Dapta, como comparación | Agente de voz | 333 créditos por minuto (unos 0,33 USD), cobrado por minuto completo; número colombiano por unos 28 USD al mes; plan Pro de 99 USD al mes con 100.000 créditos |

## 6. Lo que no está verificado

| Tema | Situación |
|---|---|
| Precio real de ElevenLabs | Las fuentes no coinciden; se ve al crear la cuenta |
| Número colombiano en Twilio | Pide un comprobante de dirección en la ciudad del número; falta saber cuánto tarda la aprobación |
| Documento dictado por teléfono | Falta medir si el reconocimiento de voz entiende bien 10 dígitos. El agente los repite antes de comprobarlos |
| Voz en español de Colombia | Se eligen y escuchan opciones antes de publicar |
| Firma sin contraseña | La pregunta 7 sigue con el abogado |
| Datos fuera de Colombia | Google, Twilio y ElevenLabs esperan la pregunta 2 y el texto de autorización versión 2 |
| Usuario de Render y permisos por fila | Se comprueba en la etapa 3 |

## Fuentes

- [ElevenLabs: agente de agendamiento para salud](https://elevenlabs.io/es/blog/elevenagents-for-healthcare-build-an-inbound-appointment-scheduling-agent)
- [ElevenLabs: variables de la llamada, entre ellas el número de quien llama](https://elevenlabs.io/docs/eleven-agents/customization/personalization/dynamic-variables)
- [ElevenLabs: llamadas con Twilio](https://elevenlabs.io/docs/eleven-agents/customization/personalization/twilio-personalization)
- [ElevenLabs: SIP trunking](https://elevenlabs.io/docs/eleven-agents/phone-numbers/sip-trunking)
- [ElevenLabs: HIPAA y modo sin retención](https://elevenlabs.io/docs/eleven-agents/legal/hipaa)
- [ElevenLabs: precios de agentes](https://elevenlabs.io/it/pricing/agents)
- [Dapta: llamadas entrantes](https://docs.dapta.ai/ai-voice-agents/inbound-calls-and-how-to-activate-them)
- [Dapta: cómo funcionan los créditos](https://docs.dapta.ai/fundamentals/how-credits-work-in-dapta)
- [Twilio: requisitos para números en Colombia](https://www.twilio.com/en-us/guidelines/co/regulatory)
- [Render: plan gratuito](https://render.com/docs/free)
- [Render: despliegues y orden previa](https://render.com/docs/deploys)
- [Render: extensiones de PostgreSQL](https://render.com/docs/postgresql-extensions)
