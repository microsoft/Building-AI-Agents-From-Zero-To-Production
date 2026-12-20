# Lección 10: Ejecutar agentes según un horario o un evento con rutinas (vista previa)

> **Vista previa.** Las rutinas y la extensión `azd ai routine` están en vista previa y pueden cambiar. Esta lección se contrastó con Microsoft Learn y el servicio activo el 10 de diciembre de 2026 (`azure.ai.routines` 1.0.0, `azure-ai-projects` 2.11.0).

Hasta ahora, iniciabas tú cada ejecución del agente. Una **rutina** indica a Microsoft Foundry que invoque un agente por ti cuando se active un desencadenador: a una hora determinada, según una programación cron o cuando llegue un evento. En esta lección, crearás un pequeño agente de «resumen de la reunión diaria», lo ejecutarás mediante una rutina de una sola vez y otra rutina cron, inspeccionarás las ejecuciones y lo eliminarás todo.

## Qué se ha validado

| Parte | Estado |
|------|--------|
| Pruebas sin conexión (`tests/test_routines.py`): esquema YAML, intervalo mínimo de cron, lógica auxiliar, comandos del README y ningún identificador | Correcto en local; CI las ejecuta en cada solicitud de incorporación de cambios |
| Creación del agente y las rutinas con el SDK de Python; una rutina de una sola vez y una `*/5` rutina cron se activaron y finalizaron; `enable`, `disable`, `dispatch`, `list`, `delete` | Ejecución en vivo el 10 de diciembre de 2026 |
| `azd ai routine create --file`, `show`, `delete` | Ejecución en vivo. `list` devolvió «No routines found» aunque existían rutinas; usa el SDK `list` (consulta [Solución de problemas](#troubleshooting)) |
| Lectura de la respuesta del agente para una ejecución de rutina | **No verificado.** El registro de ejecución proporciona un `response_id`, pero al intentar obtenerlo desde la API Responses, nuestra prueba devolvió un error 404 |
| Desencadenadores de eventos (`github_issue`, Teams `custom`) | **No ejecutado.** Necesitan una conexión de GitHub o Teams; solo se describen según la documentación de Learn |
| `azd ai routine update`, y `create` con `--trigger/--at/--time-zone` indicadores | **No ejecutado en vivo** |

## Objetivos de aprendizaje

- Explicar qué es una rutina y qué no es.
- Elegir un desencadenador (de una sola vez, periódico o de evento) y respetar sus límites.
- Escribir una rutina en un archivo YAML o crearla desde la línea de comandos o Python.
- Leer el historial de ejecuciones, pausar una rutina y **eliminarla** para que deje de consumir tokens.

## Requisitos previos

- Lecciones 1 y 2 (un agente de indicaciones) y, para el caso hospedado, [Lección 4](../lesson-4-agentdeployment/README.md) y [Lección 5](../lesson-5-hosted-agents-production/README.md).
- Un proyecto de Microsoft Foundry con una `gpt-5.1` implementación en una [región admitida](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines) (no UK West, Switzerland West, Japan West, UAE North ni Norway East).
- El rol **Usuario de Foundry** o superior (o superior) en el proyecto.
- Python 3.12+, la CLI de Azure (`az login`) y la CLI para desarrolladores de Azure (`azd`) con la extensión de rutinas: `azd ext install azure.ai.routines`.

> **Coste.** Una rutina sigue activándose y cada activación ejecuta el modelo hasta que la elimines. Elimina todas las rutinas que crees. La sección [Limpieza](#clean-up) debe estar presente desde el principio, no al final.

## 1. Qué es una rutina

Una rutina es una regla almacenada: **un desencadenador** más **una acción**. Cuando se activa el desencadenador, Foundry llama a tu agente con la entrada que guardaste. Una rutina no es:

| No es | Motivo |
|-----------|-----|
| Una llamada [A2A](../lesson-7-multi-agent-a2a/README.md) a | A2A es un agente que llama a otro mientras esperas. Una rutina no tiene quien la invoque: la plataforma hace esa función más adelante. |
| Un trabajo de CI o un cron en tu máquina | Se ejecuta en Foundry, con la identidad del agente, incluso cuando tu portátil está apagado. |
| El propio bucle del agente hospedado | Un agente hospedado ejecuta tu código cuando se le llama. Una rutina decide *cuándo* llamarlo. En cambio, la herramienta de recordatorios exclusiva para agentes hospedados permite que un agente se programe a sí mismo. |

### Desencadenadores

| Desencadenador `type` | Se activa | Límites |
|----------------|-------|--------|
| `schedule` | Con una expresión cron de 5 campos | Al menos 5 minutos entre ejecuciones (el servicio rechaza `*/2 * * * *`); `time_zone` obligatorio (Nombre IANA o Windows) |
| `timer` | Una vez, en una hora ISO 8601 con desfase UTC | Una sola vez; no se repite |
| `github_issue` | Cuando se abre o se cierra una incidencia | Necesita una conexión de GitHub, un propietario, un repositorio y `issue_event` |
| `custom` (Teams) | Al llegar un mensaje nuevo al canal | Necesita una conexión de Teams y los detalles del canal |

### Acción, entrada e identidad

- La acción es `invoke_agent_responses_api` (el protocolo Responses) o `invoke_agent_invocations_api`. Especifica el destino usando exactamente uno de `agent_name` o `agent_endpoint_id`. Los agentes de indicaciones y hospedados funcionan; los agentes de flujo de trabajo no.
- `input` es lo que recibe el agente. En los desencadenadores de eventos, la carga del evento la sustituye.
- De forma predeterminada, la rutina se ejecuta con la **identidad del agente**. `authorization.identity: creator` la ejecuta como tú, pero solo puedes configurarlo al crear la rutina.
- Los envíos fallidos se reintentan (hasta 5 veces). Una ejecución se marca como completada cuando el punto de conexión del agente acepta la llamada con un estado 2xx, no cuando el agente termina su trabajo.

### ¿Archivo YAML o línea de comandos?

| Usa | Cuándo |
|-----|------|
| Un archivo YAML (`--file`o `manage_routines.py create FILE`) | Revisable, repetible y apto para el control de código fuente |
| Indicadores (`azd ai routine create --trigger ...`) | Un experimento rápido |

**Los nombres de los campos varían según la herramienta.** Los archivos de [`routines/`](../../../lesson-10-routines/routines) usan los nombres camelCase `azd` requiere (`cronExpression`, `timeZone`, `agentName`). `azd` rechazado snake_case en `--file` en nuestra prueba. La API REST y el SDK de Python usan snake_case (`cron_expression`), por lo que `manage_routines.py` hace la conversión por ti.

## 2. Crear el agente de destino

El agente de ejemplo solo contiene instrucciones: convierte unas pocas notas en un resumen de la reunión diaria de tres viñetas. Configura el punto de conexión y, a continuación, créalo.

```powershell
cd lesson-10-routines
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r ..\requirements.txt
az login
$env:FOUNDRY_PROJECT_ENDPOINT = "https://<account>.services.ai.azure.com/api/projects/<project>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:AGENT_NAME = "standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

```bash
cd lesson-10-routines
python -m venv .venv && source .venv/bin/activate
pip install -r ../requirements.txt
az login
export FOUNDRY_PROJECT_ENDPOINT="https://<account>.services.ai.azure.com/api/projects/<project>"
export FOUNDRY_MODEL="gpt-5.1"
export AGENT_NAME="standup-digest"
python standup_agent.py create
python standup_agent.py ask
```

## 3. Previsualizar una rutina sin enviarla

`--dry-run` valida el archivo (el intervalo mínimo de cron, la zona horaria, un desencadenador y un campo de agente) e imprime el cuerpo del SDK. No se crea nada.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday --dry-run
```

## 4. Ejecutarla una vez, dentro de cinco minutos

`--run-in-minutes` sustituye la fecha de marcador de posición del archivo por «ahora más N minutos» en UTC.

```powershell
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

```bash
python manage_routines.py create routines/one-time-digest.yaml --name standup-once --run-in-minutes 5
python manage_routines.py show standup-once
python manage_routines.py runs standup-once
```

Justo después de crearla, `runs` ya muestra una ejecución, `Running` en la fase `queued`. Vuelve a ejecutarla cuando haya pasado la hora: pasa a estar `Finished` / `completed`, con `attempt_source` `timer_delivery`, un `response_id` y un `task_id`. En nuestra prueba, la ejecución terminó aproximadamente un segundo después de la hora de activación.

Activa una rutina a petición con `dispatch`; la entrada se aplica únicamente a esta ejecución:

```powershell
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

```bash
python manage_routines.py dispatch standup-once --input "Yesterday: tests. Today: docs. Blockers: none."
```

## 5. Ejecutarla según una programación y, después, pausarla

Crea la rutina de días laborables, muéstrala en una lista y, a continuación, desactívala y vuelve a activarla. Una rutina desactivada nunca se activa.

```powershell
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

```bash
python manage_routines.py create routines/weekday-digest.yaml --name standup-weekday
python manage_routines.py list
python manage_routines.py disable standup-weekday
python manage_routines.py enable standup-weekday
```

Los dos archivos `*.disabled.yaml` muestran rutinas creadas con `enabled: false`: un resumen del viernes y otra que usa `authorization.identity: creator`. Créala desactivada, léela con `show`, y actívala solo cuando lo decidas.

## 6. Lo mismo con `azd`

`azd` lee los mismos archivos. Los comandos necesitan un punto de conexión del proyecto (`-p`, o `azd ai project set`) y una sesión con la sesión iniciada `az` . En una máquina lenta, la primera llamada puede fallar con un error de inicio de sesión hasta que se almacene en caché el token de la CLI de Azure; ejecuta `az account get-access-token` una vez y vuelve a intentarlo.

```powershell
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

```bash
azd ai routine create standup-azd --file routines/friday-wrap-up.disabled.yaml
azd ai routine show standup-azd -o json
azd ai routine enable standup-azd
azd ai routine disable standup-azd
azd ai routine run list standup-azd --top 5
azd ai routine dispatch standup-azd --input "Yesterday: demo. Today: retro. Blockers: none."
```

Los indicadores sirven para experimentos rápidos, por ejemplo `azd ai routine create NAME --trigger recurring --cron "0 9 * * 1-5" --time-zone UTC --action agent-response --agent-name standup-digest --enabled=false`. El tipo de desencadenador, el tipo de acción y la identidad de envío solo se pueden configurar al crearla; `update` cambia el resto. Ejecuta `azd ai routine create --help` para ver la lista completa.

## Limpieza

Elimina **primero las rutinas y luego el agente**. Si dejas una rutina, seguirá activándose para un agente que ya no existe o seguirá consumiendo tokens si aún existe. Los nombres que nunca se crearon simplemente indican «not found».

```powershell
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

```bash
python manage_routines.py delete standup-once
python manage_routines.py delete standup-weekday
azd ai routine delete standup-azd --force --no-prompt
python manage_routines.py list
python standup_agent.py delete
```

`list` debería mostrar que no tienes nada antes de que elimines el agente.

## Probar las partes sin conexión

Desde la raíz del repositorio: `python -m unittest discover -v -s tests -p test_routines.py`. No necesita acceso a Azure.

## Solución de problemas

| Síntoma | Causa y solución |
|---------|---------------|
| `must not run more frequently than once every 5 minutes` | Intervalo cron inferior a 5 minutos. Usa `*/5` o un intervalo más largo. |
| `routine property "...cron_expression" is not supported; use "cronExpression"` | Has proporcionado al comando `azd` de creación un archivo snake_case . Usa camelCase o créalo con `manage_routines.py`. |
| `azd` falla con `AzureDeveloperCLICredential: exit status 1` | Obtención lenta del `az` token. Ejecuta `az account get-access-token` una vez y vuelve a intentarlo. |
| `azd ai routine list` indica «No routines found» | Se observó en la versión 1.0.0 mientras el servicio tenía rutinas. Usa `python manage_routines.py list`. |
| Una rutina de una sola vez nunca se activa | `at` está en el pasado, no tiene desfase UTC o la rutina está desactivada. |
| 404 al obtener la `response_id` | de una ejecución `runs` Se observó en nuestra prueba; lee en su lugar el registro de ejecución desde |
| Error de permisos | Necesitas el rol Usuario de Foundry o uno superior en el proyecto. |

## Pasos siguientes

- Supervisa las ejecuciones, los costes y los errores de las rutinas en [Lección 12: supervisión en producción](../lesson-12-production-monitoring/README.md).
- Compara con las llamadas entre agentes en [Lección 7: A2A](../lesson-7-multi-agent-a2a/README.md).

## Fuentes

- [Ejecutar agentes con rutinas (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/use-routines)
- [Herramienta de recordatorios para agentes hospedados (Microsoft Learn)](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/reminder-tool)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->