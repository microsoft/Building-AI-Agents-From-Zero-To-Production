# Lección 3: Evaluaciones de agentes con Microsoft Foundry

Te damos la bienvenida a la tercera lección del **"Creación de agentes de IA desde cero hasta producción"** curso!

En [la lección 2](../lesson-2-agent-development/README.md) creaste agentes. En esta lección
aprenderás a responder una pregunta mucho más difícil: **¿son realmente buenos??** Poner en producción un agente que
funcione es fácil; saber si enruta correctamente, se basa en tus datos y usa sus
herramientas como es debido es lo que distingue una demostración de un sistema de producción.

En esta lección veremos:

- Por qué es importante evaluar los agentes y en qué se diferencia de las pruebas tradicionales
- La diferencia entre **observabilidad**, **pruebas de humo**, y **evaluaciones**
- El flujo de trabajo multiagente que vamos a medir
- Los evaluadores integrados de **Microsoft Foundry** (relevancia, fundamentación, precisión de las llamadas a herramientas y utilización de los resultados de las herramientas)
- Un recorrido paso a paso por la canalización de evaluación en [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Cómo ejecutarla y leer los resultados

---

## ¿Por qué evaluar agentes?

Una prueba unitaria tradicional comprueba que `add(2, 2) == 4`. Los agentes no funcionan así: la misma
instrucción puede generar distintas formulaciones en cada ejecución, las herramientas pueden invocarse en distinto orden y lo
«correcto» suele ser una cuestión de grado, no un valor booleano. No puedes comprobar cadenas exactas.

En su lugar, evalúas los agentes según **dimensiones de calidad** mediante *evaluadores* (basados en modelos,
también) llamados «LLM como juez», además de comprobaciones deterministas del uso de herramientas. Esto te permite saber cosas como:

- ¿La respuesta abordó realmente la pregunta? (**relevancia**)
- ¿La respuesta está respaldada por los datos recuperados o el agente alucinó? (**fundamentación**)
- ¿El agente llamó a la herramienta correcta con los argumentos adecuados? (**precisión de las llamadas a herramientas**)
- ¿El agente realmente utilizó lo que devolvió la herramienta? (**utilización de los resultados de las herramientas**)

### Tres capas de calidad complementarias

No son técnicas que compitan entre sí: un agente de producción utiliza las tres:

| Capa | Pregunta que responde | Costo | Cuándo se ejecuta | Se trata en |
|-------|--------------------|------|--------------|------------|
| **Observabilidad / y trazas** | *¿Qué hizo el agente, paso a paso??* | La ingesta y retención de telemetría pueden generar cargos | Continuamente en producción, tras la configuración | Esta lección |
| **Pruebas de humo** | *¿Se puede acceder al agente y sigue las instrucciones básicas??* | Una o más llamadas a modelos en vivo | Manualmente después de la implementación en este curso | [Lección 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluaciones** | *¿Qué tan **buenas** son las respuestas??* | Más lentas; el modelo genera cargos por uso | A petición / nocturnas / antes del lanzamiento | Esta lección |

Las pruebas de humo responden «¿se rompió?»; las evaluaciones responden «¿es bueno?». Necesitas ambas.

---

## Requisitos previos

1. Haber completado [la lección 2](../lesson-2-agent-development/README.md) (agentes + almacén vectorial).
2. Un proyecto de **Microsoft Foundry** con el rol **Usuario de Foundry** y una implementación de chat para el juez. Consulta los [requisitos previos para las evaluaciones en la nube](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **La CLI de Azure** con autenticación: `az login`.
4. **Python 3.12+** y el entorno virtual de la lección 2 activado. Desde la raíz del repositorio:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Reutiliza las variables de entorno de la raíz del repositorio `.env`:

   | Variable | Propósito |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | El punto de conexión de tu proyecto de Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Lo leen los agentes para su `FoundryChatClient` **y** el asistente de evaluación. |
   | `FOUNDRY_MODEL` | Implementación del modelo que los **agentes** utilizan (por ejemplo, `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implementación para solicitudes de programación (que, de forma predeterminada, apunta a `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | El almacén vectorial del directorio de empleados creado en la lección 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Implementación del modelo que utilizan **los evaluadores** (que, de forma predeterminada, apunta a `FOUNDRY_MODEL`, y después `gpt-5.1`) |

> Los evaluadores también funcionan con un modelo, así que `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> determina qué implementación realiza la evaluación; no tiene por qué ser el mismo modelo que utilizan tus
> agentes.

---

## El flujo de trabajo que evaluaremos

Para evaluar algo, primero tienes que ejecutarlo. En esta lección se reutiliza el flujo de trabajo **de incorporación de desarrolladores**
multiagente: un coordinador de **triaje** transfiere el control a tres especialistas.

```mermaid
flowchart TD
    User([New developer]) --> Triage[Triage Agent<br/>coordinator]
    Triage -->|org / people questions| Employee[Employee Search Agent<br/>file-search tool]
    Triage -->|training / learning| Learning[Learning Agent<br/>Microsoft Learn MCP]
    Triage -->|coding help| Learning
    Learning -->|hands off with context| Coding[Coding Agent<br/>code generation]
    Employee -. captured responses .-> Evals[(Foundry<br/>Evaluations)]
    Learning -. captured responses .-> Evals
    Coding -. captured responses .-> Evals
    Triage -. captured responses .-> Evals
```

El flujo de trabajo se crea con la orquestación de **transferencia de control** de Microsoft Agent Framework. La
idea clave para la evaluación es que **cada turno de agente se conserva en el servidor** y se identifica mediante un
`response_id`. Esos son los identificadores que proporcionamos al servicio de evaluación.

---

## La canalización de evaluación, paso a paso

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementa una canalización de seis pasos. Esto es lo que hace cada paso
y por qué.

### Paso 1: Ejecutar el flujo de trabajo y hacer un seguimiento de los identificadores de respuesta

El ejemplo pasa `store=True` en las opciones predeterminadas de cada agente y ejecuta `workflow.run(query, stream=True)`. Para cada agente, registra cada `AgentResponseUpdate.response_id`distinto. Un identificador de respuesta identifica una respuesta de modelo almacenada, no una conversación completa. Las respuestas conservadas son el material sin procesar
para la evaluación: estás calificando respuestas *reales,* con la forma de las de producción, no respuestas
regeneradas.

### Paso 2: Resumir lo que se capturó

Un resumen rápido muestra cuántas respuestas produjo cada agente, para que puedas confirmar que el flujo de trabajo
ejercitó realmente los agentes que quieres calificar.

### Paso 3: Obtener las respuestas finales

Se recupera la última `response_id` de cada agente mediante el
cliente (`project_client.get_openai_client().responses.retrieve(...)`) compatible con OpenAI del proyecto, para que puedas previsualizar el
texto que se evaluará.

### Paso 4: Crear la evaluación

Se crea una evaluación con cuatro evaluadores **integrados de Foundry**:

| Evaluador | `evaluator_name` | Qué mide |
|-----------|------------------|------------------|
| Relevancia | `builtin.relevance` | ¿La respuesta atiende la solicitud del usuario? |
| Fundamentación | `builtin.groundedness` | ¿La respuesta está respaldada por los datos de herramientas/recuperados, (en lugar de ser alucinada?)? |
| Precisión de las llamadas a herramientas | `builtin.tool_call_accuracy` | ¿Se llamaron las herramientas correctas con los argumentos adecuados? |
| Utilización de los resultados de las herramientas | `builtin.tool_output_utilization` | ¿El agente realmente utilizó los resultados de las herramientas en su respuesta? |

Cada evaluador se inicializa con la implementación indicada por `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **¿Por qué estos cuatro??** La relevancia y la fundamentación miden la *calidad de la respuesta;*; los dos evaluadores de herramientas
> miden el *comportamiento agéntico* —la parte que las métricas tradicionales de PNL pasan totalmente por alto—. En un sistema
> multiagente que utiliza herramientas, las métricas de herramientas suelen ser donde se ocultan las regresiones reales.

### Paso 5: Ejecutar la evaluación

Las `response_id`capturadas se pasan a `evals.runs.create(...)` como origen de datos. El
servicio vuelve a procesar cada respuesta almacenada con todos los evaluadores.

### Paso 6: Supervisar y leer los resultados

Al finalizar, el ejemplo muestra el recuento de resultados y un
**`report_url`** —un enlace directo al portal de Foundry donde puedes inspeccionar las puntuaciones por métrica,
recuentos de/aprobaciones y fallos, y las respuestas evaluadas individuales. Una ejecución fallida o cancelada genera un error. El ejemplo deja de consultar el estado después de 15 minutos; esto **no** cancela la ejecución en la nube. Usa el identificador que muestra para consultarla en el portal.

---

## Ejecutarlo

```bash
python lesson-3-agent-evals/agent-evals.py
```

De forma predeterminada, evalúa la primera consulta de ejemplo
(`"I'm new here! Has anyone worked at Microsoft here?"`). Se incluyen otras dos consultas de ejemplo para aprender y programar
en `run_evaluation_workflow()` ; cambia la `query` variable para probar escenarios de enrutamiento
que ejerciten más agentes en una sola ejecución.

Flujo esperado en la consola:

```
Step 1: Running Developer Onboarding Workflow
Step 2: Response Data Summary
Step 3: Fetching Agent Responses
Step 4: Creating Evaluation
Step 5: Running Evaluation
Step 6: Monitoring Evaluation
  Status: running ...
  Evaluation completed successfully
  Report URL: https://...   <-- open this in the Foundry portal
```

---

## Observabilidad y trazas

Las evaluaciones te dicen *qué tan buenas* fueron las respuestas; la **observabilidad** te dice *qué ocurrió*
para producirlas. El script de evaluación usa identificadores de respuesta almacenados y no habilita el seguimiento ni necesita un recurso de Application Insights. Para habilitarlo, conecta Application Insights al proyecto, instala el exportador opcional en tu entorno virtual y actívalo una vez en `create_agents`, justo después de crear `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Usa el seguimiento para investigar una puntuación baja: por ejemplo, ¿el agente de empleados llamó a la búsqueda de archivos? No registres contenido confidencial si trabajas con datos reales de empleados. La ingesta y retención de telemetría pueden generar cargos.

---

## De «se ejecuta» a «es bueno»: cómo usarlo en la práctica

- **Control previo al lanzamiento.** Ejecuta evaluaciones con un conjunto fijo de consultas representativas antes de
  promover una nueva instrucción o un nuevo modelo. Compara las puntuaciones con la versión anterior: considera cualquier descenso una
  regresión.
- **Señal de calidad nocturna.** Programa la evaluación para detectar desviaciones causadas por cambios en los datos o las
  dependencias.
- **Combinar con pruebas de humo.** Ejecuta la [prueba de humo de la lección 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  contra un punto de conexión implementado. Usa las evaluaciones según un programa o antes del lanzamiento para una comprobación de calidad más profunda; en este curso, ninguna de las dos comprobaciones en vivo se ejecuta automáticamente con cada combinación de cambios.

---

## Nota sobre compatibilidad del SDK

El ejemplo usa el cliente OpenAI del ámbito del proyecto y el [contrato de evaluación de respuestas almacenadas](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Al seguir el tutorial, conserva las dependencias fijadas del curso. Si una métrica específica de herramientas no tiene puntuación, comprueba si esa respuesta realmente incluía una llamada a una herramienta o su resultado; una respuesta que solo transfiere el control no es una respuesta completa.

La biblioteca cliente de OpenAI puede emitir una advertencia de obsolescencia sobre la API Evals de OpenAI. Este ejemplo llama al **punto de conexión de tu proyecto de Foundry,**, no `api.openai.com`; usa la guía de Microsoft Foundry anterior para conocer el contrato del servicio de Azure.

---

## Próximos pasos

La evaluación no termina con el lanzamiento. [La lección 12](../lesson-12-production-monitoring/README.md) califica el tráfico en vivo con evaluación continua; [la lección 9](../lesson-9-agent-optimizer/README.md) usa un conjunto de datos de evaluación para mejorar un agente automáticamente en (versión preliminar,)y [la lección 13](../lesson-13-agent-cicd/README.md) convierte las evaluaciones y las pruebas de humo en controles para las solicitudes de incorporación de cambios.

---

## Recursos

- [Evaluar modelos y aplicaciones de IA generativa (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Evaluadores integrados para IA generativa](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilidad en Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orquestación de transferencia de control entre agentes](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Introducción a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de instrucciones en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar el arnés de Microsoft Copilot con agentes de instrucciones (versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del arnés de Microsoft Copilot y resiliencia de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes impulsados por el arnés de Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Información general sobre el seguimiento de agentes y consideraciones de costos](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->