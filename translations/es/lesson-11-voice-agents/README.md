# Lección 11: Dale voz a tu agente con los agentes de voz de Foundry

> **Estado (verificado con Microsoft Learn el 10 de diciembre de 2026).** Microsoft Foundry **los agentes de voz están
> disponibles con carácter general (disponibilidad general)**. Algunos aspectos relacionados todavía están en **versión preliminar**: agentes de voz GPT-Live
> (`sub_protocol: live`), el `microsoft-realtime-flash-1` modelo, los enlaces SIP, las campañas de telefonía,
> la entrega posterior a la llamada, los subagentes en línea y WebRTC. Esta lección solo usa la ruta de disponibilidad general y marca cada elemento de
> versión preliminar. *Versión preliminar* significa que no hay un acuerdo de nivel de servicio, que las funciones pueden cambiar y que Microsoft no
> recomienda su uso en producción.

> **Qué se ha validado.** Ejecución en directo el 10 de diciembre de 2026 con un proyecto temporal de Foundry:
> `azd ai agent init --kind prompt-voice` (azd 1.40.2, `azure.ai.agents` 1.3.1), creación del
> agente de voz, y `voice_client.py` con `--text` y `--wav` (saludo, llamada a herramienta, transcripción y audio
> de vuelta). **No se ejecutó:** `azd deploy` hasta completarse (consulta la última sección), el cliente de micrófono, la
> ruta del contenedor alojado y el área de pruebas. Las pruebas sin conexión se ejecutan en CI sin una cuenta de Azure.

En la [Lección 2](../lesson-2-agent-development/README.md) creaste agentes de texto. Muchos usuarios reales no
quieren escribir: quieren hablar con las manos libres y escuchar una respuesta en menos de un segundo. Un **agente de voz**
hace exactamente eso. En esta lección crearás uno con un solo `azd` comando, lo implementarás y mantendrás una
conversación con él desde Python **sin micrófono**.

## Lo que aprenderás

- En qué se diferencia un agente de voz de los agentes de texto que creaste antes.
- Las dos formas de ejecutar uno: **administrado** (Foundry aloja todo) o un **contenedor alojado** (tu código
  genera las respuestas).
- Qué hacen la configuración del modelo en tiempo real, la voz, la detección de turnos y la transcripción.
- Cómo se conecta un cliente mediante un WebSocket y el orden de los eventos que aparecen en una conversación.
- Cómo probar con texto escrito o un archivo de audio grabado, y (opcionalmente) con un micrófono.
- Conceptos básicos de latencia, costo, región y seguridad.

## Requisitos previos

1. [Lección 2](../lesson-2-agent-development/README.md) (sabes qué son un agente, las instrucciones y una herramienta).
2. Un proyecto de Microsoft Foundry en una región donde estén disponibles los agentes de voz (consulta
   [las regiones admitidas](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#supported-regions)
   y la página **Modelos** de tu proyecto).
3. El rol **Usuario de Foundry** en el proyecto (te permite crear y llamar a agentes).
4. Sesión iniciada en Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.37.0 o posterior** con la
   `azure.ai.agents` extensión **1.0.0 o posterior** (la lección se ejecutó con azd 1.40.2 y la extensión 1.3.1), y
   **Python 3.12 o posterior**.
5. **Nota sobre el costo.** Los agentes de voz cobran por la entrada y salida del modelo en tiempo real (tokens de audio), el reconocimiento
   de voz para la transcripción y cualquier función telefónica o de avatar que agregues. Una conversación de prueba breve
   cuesta unos centavos; dejar una sesión abierta no. Consulta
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

Un **agente de voz** es un agente de Foundry cuyo entorno de ejecución consiste en una sesión activa de **voz a voz** en lugar de una
solicitud y respuesta. El audio fluye en ambas direcciones a través de una conexión abierta. Foundry ejecuta la
sesión mediante **Voice Live**, el servicio que se encarga del reconocimiento de voz, **la gestión de turnos** (saber
cuándo dejaste de hablar), el modelo y la síntesis de voz.

| | Agente de texto (Lección 2) | Agente de voz |
|---|---|---|
| Entrada y salida | Texto, una solicitud y una respuesta | Audio en streaming en ambas direcciones (el texto también funciona) |
| Conexión | API HTTPS (Responses) | Un WebSocket por conversación |
| Quién decide cuándo termina un turno | Tú (envías un mensaje) | El servicio (detección de turnos) |
| ¿Puede el usuario interrumpir? | No | Sí (interrupción) |
| Probar con `azd ai agent invoke` | Sí | **No.** No es un cliente de voz. Usa el área de pruebas o un cliente de Voice Live, como el de esta lección |
| Modo de interacción | Modificable | **Fijo al crear.** Para cambiarlo, crea otro agente |

Existen dos **arquitecturas** . El servicio elige una según el modelo que selecciones:

| Arquitectura | Flujo | Elígela cuando |
|---|---|---|
| **Voz a voz nativa** (modelo en tiempo real) | entrada de audio, modelo, salida de audio | Quieres la conversación más natural y con la menor latencia. Esta lección la usa |
| **En cascada** | reconocimiento de voz, modelo de texto, síntesis de voz | Necesitas un modelo de texto y control total de la transcripción o de las voces de Azure, y aceptas una mayor latencia |

## 2. ¿Contenedor administrado o alojado?

| Opción | Dónde se ejecuta la lógica | Estado | Úsalo cuando |
|---|---|---|---|
| **Agente de voz administrado** (`kind: prompt-voice`, `modelType: managed`) | Foundry. Sin código ni contenedor, **sin implementar tu propio modelo** | Disponibilidad general | Bastan las instrucciones y las herramientas. **Esta lección** |
| Agente de voz administrado con tu propio modelo (`modelType: self_deployed`) | Foundry, en una implementación que hayas creado | Disponibilidad general | Debes usar tu propia implementación (cuota, cumplimiento normativo, modelo de texto en cascada) |
| **Contenedor de voz alojado** (`conversationEngine: { type: hosted_agent }`) | Tu agente alojado ([Lección 4](../lesson-4-agentdeployment/README.md)) genera el texto de la respuesta; un contenedor de voz agrega el habla | Consulta el artículo de Learn: algunas partes están marcadas como versión preliminar | Tu lógica necesita código personalizado, como un marco de trabajo o acceso a datos privados |

Las dos opciones administradas ofrecen la misma experiencia de cliente. El contenedor alojado agrega dos servicios en uno:
`azure.yaml` (el destino alojado y un contenedor de voz que apunta a él con `conversationEngine`). Esta lección
no lo implementa; empieza por el
[tutorial de Learn](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-voice-agent-cli).

## 3. Configuración que da forma a una conversación

| Configuración | Qué hace | En esta lección |
|---|---|---|
| **Modelo** (`model.id`) | El modelo de voz en tiempo real. Con `modelType: managed`, el **servicio** lo aloja | `gpt-realtime-2.1` |
| **Voz** (`voice`, o `audio.output.voice`) | Cómo suena el agente. Voces estándar de Azure como `en-US-AvaNeural` | `en-US-AvaNeural` |
| **Detección de turnos** (`audio.input.turnDetection`) | Cuándo ha terminado de hablar quien llama. Activada de forma predeterminada. Los tipos incluyen `server_vad` (basada en silencio), `semantic_vad` y los tipos semánticos de Azure | Predeterminado |
| **Transcripción** (`audio.input.transcription`) | Texto de lo que dijo quien llama, para los registros y la visualización. Un *nombre* de modelo, como `azure-speech`, no una implementación | Predeterminado |
| **Saludo** (`greeting`) | Lo que dice el agente cuando comienza una sesión | Una plantilla |
| **Instrucciones** | Las indicaciones de voz son breves: personalidad, entorno («en una llamada»), tono, objetivo y límites | Consulta `azure.yaml` |
| **Herramientas** (`tools`) | Funciones que puede llamar el agente. Tu cliente ejecuta una `function` herramienta y devuelve el resultado | `get_onboarding_checklist` |
| **Formato de audio** | PCM mono de 24 kHz y 16 bits de forma predeterminada | Igual |

Abre `azure.yaml` en esta carpeta. Todo lo anterior que configuras forma un único bloque de servicio, sin código.
Learn enumera todos los campos avanzados
[Configurar un agente de voz](https://learn.microsoft.com/azure/foundry/agents/how-to/configure-voice-agent).

> **Elige el modelo con el calendario de retirada abierto.** Los modelos en tiempo real se retiran según un
> calendario publicado. El 10 de diciembre de 2026, Learn indicaba que `gpt-realtime` (2025-08-28) se retirará el 2 de marzo de 2027 (reemplazo
> `gpt-realtime-2.1`), `gpt-realtime-mini` el 15 de junio de 2027 (reemplazo `gpt-realtime-2.1-mini`) y
> `gpt-live-1` el 10 de septiembre de 2027 (reemplazo `gpt-live-1.1`). La `azd` ayuda sigue mostrando
> `gpt-realtime` como predeterminado, por lo que esta lección lo establece `gpt-realtime-2.1` explícitamente. Consulta el
> [calendario de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
> antes de compilar. La política del curso de `gpt-5.1` para agentes de texto no se aplica a los modelos en tiempo real. Son
> familias de modelos independientes, con sus propias fechas.

## 4. Crear e implementar el agente de voz

`azd ai agent init --kind prompt-voice` crea el manifiesto automáticamente. Este repositorio ya incluye el
resultado con las instrucciones, el saludo y la herramienta de Dev Buddy, así que puedes omitir `init` y usar `azure.yaml` tal como está.
Para ver lo que `init` genera, ejecútalo en una carpeta de prueba vacía:

```powershell
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

```bash
azd ai agent init --kind prompt-voice --agent-name dev-onboarding-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural
```

El comando escribe `kind: prompt-voice`, `modelType: managed`, `model.id` y `voice`. El indicador `--voice`
solo se usa para **agentes de voz** nuevos: para cambiar la voz más adelante, edita `azure.yaml`. Ten en cuenta que `init` en un
proyecto existente también escribe el punto de conexión del proyecto en `azure.yaml`. No confirmes ese archivo con tu
punto de conexión real.

Para implementar el agente de esta lección, copia `azure.yaml` en una carpeta vacía y luego ejecuta `azd ai agent init`
y elige tu proyecto, o indica uno que ya tengas. Los pasos siguientes suponen que estás en una
carpeta cuyo `azure.yaml` define el `dev-onboarding-voice` servicio y un entorno de azd:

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

`azd provision` solo se necesita si el proyecto aún no existe; si reutilizas un proyecto existente,
omite ese paso. En la salida del punto de conexión, busca `endpoints.voice` que termine en `/endpoint/protocols/voice?api-version=v1`.
. Esa es la dirección WebSocket del protocolo de voz.

## 5. Conectarse desde Python sin micrófono

`voice_client.py` abre un WebSocket de Voice Live hacia tu agente usando el SDK de Foundry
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
pregunta grabada como si viniera de un micrófono, pasa un archivo WAV mono de 24 kHz y 16 bits con `--wav question.wav`; el cliente
lo transmite a velocidad en tiempo real, seguido de un segundo de silencio para que la detección de turnos note que dejaste de hablar.

### El flujo de eventos

No hace falta memorizar el protocolo, pero conocer el orden te ayudará a depurar:

| Paso | Evento (del servidor al cliente, salvo que se indique lo contrario) | Significado |
|---|---|---|
| 1 | `session.created`, `session.updated` | La sesión se abrió con la configuración de tu agente |
| 2 | `response.created`, luego `response.output_audio.delta` y `response.output_audio_transcript.*` | Se reproduce el saludo |
| 3 | `conversation.item.create` y `response.create` (del cliente al servidor) | Envías un turno escrito. Con audio, envías `input_audio_buffer.append` en su lugar |
| 4 | `input_audio_buffer.speech_started` / `speech_stopped` | La detección de turnos detectó que empezaste y dejaste de hablar (solo audio) |
| 5 | `conversation.item.input_audio_transcription.completed` | El texto de lo que dijiste |
| 6 | `response.function_call_arguments.done` | El agente quiere usar tu herramienta. Respondes con un elemento `function_call_output` y un `response.create` |
| 7 | `response.output_audio.delta` (varios), `response.output_audio_transcript.done` | La respuesta hablada, en pequeños fragmentos que reproduces a medida que llegan |
| 8 | `response.done` | El turno terminó. `status` es `completed`, o indica el motivo por el que no lo es |

Todo es texto JSON en un único WebSocket; el audio está codificado en base64 dentro de `delta`.
los mismos eventos, por lo que el SDK los expone como objetos tipados.

## 6. Opcional: usar un micrófono

`voice_mic.py` transmite tu micrófono al agente y reproduce la respuesta, con interrupción (cuando hablas,
se descarta el audio en cola). Usa auriculares para que el agente no se escuche a sí mismo.

```powershell
pip install -r requirements-mic.txt
python voice_mic.py
```

```bash
pip install -r requirements-mic.txt
python voice_mic.py
```

> Este paso **es opcional y no se valida** en este curso: la máquina de prueba no tenía hardware de audio. Si
> no funciona correctamente, prueba el mismo agente en el área de pruebas del portal de Foundry (**Compilar > Agentes >** tu agente **> Abrir
> en el área de pruebas**) para distinguir un problema del cliente de uno del agente.

## 7. Latencia, coste, regiones y seguridad

- **Latencia.** Una conversación natural necesita que el primer audio llegue en bastante menos de un segundo. El cliente imprime
  *el tiempo hasta el primer audio*. Las llamadas a herramientas aumentan ese tiempo, así que procura que las herramientas sean rápidas y usa una respuesta provisional (un breve
  «un momento») para las lentas. Una arquitectura en cascada añade un salto por etapa.
- **Coste.** Los cargos dependen de los tokens de audio y de los servicios de voz, así que incluso una sesión larga en silencio
  tiene un coste. Cierra las sesiones que ya no necesites. El `response.done` evento puede incluir un coste estimado que
  el cliente imprime. Tómalo como una estimación, no como una factura.
- **Regiones y modelos.** La disponibilidad depende de la región del proyecto, del modelo, de la voz y de la suscripción.
  Consulta la página **Modelos** del portal, no solo esta lección.
- **Seguridad.** Nunca incluyas claves ni tokens en una página web o una aplicación móvil. El cliente de Python inicia sesión con
  tu identidad de Microsoft Entra ID. Una aplicación de navegador debería obtener una credencial de corta duración de **tu propio
  backend**, , que conserva la identidad y el rol Foundry User. No registres audio completo ni transcripciones: una
  voz puede identificar a una persona, por eso `.gitignore` excluye `*.wav`.
- **Protecciones.** Indica en tus instrucciones que el agente no debe pedir contraseñas ni tokens, tal como hacen las instrucciones de esta
  lección, y añade una política de seguridad del contenido como en [la lección 5](../lesson-5-hosted-agents-production/README.md).

## 8. Limpiar

```powershell
azd ai agent delete dev-onboarding-voice --force
```

```bash
azd ai agent delete dev-onboarding-voice --force
```

Añade `--force` porque, de lo contrario, un agente con sesiones activas o recientes no se eliminará. Elimina los archivos locales
`reply.wav` . Si `azd` creaste un proyecto dedicado para ti, `azd down` elimina el **grupo de recursos completo
;**: nunca lo ejecutes en un proyecto que compartas.

## Solución de problemas

| Síntoma | Causa | Solución |
|---|---|---|
| `azd ai agent invoke` indica que no puede iniciar una conversación de voz | Los agentes de voz no son agentes de texto | Usa `voice_client.py` o el área de pruebas |
| `Setup problem: Set FOUNDRY_PROJECT_ENDPOINT` | Falta la variable | Asígnale el punto de conexión del proyecto (con `/api/projects/<project>`) |
| `Could not get an access token` | No has iniciado sesión | Ejecuta `az login` |
| `403` o aparece un error de permisos al conectarse | Falta el rol | Solicita **Foundry User** en el proyecto |
| El modelo o la voz se rechazan durante la implementación | No está disponible en tu región | Elige otro modelo o voz en la página **Modelos** del portal, o prueba otra región |
| `needs 24 kHz, 16-bit, mono PCM` | Formato WAV incorrecto | `ffmpeg -i input.wav -ar 24000 -ac 1 -sample_fmt s16 question.wav` |
| El agente termina sin audio | Se eliminó la modalidad de salida de audio | Mantén `outputModalities` como predeterminado o incluye `audio` |
| No hay transcripción de lo que dijiste | Transcripción desactivada | Configura `audio.input.transcription.model` en `azure-speech` |
| El agente no deja de responderse a sí mismo | Los altavoces alimentan el micrófono | Usa auriculares |
| `Timed out waiting for the agent` | Herramienta lenta o falta de capacidad | Aumenta `--timeout`, comprueba la herramienta |

## Qué se ha validado

Comprobado en directo con `azure-ai-projects` 2.11.0 y el modelo administrado `gpt-realtime-2.1` (no se necesitó ningún modelo
propio implementado):

- **`azd ai agent init`** con `--kind prompt-voice --model gpt-realtime-2.1 --voice en-US-AvaNeural`
  generó la estructura del manifiesto usada aquí (`modelType: managed`, `model.id`, de nivel superior `voice`). Escribe
  el punto de conexión real de tu proyecto en el archivo generado `azure.yaml`, así que no incluyas ese archivo en el control de versiones.
- **`azd deploy`** aceptó el manifiesto y llegó a «Implementando agente de voz», pero en la máquina de prueba
  falló tres veces con `AzureDeveloperCLICredential: exit status 1`: una solicitud lenta de `az` tokens superó
  el breve tiempo de espera de inicio de sesión de azd. En su lugar, creamos la misma versión del agente con el SDK de Python
  (`agents.create_version` con el mismo modelo, las mismas instrucciones, el mismo saludo y la misma herramienta). Si ves este error,
  calienta primero con `az account get-access-token`y vuelve a intentarlo. Este curso no confirmó que una implementación limpia con azd funcionara.
- **`--text "What should I do on day two?"`**: el saludo llegó como audio (en unos 9 s)el agente llamó a
  `get_onboarding_checklist` con `{"day": 2}`, leyó los tres elementos y transmitió unos 14 s de audio
  con una transcripción. El tiempo hasta el primer audio fue de 0,78 s, incluida la llamada a la herramienta. Unos 120 eventos, principalmente
  `response.output_audio_transcript.delta`, `response.output_audio.delta`,
  `response.function_call_arguments.delta` y `response.output_item.added`. El servicio indicó aproximadamente
  0,013 USD por turno (una estimación).
- **`--wav`** con un archivo mono de 24 kHz transmitido en tiempo real: el agente respondió y llamó a la herramienta
  (el primer audio llegó a los 1,5 s), pero el cliente imprimió `Heard: (nothing)`, así que no llegó ninguna transcripción de entrada en
  esa ejecución. No des por confirmada la transcripción de tu propio habla.
- Limpieza: el agente se eliminó con force y, al hacer una lista después, no quedaba ninguno.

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
- Siguiente: [Lección 12: supervisar agentes en producción](../lesson-12-production-monitoring/README.md). Los
  gráficos de voz, como la latencia de conexión, requieren Application Insights.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->