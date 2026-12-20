# Lección 12: Supervisar agentes en producción (trazado, KQL, evaluación continua)

> **Estado:** verificado el 10 de diciembre de 2026. El trazado del lado del servidor está disponible con carácter general; el trazado del lado del cliente
> el trazado, la evaluación continua y las alertas de evaluación están en **(versión preliminar)**. Los pasos ejecutados
> en un proyecto activo de Microsoft Foundry se indican en **Qué se valida**.

[Lección 3](../lesson-3-agent-evals/README.md) te enseñó a evaluar un agente antes del lanzamiento e
introdujo la observabilidad. Esta lección trata sobre lo que ocurre **después del lanzamiento**: descubres qué
experimentan los usuarios reales, con qué rapidez y a qué costo, y si la calidad disminuye, sin tener que leer los registros manualmente.

## Qué aprenderás

- Conectar un recurso de **Application Insights** basado en el área de trabajo a un proyecto de Foundry para que cada ejecución del agente genere trazas.
- Agregar el **trazado del lado del cliente** (en versión preliminar) para que tu propio código y la ejecución del agente compartan un mismo identificador de traza.
- Consultar los datos de telemetría con **KQL**: para ver ejecuciones recientes, percentiles de latencia, tasa de errores, uso de tokens y costo.
- Adjuntar una **regla de evaluación continua** (en versión preliminar) para que se evalúe automáticamente una muestra de las respuestas reales y, después, consultar las puntuaciones.
- Saber qué `azd ai agent monitor` hace (solo agentes hospedados) y dónde encajan las alertas.

## Requisitos previos

- Lecciones 1-3 completadas; un proyecto de Microsoft Foundry con una `gpt-5.1` implementación; `az login` completada.
- Python 3.12 o posterior y `pip install -r requirements.txt` en la raíz del repositorio, además de
  `pip install -r lesson-12-production-monitoring/requirements.txt`.
- Permisos para crear un recurso de Application Insights y un área de trabajo de Log Analytics, **Log Analytics Reader**
  en ambos para ejecutar consultas, y **Foundry User** para la identidad administrada del proyecto (necesario para las reglas de evaluación).
- `cp lesson-12-production-monitoring/.env.example lesson-12-production-monitoring/.env` y completar los marcadores de posición.

## 1. Conectar Application Insights al proyecto

Crea un área de trabajo de Log Analytics y un recurso de Application Insights basado en el área de trabajo; después, conéctalo:
en el portal de Foundry, elige **Operate > Admin** (o **Build > Agents > Traces**) y **Connect** un recurso de
Application Insights. A partir de entonces, las trazas del lado del servidor de los agentes de indicaciones y hospedados fluyen automáticamente;
no tienes que agregar código.

El portal hace esto con un solo clic. Para automatizarlo mediante scripts, crea los recursos con `az`y después agrega una conexión de proyecto
de categoría `AppInsights` (la conexión es un elemento secundario del proyecto en ARM):

```powershell
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

```bash
az monitor log-analytics workspace create -g <rg> -n <workspace>
az monitor app-insights component create -g <rg> -a <app-insights> -l <region> --workspace <workspace-id> --kind web
az monitor app-insights component show -g <rg> -a <app-insights> --query connectionString -o tsv
```

Incluye la cadena de conexión en `.env` como `APPLICATIONINSIGHTS_CONNECTION_STRING` y el identificador ARM del componente como
`APPINSIGHTS_RESOURCE_ID`. Al crear el recurso de App Insights también se crea una regla de alerta de *Failure Anomalies* detector inteligente
en el grupo de recursos; acuérdate de incluirla en [Limpieza](#clean-up).

## 2. Crear el agente y emitir trazas

```powershell
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

```bash
python lesson-12-production-monitoring/demo_agent.py create
python lesson-12-production-monitoring/enable_tracing.py
```

`enable_tracing.py` (el trazado del lado del cliente, **en versión preliminar**) configura el exportador de Azure Monitor, formula tres
preguntas mediante el punto de conexión Responses del proyecto e imprime un **identificador de traza**. Las solicitudes deben pasar por el
punto de conexión del proyecto con un `agent_reference`, de lo contrario, la evaluación continua no podrá verlas.
Las indicaciones y las respuestas **no** se registran a menos que pases `--record-content`; úsalo solo durante el desarrollo.
`--entra-auth` exporta con tu identidad de Entra en lugar de usar la clave de la cadena de conexión (no verificado en directo).

Los datos de telemetría tardan unos minutos en aparecer en Application Insights. Espera una vez y, después, ejecuta la consulta. Justo después de
conectar Application Insights, el servicio puede tardar varios minutos en empezar a enrutar los intervalos del lado del servidor:
en la comprobación en directo, las tres primeras ejecuciones enviadas justo después de la conexión solo generaron intervalos del lado del cliente, y
las ejecuciones enviadas más tarde generaron ambos tipos. Si faltan los intervalos del lado del servidor, envía más preguntas tras esperar un poco.

## 3. Consultar los datos de telemetría con KQL

```powershell
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

```bash
python lesson-12-production-monitoring/query_traces.py runs --limit 10
python lesson-12-production-monitoring/query_traces.py trace <trace-id>
python lesson-12-production-monitoring/query_traces.py latency --hours 24
python lesson-12-production-monitoring/query_traces.py errors --hours 24
python lesson-12-production-monitoring/query_traces.py tokens --hours 168 --input-price 1.25 --output-price 10
python lesson-12-production-monitoring/query_traces.py volume --hours 168
```

Los precios anteriores son marcadores de posición; usa las cifras actuales de la página de precios de Foundry.
Los intervalos del agente se almacenan en la tabla `dependencies` . Estos son los campos que usan las consultas, todos observados en una ejecución en directo:

| Campo de `customDimensions` | Significado |
|---|---|
| `gen_ai.operation.name` | `invoke_agent`, `chat`, `execute_tool`, `create_conversation` |
| `gen_ai.agent.name`, `gen_ai.agent.version` | Qué agente y versión generaron el intervalo |
| `gen_ai.request.model`, `gen_ai.response.model` | Modelo solicitado y modelo que respondió (la respuesta incluye un sufijo de fecha) |
| `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens` | Tokens por llamada al modelo, en los `chat` intervalos |
| `gen_ai.conversation.id`, `gen_ai.response.id` | Vincula una traza con una conversación o una respuesta |

Dos cosas que suelen sorprender:

- **Cada ejecución aparece dos veces.** El servicio emite `invoke_agent <name>:<version>` y, cuando se usa el trazado del lado del cliente,
  tu proceso emite `invoke_agent <name>`. El intervalo del servicio tiene `gen_ai.agent.version`; las consultas de ejecuciones, volumen y
  errores conservan solo ese intervalo para contar cada ejecución una sola vez.
- **Los nombres de los modelos llevan un sufijo de fecha** (por ejemplo `gpt-5.1-2025-11-13`), así que agrupa por modelo, no por nombre de implementación.

Observado en la ejecución en directo (3 preguntas): `chat` p50 de aproximadamente 1,7 s, servicio `invoke_agent` p50 de aproximadamente 2,5 s, y
266 tokens de entrada y 505 de salida. La consulta de errores no devolvió filas porque no hubo errores. Las consultas de
errores de llamadas a herramientas (`execute_tool`) se escriben de la misma manera, pero **no se verificaron en directo**: el agente de demostración no tiene herramientas.

## 4. Evaluar el tráfico real con la evaluación continua (en versión preliminar)

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py evaluators
python lesson-12-production-monitoring/create_evaluation_rule.py continuous --sampling-rate 100 --max-hourly-runs 20
python lesson-12-production-monitoring/enable_tracing.py
python lesson-12-production-monitoring/create_evaluation_rule.py list
python lesson-12-production-monitoring/create_evaluation_rule.py results continuous --limit 5
python lesson-12-production-monitoring/create_evaluation_rule.py pause continuous
python lesson-12-production-monitoring/create_evaluation_rule.py resume continuous
```

La regla se activa con `responseCompleted`, muestrea un porcentaje de las respuestas (`--sampling-rate`) y limita el costo con
`--max-hourly-runs` (el valor predeterminado del servicio es de 100 ejecuciones por hora). Cada respuesta muestreada se convierte en una ejecución de evaluación
puntuada por los evaluadores (de forma predeterminada: relevancia, cumplimiento de tareas y violencia). En el tráfico real, usa una tasa de muestreo baja. Una
variante `scheduled` puntúa las trazas recientes mediante un temporizador; es una función (`--interval-hours`, `--max-traces`) en versión preliminar
**y** no se verificó en directo **.**.

Resultado en directo: tres respuestas generaron tres ejecuciones completadas. La solicitud fuera de tema que el agente
rechazó correctamente obtuvo 1,0 en relevancia y no alcanzó ese umbral. Esto recuerda que hay que leer los fallos antes de
actuar en función de ellos: una negativa puede ser la respuesta correcta.

**¿Qué API??** El curso usa `openai_client.evals.create` más `project_client.evaluation_rules.create_or_update`
porque eso es lo que documenta actualmente la página de Learn sobre evaluación continua. El SDK de OpenAI muestra un
`DeprecationWarning` que indica que la API Evals está en desuso, y Learn no la menciona. Vuelve a consultar la página
antes de basarte en esto; esta lección no supone cuál es su reemplazo.

## 5. Supervisar registros en directo con `azd ai agent monitor`

Para un agente **hospedado** de las (lecciones 4, 5 y 8,) puedes transmitir los registros del contenedor:

```powershell
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

```bash
azd ai agent monitor --follow --tail 100 --type console
azd ai agent monitor --session-id <session-id> --utc --raw
```

No funciona con el agente de indicaciones de esta lección. Las marcas se comprobaron con `azd ai agent monitor
--help` (azd agents 1.3.1) pero el comando **no se verificó en directo**.

## 6. Alertas y panel (qué hacer a continuación)

No se verificó en directo, salvo que la creación de Application Insights también crea una regla de alerta de *Failure Anomalies* .
La pestaña **Build > Agents > Monitor** de Foundry muestra evaluaciones recurrentes, pruebas de equipo rojo programadas (en versión preliminar)
y alertas de evaluación (en versión preliminar). Las reglas de alertas de Azure Monitor sobre tus propias consultas de KQL, (por ejemplo, una tasa de errores superior a
un umbral,) son el siguiente paso; créalas a partir de las consultas de `kql_queries.py`.

## Qué se valida

Validado el 10 de diciembre de 2026 con azd agents 1.3.1, azure-ai-projects 2.11.0,
azure-monitor-opentelemetry 1.8.12, azure-monitor-query 2.0.0 y openai 3.63.0, en un proyecto activo:
creación de los recursos y de la conexión del proyecto, `demo_agent.py create`, `enable_tracing.py`,
`query_traces.py` (`runs`, `volume` y `errors` con el filtro final en `gen_ai.agent.version`, comprobado
frente a un recuento sin procesar de ambos tipos de intervalo; `trace`, `latency` y `tokens` en una ejecución anterior),
`create_evaluation_rule.py` (evaluadores, continuous, list, results, pause, resume, delete) y limpieza.
La consulta `errors` no devolvió filas porque no hubo errores, así que la ruta de errores no se probó en directo.
**No verificado en directo::** la regla programada, `--entra-auth`, `--record-content`, `azd ai agent monitor`,
las consultas de errores de llamadas a herramientas, las reglas de alertas y las vistas del portal. Las pruebas sin conexión de
`tests/test_production_monitoring.py` no requieren conexión de red.

## Limpieza

Elimina en este orden. Primero las reglas programadas para que dejen de generar cargos:

```powershell
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

```bash
python lesson-12-production-monitoring/create_evaluation_rule.py delete continuous
python lesson-12-production-monitoring/demo_agent.py delete
az rest --method delete --url "https://management.azure.com<project-resource-id>/connections/<connection-name>?api-version=2025-06-01"
az resource delete --resource-group <rg> --name "Failure Anomalies - <app-insights>" --resource-type microsoft.alertsmanagement/smartDetectorAlertRules
az monitor app-insights component delete -g <rg> -a <app-insights>
az monitor log-analytics workspace delete -g <rg> -n <workspace> --yes --force true
```

## Solución de problemas

| Síntoma | Solución |
|---|---|
| Las consultas no devuelven filas | Espera unos minutos después de la ejecución; confirma el intervalo de tiempo y `MONITORED_AGENT_NAME`. |
| `Failed to invoke the Azure CLI` | La máquina es lenta; establece `AZURE_CLI_TOKEN_TIMEOUT=600`. |
| Las ejecuciones de evaluación terminan con errores | Llama al agente mediante el punto de conexión Responses del proyecto con un `agent_reference`. |
| Se deniega la regla de evaluación | Asigna a la identidad administrada del proyecto el rol **Foundry User** en el recurso de Foundry. |
| Se prohíbe la consulta | Agrega **Log Analytics Reader** (y Privileged Monitoring Data Reader para las tablas protegidas). |
| HTTP 429 de la API de consulta | El asistente reintenta con espera progresiva; reduce el intervalo. |
| Los recuentos parecen duplicados | Estás contando los intervalos del cliente y del servicio; aplica un filtro en `gen_ai.agent.version`. |

## Fuentes

- [Configurar el trazado para agentes de Foundry](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Trazado del lado del cliente (en versión preliminar)](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Evaluación continua y programada (en versión preliminar)](https://learn.microsoft.com/azure/foundry/observability/how-to/continuous-scheduled-evaluation)
- [Panel de supervisión de agentes](https://learn.microsoft.com/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard)

## Pasos siguientes

- Usa estas señales para mejorar el agente en la [Lección 9](../../../lesson-9-agent-optimizer).
- Controla las versiones con evaluaciones y publícalas de forma segura en la [Lección 13](../../../lesson-13-agent-cicd).
- Programa ejecuciones recurrentes o activadas por eventos con [Lección 10: rutinas](../lesson-10-routines/README.md) (en versión preliminar).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->