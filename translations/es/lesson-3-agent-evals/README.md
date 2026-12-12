# Lección 3: Evaluaciones de agentes con Microsoft Foundry

Te damos la bienvenida a la tercera lección del curso **"Creación de agentes de IA desde cero hasta producción"** curso!

En [la lección 2](../lesson-2-agent-development/README.md) creaste agentes. En esta lección
aprenderás a responder una pregunta mucho más difícil: **¿son realmente buenos?** Enviar un agente que
funciona es fácil; saber si enruta correctamente, se basa en tus datos y usa sus
herramientas adecuadamente es lo que distingue una demostración de un sistema de producción.

En esta lección veremos:

- Por qué es importante evaluar los agentes y en qué se diferencia de las pruebas tradicionales
- La diferencia entre **la observabilidad**, **las pruebas de humo**, y las **evaluaciones**
- El flujo de trabajo multiagente que vamos a medir
- Los evaluadores integrados de **Microsoft Foundry** (relevancia, fundamentación, precisión de llamadas a herramientas y utilización de resultados de herramientas)
- Un recorrido paso a paso por el flujo de evaluación en [`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py)
- Cómo ejecutarlo y leer los resultados

---

## ¿Por qué evaluar agentes?

Una prueba unitaria tradicional comprueba que `add(2, 2) == 4`. Los agentes no funcionan así: el mismo
mensaje puede producir una redacción diferente cada vez, las herramientas pueden llamarse en distinto orden y lo
«correcto» suele ser una cuestión de grado, no un valor booleano. No se pueden comprobar cadenas exactas.

En cambio, se evalúa a los agentes según **dimensiones de calidad** mediante *evaluadores* (basados en modelos, también
llamados «LLM como juez») además de comprobaciones deterministas del uso de herramientas. Esto permite saber cosas como:

- ¿La respuesta abordó realmente la pregunta? (**relevancia**)
- ¿La respuesta está respaldada por los datos recuperados o el agente alucinó? (**fundamentación**)
- ¿El agente llamó a la herramienta correcta con los argumentos adecuados? (**precisión de llamadas a herramientas**)
- ¿El agente realmente utilizó lo que devolvió la herramienta? (**utilización de resultados de herramientas**)

### Tres capas complementarias de calidad

No son técnicas que compitan entre sí: un agente de producción las usa todas:

| Capa | Pregunta que responde | Costo | Cuándo se ejecuta | Se trata en |
|-------|--------------------|------|--------------|------------|
| **Observabilidad / y trazas** | *¿Qué hizo el agente, paso a paso??* | La ingesta y retención de telemetría pueden generar cargos | Continuamente en producción, después de configurarla | Esta lección |
| **Pruebas de humo** | *¿Se puede acceder al agente y sigue su instrucción básica??* | Una o más llamadas a modelos en vivo | Manualmente después de la implementación en este curso | [Lección 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate) |
| **Evaluaciones** | *¿Qué **tan buenas** son las respuestas??* | Más lentas; el modelo genera cargos por uso | A petición / por la noche / antes del lanzamiento | Esta lección |

Las pruebas de humo responden «¿se rompió?»; las evaluaciones responden «¿es bueno?». Se necesitan ambas.

---

## Requisitos previos

1. Haber completado [la lección 2](../lesson-2-agent-development/README.md) (agentes + almacén vectorial).
2. Un **proyecto de Microsoft Foundry** con el rol **Foundry User** y una implementación de chat para el juez. Consulta los [requisitos previos de evaluación en la nube](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation#prerequisites).
3. **La CLI de Azure** autenticada: `az login`.
4. **Python 3.12+** y el entorno virtual de la lección 2 activado. Desde la raíz del repositorio:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Reutiliza los valores de `.env`:

   | Variable | Propósito |
   |----------|---------|
   | `FOUNDRY_PROJECT_ENDPOINT` | El punto de conexión del proyecto de Foundry (`https://<account>.services.ai.azure.com/api/projects/<project>`). Lo leen los `FoundryChatClient` **y también** el asistente de evaluación. |
   | `FOUNDRY_MODEL` | Implementación del modelo en la que se ejecutan los **agentes** ; por ejemplo, (por ejemplo, `gpt-5.1`). |
   | `FOUNDRY_CODING_MODEL` | Implementación para solicitudes de programación (tiene como valor predeterminado `gpt-5-codex`). |
   | `VECTOR_STORE_ID` | El almacén vectorial del directorio de empleados creado en la lección 2 |
   | `AZURE_AI_MODEL_DEPLOYMENT_NAME` | Implementación del modelo que usan **los evaluadores** (tiene como valor predeterminado `FOUNDRY_MODEL`, y luego `gpt-5.1`) |

> Los evaluadores también funcionan con un modelo, por lo que `AZURE_AI_MODEL_DEPLOYMENT_NAME`
> determina qué implementación realiza la evaluación; no tiene por qué ser el mismo modelo que usan tus
> agentes.

---

## El flujo de trabajo que vamos a evaluar

Para evaluar algo, primero hay que ejecutarlo. En esta lección se reutiliza el flujo de trabajo multiagente **Developer Onboarding**
: un coordinador de **triaje** transfiere el control a tres especialistas.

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

El flujo de trabajo se crea con la orquestación de **transferencia** del Microsoft Agent Framework. La
idea clave para la evaluación es que **cada turno del agente se conserva en el servidor** y se identifica mediante un
`response_id`. Esos son los ID que proporcionamos al servicio de evaluación.

---

## El flujo de evaluación, paso a paso

[`agent-evals.py`](../../../lesson-3-agent-evals/agent-evals.py) implementa un flujo de seis pasos. Esto es lo que hace cada paso
y por qué.

### Paso 1: ejecutar el flujo de trabajo y realizar un seguimiento de los ID de respuesta

El ejemplo pasa `store=True` en las opciones predeterminadas de cada agente y ejecuta `workflow.run(query, stream=True)`. Para cada agente, registra cada `AgentResponseUpdate.response_id`distinto. Un ID de respuesta identifica una respuesta de modelo almacenada, no toda una conversación. Las respuestas almacenadas son el material sin procesar
para la evaluación: calificas respuestas *reales* con un formato de producción, no respuestas
regeneradas.

### Paso 2: resumir lo que se capturó

Un resumen rápido muestra cuántas respuestas produjo cada agente, para que puedas confirmar que el flujo de trabajo
ejercitó realmente los agentes que quieres calificar.

### Paso 3: obtener las respuestas finales

Se recupera la última respuesta de cada agente `response_id` a través del cliente compatible con OpenAI del proyecto
para que puedas previsualizar el (`project_client.get_openai_client().responses.retrieve(...)`) texto que se evaluará.
texto que se evaluará.

### Paso 4: crear la evaluación

Se crea una evaluación con cuatro evaluadores **integrados de Foundry**:

| Evaluador | `evaluator_name` | Qué mide |
|-----------|------------------|------------------|
| Relevancia | `builtin.relevance` | ¿La respuesta aborda la solicitud del usuario? |
| Fundamentación | `builtin.groundedness` | ¿La respuesta está respaldada por los datos recuperados de las/herramientas (y no es una alucinación?)? |
| Precisión de llamadas a herramientas | `builtin.tool_call_accuracy` | ¿Se llamaron las herramientas adecuadas con los argumentos correctos? |
| Utilización de resultados de herramientas | `builtin.tool_output_utilization` | ¿El agente usó realmente los resultados de las herramientas en su respuesta? |

Cada evaluador se inicializa con la implementación indicada por `AZURE_AI_MODEL_DEPLOYMENT_NAME`.

> **¿Por qué estos cuatro??** La relevancia y la fundamentación miden la *calidad de la respuesta*; Los dos evaluadores de herramientas
> miden el *comportamiento agéntico* —la parte que las métricas tradicionales de NLP no detectan. En un sistema
> multiagente que utiliza herramientas, las métricas de herramientas suelen revelar las regresiones reales.

### Paso 5: ejecutar la evaluación

Las `response_id`capturadas se pasan a `evals.runs.create(...)` como origen de datos. El
servicio vuelve a procesar cada respuesta almacenada con todos los evaluadores.

### Paso 6: supervisar y leer los resultados

Al finalizar, el ejemplo muestra el recuento de resultados y un
**`report_url`** —un enlace directo al portal de Foundry donde puedes inspeccionar las puntuaciones de cada métrica,
los recuentos de aprobaciones/y fallos, así como las respuestas evaluadas individualmente. Una ejecución fallida o cancelada genera un error. El ejemplo deja de sondear al cabo de 15 minutos; esto **no** cancela la ejecución en la nube. Usa el ID que se muestra para consultar el portal.

---

## Ejecutarlo

```bash
python lesson-3-agent-evals/agent-evals.py
```

De forma predeterminada, evalúa la primera consulta de ejemplo
(`"I'm new here! Has anyone worked at Microsoft here?"`). Se incluyen otras dos consultas de ejemplo, sobre aprendizaje y programación,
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
para producirlas. El script de evaluación usa ID de respuestas almacenadas y no habilita las trazas ni necesita un recurso de Application Insights. Para habilitarlo, conecta Application Insights al proyecto, instala el exportador opcional en tu entorno virtual y habilítalo una vez en `create_agents`, justo después de crear `triage_client`:

```bash
python -m pip install "azure-monitor-opentelemetry>=1.8.10,<2"
```

```python
await triage_client.configure_azure_monitor(enable_sensitive_data=False)
```

Usa las trazas para investigar una puntuación baja: por ejemplo, ¿el agente de empleados llamó a la búsqueda de archivos? No registres contenido confidencial cuando trabajes con datos reales de empleados. La ingesta y retención de telemetría pueden generar cargos.

---

## De «ejecutar» a «bueno»: cómo usarlo en la práctica

- **Control previo al lanzamiento.** Ejecuta evaluaciones con un conjunto fijo de consultas representativas antes de
  promover una nueva instrucción o modelo. Compara las puntuaciones con la versión anterior: trata cualquier bajada como una
  regresión.
- **Indicador de calidad nocturno.** Programa la evaluación para detectar desviaciones causadas por cambios en los datos o las
  dependencias.
- **Combinar con pruebas de humo.** Ejecuta la [prueba de humo de la lección 4](../lesson-4-agentdeployment/README.md#smoke-testing-the-hosted-agent-ci-gate)
  contra un punto de conexión implementado. Usa evaluaciones según una programación o antes del lanzamiento para una comprobación de calidad más exhaustiva; en este curso, ninguna de las dos comprobaciones en vivo se ejecuta automáticamente con cada combinación de cambios.

---

## Nota sobre la compatibilidad del SDK

El ejemplo usa el cliente OpenAI con ámbito de proyecto y el [contrato de evaluación de respuestas almacenadas](https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-deployed-interactions). Al seguir el tutorial, conserva las dependencias fijadas del curso. Si una métrica específica de una herramienta no tiene puntuación, comprueba si esa respuesta realmente incluyó una llamada a la herramienta o su resultado; una respuesta que solo transfiere el control no es una respuesta completa.

La biblioteca cliente de OpenAI puede emitir una advertencia de obsolescencia sobre la API Evals de OpenAI. Este ejemplo llama al **punto de conexión de tu proyecto de Foundry**, no a `api.openai.com`; para conocer el contrato del servicio de Azure, consulta la guía de Microsoft Foundry anterior.

---

## Qué hacer a continuación

La evaluación no se detiene con el lanzamiento. [La lección 12](../lesson-12-production-monitoring/README.md) evalúa el tráfico en vivo de forma continua; la [lección 9](../lesson-9-agent-optimizer/README.md) usa un conjunto de datos de evaluación para mejorar automáticamente un agente en versión preliminar (en versión preliminar), y la [lección 13](../lesson-13-agent-cicd/README.md) convierte las evaluaciones y las pruebas de humo en controles para las solicitudes de incorporación de cambios.

---

## Recursos

- [Evaluar modelos y aplicaciones de IA generativa (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-approach-gen-ai)
- [Evaluadores integrados para IA generativa](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-evaluators/agent-evaluators)
- [Observabilidad en Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/observability)
- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Orquestación de transferencia de control de agentes](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff)
- [Información general sobre Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de indicaciones en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar el arnés de Microsoft Copilot con agentes de indicaciones (versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del arnés de Microsoft Copilot y resiliencia de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes con tecnología del arnés de Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Información general sobre el seguimiento de agentes y consideraciones de costos](https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->