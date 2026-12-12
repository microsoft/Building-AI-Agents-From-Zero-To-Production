# Lección 11: Dale voz a tu agente con los agentes de voz de Foundry

> **Estado (verificado con Microsoft Learn el 10 de diciembre de 2026).** Microsoft Foundry **Los agentes de voz están
> disponibles con carácter general (GA)**. Algunos elementos relacionados aún están en **versión preliminar**: los agentes de voz GPT-Live
> (`sub_protocol: live`), el `microsoft-realtime-flash-1` modelo, las vinculaciones SIP, las campañas de telefonía,
> la entrega posterior a la llamada, los subagentes en línea y WebRTC. Esta lección usa solo la ruta GA y marca cada elemento de
> versión preliminar. *Versión preliminar* significa que no hay ningún acuerdo de nivel de servicio, las características pueden cambiar y Microsoft
> no lo recomienda para producción.

> **Qué se ha validado.** Ejecución en directo el 10 de diciembre de 2026 con un proyecto Foundry temporal:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), la creación del agente de voz administrado
> y `voice_client.py` con `--text` y `--wav` (saludo, llamada a herramienta, transcripción y audio
> de vuelta). **No se ejecutó:** `azd deploy` hasta completarse (consulta la última sección), el cliente de micrófono, la
> ruta del contenedor hospedado y el área de pruebas. Las pruebas sin conexión se ejecutan en CI sin una cuenta de Azure.

En la [Lección 2](../lesson-2-agent-development/README.md) creaste agentes de texto. Muchos usuarios reales no
quieren escribir: quieren hablar con las manos libres y oír una respuesta en menos de un segundo. Un **agente de voz**
hace exactamente eso. En esta lección crearás uno con un único `azd` comando, lo implementarás y mantendrás una
conversación con él desde Python **sin micrófono**.

## Qué aprenderás

- En qué se diferencia un agente de voz de los agentes de texto que creaste antes.
- Las dos formas de ejecutar uno: **administrado** (Foundry lo hospeda todo) o un **contenedor hospedado** (tu código
  genera las respuestas).
- Qué hacen la configuración del modelo en tiempo real, la voz, la detección de turnos y la transcripción.
- Cómo se conecta un cliente mediante un WebSocket y el orden de los eventos que aparecen en una conversación.
- Cómo probarlo con texto escrito o un archivo de audio grabado y, (opcionalmente,) con un micrófono.
- Aspectos básicos de latencia, costo, región y seguridad.

## Requisitos previos

1. [Lección 2](../lesson-2-agent-development/README.md) (sabes qué son un agente, las instrucciones y una herramienta).
2. Un proyecto de Microsoft Foundry en una región donde estén disponibles los agentes de voz (consulta
   [las regiones admitidas](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   y la página **Modelos** de tu proyecto).
3. El rol **Usuario de Foundry** en el proyecto (te permite crear agentes y llamarlos).
4. Azure CLI con sesión iniciada (`az login`), **Azure Developer CLI (`azd`) 1.37.0 o posterior** con la
   `azure.ai.agents` extensión **1.0.0 o posterior** (la lección se ejecutó con azd 1.40.2 y la extensión 1.3.1), y
   **Python 3.12 o posterior**.
5. **Nota sobre el costo.** Los agentes de voz cobran por la entrada y salida del modelo en tiempo real, (los tokens de audio,)el reconocimiento de voz
   para la transcripción y cualquier función telefónica o de avatar que agregues. Una conversación de prueba breve
   cuesta unos centavos; dejar una sesión abierta, no. Consulta
   [Precios de los agentes basados en voz](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing).

Configura Python desde la carpeta de la lección:

```powershell
cd lesson-11-voice-agents
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

```bash
cd lesson-11-voice-agents
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 1. ¿Agente de voz o agente de texto?

Un **agente de voz** es un agente de Foundry cuyo entorno de ejecución es una sesión en directo de **voz a voz** en lugar de una
solicitud y respuesta. El audio fluye en ambas direcciones por una única conexión abierta. Foundry ejecuta la
sesión a través de **Voice Live,**, el servicio que gestiona el reconocimiento de voz, **la gestión de turnos,** (saber
cuándo dejaste de hablar), el modelo y la síntesis de voz.

| | Agente de texto (Lección 2) | Agente de voz |
|---|---|---|
| Entrada y salida | Texto, una solicitud y una respuesta | Audio en streaming en ambas direcciones (el texto también funciona) |
| Conexión | HTTPS (API de respuestas) | Un WebSocket por conversación |
| Quién decide cuándo termina un turno | Tú (envías un mensaje) | El servicio (detección de turnos) |
| ¿Puede el usuario interrumpir? | No | Sí (interrupción) |
| Probar con `azd ai agent invoke` | Sí | **No.** No es un cliente de voz. Usa el área de pruebas o un cliente de Voice Live, como el de esta lección |
| Modo de interacción | Modificable | **Fijo al crear el agente.** Para cambiarlo, crea otro agente |

Existen dos **arquitecturas** . El servicio elige una según el modelo seleccionado:

| Arquitectura | Flujo | Elígela cuando |
|---|---|---|
| **Voz a voz nativa** (modelo en tiempo real) | entrada de audio, modelo, salida de audio | Quieres una conversación lo más natural posible y con la menor latencia. Esta lección la usa |
| **En cascada** | reconocimiento de voz, modelo de texto, síntesis de voz | Necesitas un modelo de texto y control total de la transcripción o las voces de Azure, y aceptas una mayor latencia |

## 2. ¿Contenedor administrado o hospedado?

| Opción | Dónde se ejecuta la lógica | Estado | Úsalo cuando |
|---|---|---|---|
| **Agente de voz administrado** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Sin código ni contenedor, **ni implementación de modelo propia** | GA | Bastan las instrucciones y las herramientas. **Esta lección** |
| Agente de voz administrado con tu propio modelo (`modelType: self_deployed`) | Foundry, en una implementación que hayas creado | GA | Debes usar tu propia implementación (por cuota, cumplimiento normativo o un modelo de texto en cascada) |
| **Contenedor de voz hospedado** (`conversationEngine: { type: hosted_agent }`) | Tu agente hospedado ([Lección 4](../lesson-4-agentdeployment/README.md)) genera el texto de la respuesta; un contenedor de voz agrega el habla | Consulta el artículo de Learn: algunas partes están marcadas como versión preliminar | Tu lógica necesita código personalizado, por ejemplo, un marco de trabajo o acceso a datos privados |

Las dos opciones administradas ofrecen la misma experiencia de cliente. El contenedor hospedado agrega dos servicios en uno:
`azure.yaml` (el destino hospedado y un contenedor de voz que apunta a él con `conversationEngine`). Esta lección
no lo implementa; empieza con la
[guía de Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Configuración que determina una conversación

| Configuración | Qué hace | En esta lección |
|---|---|---|
| **Modelo** (`model.id`) | El modelo de voz en tiempo real. Con `modelType: managed`, el **servicio** lo hospeda | `gpt-realtime-2.1` |
| **Voz** (`voice`, o `audio.output.voice`) | Cómo suena el agente. Por ejemplo, voces estándar de Azure como `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Detección de turnos** (`audio.input.turnDetection`) | Cuándo termina de hablar quien llama. Está activada de forma predeterminada. Entre los tipos se incluyen `server_vad` (basados en el silencio), `semantic_vad` y los tipos semánticos de Azure | Predeterminado |
| **Transcripción** (`audio.input.transcription`) | Texto de lo que dijo quien llama, para registros y visualización. Un *nombre* de modelo, como `azure-speech`, no una implementación | Predeterminado |
| **Saludo** (`greeting`) | Lo que dice el agente cuando comienza una sesión | Una plantilla |
| **Instrucciones** | Las indicaciones de voz son breves: personalidad, contexto («en una llamada»), tono, objetivo y límites | Consulta `azure.yaml` |
| **Herramientas** (`tools`) | Funciones que puede invocar el agente. Tu cliente ejecuta una `function` herramienta y devuelve el resultado | `get_onboarding_checklist` |
| **Formato de audio** | PCM mono de 24 kHz y 16 bits de forma predeterminada | Igual |

Abre `azure.yaml` en esta carpeta. Todo lo anterior que configuras está en un bloque de servicio, sin código.
Learn documenta la lista completa de campos avanzados
[Configurar un agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Elige el modelo con el calendario de retirada a la vista.** Los modelos en tiempo real se retiran según un
> calendario publicado. El 10 de diciembre de 2026, Learn indicaba que `gpt-realtime` (2025-08-28) se retiraría el 2 de marzo de 2027 (con un reemplazo
> `gpt-realtime-2.1`), `gpt-realtime-mini` el 15 de junio de 2027 (con un reemplazo `gpt-realtime-2.1-mini`) y
> `gpt-live-1` el 10 de septiembre de 2027 (con un reemplazo `gpt-live-1.1`). La `azd` ayuda aún muestra
> `gpt-realtime` como opción predeterminada, así que esta lección la configura `gpt-realtime-2.1` explícitamente. Consulta el
> [calendario de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> antes de crear nada. La política del curso de `gpt-5.1` para los agentes de texto no se aplica a los modelos en tiempo real. Son
> familias de modelos distintas, con sus propias fechas.

## 4. Crear e implementar el agente de voz

`azd ai agent init --kind prompt-voice` crea el manifiesto por ti. Este repositorio ya incluye el
resultado con las instrucciones, el saludo y la herramienta de Dev Buddy, así que puedes omitir `init` y usarlo `azure.yaml` tal cual.
Para ver qué `init` genera, ejecútalo en una carpeta temporal vacía:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

El comando escribe `kind: prompt-voice`, `modelType: managed`, `model.id` y `voice`. La `--voice`
marca solo se usa para **agentes de voz** nuevos: para cambiar la voz más adelante, edita `azure.yaml`. Ten en cuenta que `init` en un
proyecto existente también escribe el punto de conexión del proyecto en `azure.yaml`. No confirmes ese archivo con tu
punto de conexión real.

Para implementar el agente de esta lección, copia `azure.yaml` en una carpeta vacía y luego ejecuta `azd ai agent init`
y elige tu proyecto, o indica uno que ya tengas. Los pasos de abajo presuponen que estás dentro de una
carpeta cuyo archivo `azure.yaml` define el `dev-onboarding-voice` servicio y un entorno de azd:

```powershell
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

```bash
azd provision
azd deploy dev-onboarding-voice
azd ai agent show dev-onboarding-voice --output json
azd ai agent endpoint show dev-onboarding-voice --output json
```

`azd provision` solo se necesita si el proyecto aún no existe; si reutilizas uno existente,
omite ese paso. En la salida del punto de conexión, busca el valor `endpoints.voice` que termina en `/endpoint/protocols/voice?api-version=v1`.
Esa es la dirección WebSocket del protocolo de voz.

## 5. Conectarse desde Python sin micrófono

`voice_client.py` abre un WebSocket de Voice Live a tu agente mediante el SDK de Foundry
(`azure-ai-projects` 2.11.0, `project.voice_agents.realtime.connect`) y tu propio inicio de sesión
(`DefaultAzureCredential`). Solo necesita el punto de conexión del proyecto y el nombre del agente:

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:VOICE_AGENT_NAME = "dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export VOICE_AGENT_NAME="dev-onboarding-voice"
python voice_client.py --text "What should I do on day two?" --save-audio reply.wav
```

El cliente muestra el saludo, procesa tu pregunta, responde localmente a cualquier llamada a herramienta y muestra la transcripción,
la cantidad de audio recibido, el tiempo hasta el primer audio y los tipos de eventos recibidos. Para que escuche una
pregunta grabada como si proviniera de un micrófono, pasa un archivo WAV mono de 24 kHz y 16 bits con `--wav question.wav`; el cliente
lo transmite a velocidad en tiempo real y, a continuación, agrega un segundo de silencio para que la detección de turnos detecte que dejaste de hablar.

### Flujo de eventos

No hace falta memorizar el protocolo, pero conocer el orden te ayudará a depurar:

| Paso | Evento (del servidor al cliente, salvo que se indique lo contrario) | Significado |
|---|---|---|
| 1 | `session.created`, `session.updated` | La sesión se inició con la configuración de tu agente |
| 2 | `response.created`, luego `response.output_audio.delta` y `response.output_audio_transcript.*` | Se reproduce el saludo |
| 3 | `conversation.item.create` y `response.create` (del cliente al servidor) | Envías un turno escrito. Con audio, envías `input_audio_buffer.append` en su lugar |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | La detección de turnos detectó cuándo empezaste y dejaste de hablar (solo audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | El texto de lo que dijiste |
| 6 | `response.function_call_arguments.done` | El agente quiere usar tu herramienta. Respondes con un `function_call_output` elemento y `response.create` |
| 7 | `response.output_audio.delta` (muchos), `response.output_audio_transcript.done` | La respuesta hablada, en pequeños fragmentos que se reproducen a medida que llegan |
| 8 | `response.done` | El turno terminó. `status` es `completed`, o indica el motivo |

Todo es texto JSON en un único WebSocket; el audio está codificado en base64 dentro de `delta`.
los mismos eventos, por eso el SDK los expone como objetos tipados.

## 6. Opcional: usar un micrófono

`voice_mic.py` transmite el audio de tu micrófono al agente y reproduce la respuesta; si interrumpes (al hablar,
se descarta el audio en cola). Usa auriculares para que el agente no se oiga a sí mismo.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Este paso es **opcional y no se valida** en este curso: la máquina de prueba no tenía hardware de audio. Si
> no funciona correctamente, prueba el mismo agente en el área de pruebas del portal de Foundry (**Crear > Agentes >** tu agente **> Abrir
> en el área de pruebas**) para distinguir un problema del cliente de uno del agente.

## 7. Latencia, coste, regiones y seguridad

- **Latencia.** Una conversación natural necesita que el primer audio llegue en bastante menos de un segundo. El cliente imprime el
  *tiempo hasta el primer audio*. Las llamadas a herramientas aumentan este tiempo, así que procura que sean rápidas y usa una respuesta provisional (breve, como
  «un momento») para las más lentas. Una arquitectura en cascada añade un salto por cada etapa.
- **Coste.** Los cargos dependen de los tokens de audio y de los servicios de voz, así que incluso una sesión larga y silenciosa sigue
  teniendo un coste. Cierra las sesiones que ya no necesites. El `response.done` evento puede incluir un coste estimado que
  el cliente imprime. Tómalo como una estimación, no como una factura.
- **Regiones y modelos.** La disponibilidad depende de la región del proyecto, el modelo, la voz y la suscripción.
  Consulta la página **Modelos** del portal, no solo esta lección.
- **Seguridad.** Nunca incluyas claves ni tokens en una página web o una aplicación móvil. El cliente de Python inicia sesión con tu
  identidad de Microsoft Entra ID. Una aplicación de navegador debería obtener una credencial de corta duración de **tu propio
  back-end**, que tenga la identidad y el rol Foundry User. No registres audio completo ni transcripciones: una
  voz puede identificar a una persona, por eso `.gitignore` se excluyen `*.wav`.
- **Protecciones.** Indica en las instrucciones que el agente no debe pedir contraseñas ni tokens, tal como hacen las instrucciones de esta
  lección, y añade una política de seguridad del contenido como en la [Lección 5](../lesson-5-hosted-agents-production/README.md).

## 8. Limpieza

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Añade `--force` porque, de lo contrario, un agente con sesiones activas o recientes no se eliminará. Elimina los archivos locales
`reply.wav` archivos. Si `azd` has creado un proyecto dedicado para ti, `azd down` elimina el **recurso
completo**: nunca lo ejecutes en un proyecto que compartas.

## Solución de problemas

| Síntoma | Causa | Solución |
|---|---|---|
| `azd ai agent invoke` indica que no puede iniciar una conversación de voz | Los agentes de voz no son agentes de texto | Usa `voice_client.py` o el área de pruebas |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Falta la variable | Establécela con el punto de conexión del proyecto (con `/api/projects/<project>`) |
| `Could not get an access token` | No has iniciado sesión | Ejecuta `az login` |
| `403` o aparece un error de permisos al conectar | Falta el rol | Solicita **Foundry User** en el proyecto |
| El modelo o la voz se rechazan al implementarlos | No está disponible en tu región | Elige otro modelo o voz en la página **Modelos** del portal, o elige otra región |
| `needs 24 kHz, 16-bit, mono PCM` | Formato WAV incorrecto | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| El agente termina sin audio | Se quitó la modalidad de salida de audio | Mantén `outputModalities` como valor predeterminado o incluye `audio` |
| No hay transcripción de lo que dijiste | Transcripción deshabilitada | Establece `audio.input.transcription.model` en `azure-speech` |
| El agente sigue respondiéndose a sí mismo | Los altavoces captan el sonido del micrófono | Usa auriculares |
| `Timed out waiting for the agent` | Herramienta lenta o falta de capacidad | Aumenta `--timeout`, comprueba la herramienta |

## Qué se ha validado

Verificado en directo con `azure-ai-projects` 2.11.0 y el modelo administrado `gpt-realtime-2.1` (no se necesitó implementar
ningún modelo propio):

- **`azd ai agent init`** con `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  se generó la estructura del manifiesto que se usa aquí; el nivel superior (`modelType: managed`, `model.id`es `voice`). Escribe
  el punto de conexión real de tu proyecto en el archivo generado `azure.yaml`, así que no incluyas ese archivo en el repositorio.
- **`azd deploy`** aceptó el manifiesto y llegó a «Implementing voice agent», pero en la máquina de prueba
  falló tres veces con `AzureDeveloperCLICredential: exit status 1`: una solicitud de `az` token lenta superó
  el breve tiempo de espera de inicio de sesión de azd. En su lugar, creamos la misma versión del agente con el SDK de Python,
  (`agents.create_version` con el mismo modelo, las mismas instrucciones, el mismo saludo y la misma herramienta). Si aparece este error,
  inicia el proceso con `az account get-access-token`, y vuelve a intentarlo. Este curso no confirmó una implementación correcta con azd.
- **`--text "What should I do on day two?"`**: el saludo llegó como audio (en unos 9 s), el agente llamó a
  `get_onboarding_checklist` con `{"day": 2}`, leyó los tres elementos y transmitió unos 14 s de audio
  con una transcripción. El tiempo hasta el primer audio fue de 0,78 s, incluida la llamada a la herramienta. Unos 120 eventos, principalmente
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` y `response.output_item.added`. El servicio indicó unos
  0,013 USD por el turno (como estimación).
- **`--wav`** con un archivo mono de 24 kHz transmitido en tiempo real: el agente respondió y llamó a la herramienta
  (el primer audio llegó en 1,5 s), pero el cliente imprimió `Heard: (nothing)`, por lo que no se obtuvo ninguna transcripción de entrada en
  esa ejecución. No des por confirmada la transcripción de tu propio discurso.
- Limpieza: se eliminó el agente con force y, al hacer una lista después, no quedaba ninguno.

## Fuentes

- [Inicio rápido: crear un agente de indicaciones basado en voz](https://learn.microsoft.com/azure/foundry/agents/quickstarts/prompt-voice-agent)
- [Configurar un agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent)
- [Agentes en Microsoft Foundry (agentes de voz, disponibilidad general y funciones en versión preliminar)](https://learn.microsoft.com/azure/foundry/agents/overview)
- [Implementar un agente de voz hospedado](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli)
- [Precios de los agentes basados en voz](https://learn.microsoft.com/azure/foundry/agents/concepts/voice-agent-pricing)
- [Regiones y límites admitidos](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions)
- [Calendario de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)

## Pasos siguientes

- Volver a [Lección 2: crear agentes](../lesson-2-agent-development/README.md).
- A continuación, [Lección 12: supervisar agentes en producción](../lesson-12-production-monitoring/README.md). Los gráficos de voz
  como la latencia de conexión requieren Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->