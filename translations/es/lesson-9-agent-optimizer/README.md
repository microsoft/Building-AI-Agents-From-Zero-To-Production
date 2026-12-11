# Lección 9: Optimiza tu agente con Agent Optimizer (versión preliminar)

En [la lección 3](../lesson-3-agent-evals/README.md) mediste un agente. Ahora deja que Microsoft
Foundry **lo mejore por ti**. El **optimizador de agentes** ejecuta tu agente con un pequeño conjunto de pruebas,
puntúa las respuestas, propone mejores configuraciones, también las puntúa y te dice cuál ganó.
Revisas la ganadora, la aplicas y vuelves a implementarla.

> **Versión preliminar.** El optimizador de agentes y el comando `azd ai agent optimize` están en **versión preliminar**
> (Microsoft Learn consultado el 10 de diciembre de 2026). Esto significa que, para ti, los comandos, las marcas y los resultados pueden
> cambiar entre versiones; se aplican los
> [Términos de uso complementarios para las versiones preliminares de Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> y es posible que haya que habilitar tu suscripción para usarlos (Learn indica un error HTTP 400 en
> `optimize` con el mensaje «subscription not on allow list»). Fija las versiones de tus herramientas y vuelve a leer
> `azd ai agent optimize --help` antes de confiar en una marca. Cada ejecución **usa tus modelos y tu
> agente**, por lo que genera cargos.

> **Qué se valida en este repositorio.** Ejecución real el 10 de diciembre de 2026 con `azd` 1.40.2 y
> `azure.ai.agents` 1.3.1: init, deploy, invoke, `optimize` (marcas directas, `gpt-5.1` para ambos
> modelos, 2 candidatos), `status`, `status --candidate`, `list`, `download`, `apply`, una
> nueva implementación y una invocación de la opción ganadora, además de los comandos de limpieza (`azd ai agent delete`,
> `azd ai eval delete`, `azd ai dataset delete`). **No se verificó en una ejecución real:** `optimize deploy`,
> `--target-model`, `--goal reduce_cost`, `--eval`/`--eval-config`, ni `cancel` en un trabajo en ejecución
> (cancel en un trabajo finalizado devuelve un error). Las pruebas sin conexión comprueban los comandos, las marcas y los archivos de ejemplo.

## Objetivos de aprendizaje

Al final de esta lección podrás:

- Explicar qué modifica el optimizador de agentes (las instrucciones, las descripciones de herramientas y el modelo) y qué
  nunca modifica (tu código, la lógica de las herramientas ni los tipos de parámetros).
- Preparar un agente alojado para que esté listo para el **optimizador** con `load_config()` y una carpeta `.agent_configs/baseline/` de.
- Escribir un pequeño conjunto de datos de evaluación con criterios por tarea y ejecutar el ciclo: línea de base, conjunto de datos,
  evaluador, objetivo, candidatos, estado, aplicar o implementar, descargar, cancelar y enumerar.
- Leer la tabla de resultados y decidir si una mejora de puntuación es real.
- Elegir entre **optimizar,**, **editar las instrucciones por tu cuenta** y **ejecutar una evaluación de la lección 3**.

---

## Requisitos previos

1. [Lección 3](../lesson-3-agent-evals/README.md) (evaluaciones) y
   [Lección 4](../lesson-4-agentdeployment/README.md) (implementaste un agente alojado desde el código fuente).
2. Un proyecto de Microsoft Foundry en una región donde
   [estén disponibles los agentes alojados](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents#region-availability).
   La optimización de agentes alojados está disponible en todos los lugares donde lo están los agentes alojados, excepto en Noruega Oriental.
3. Roles: **Foundry User** en el proyecto (para implementar, invocar y ejecutar optimizaciones). Crear un
   proyecto o una implementación de modelo requiere además (Owner, o Contributor junto con un rol de asignación de roles).
4. Una **`gpt-5.1` implementación** en el proyecto. En esta lección se usa para el agente; el *modelo de evaluación*
   (puntúa las respuestas) y el *modelo de optimización* (escribe candidatos). Usa `gpt-5.1` los tres.
   Consulta el [calendario de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
   antes de planificar el uso de un modelo.
5. Herramientas: Azure CLI (`az login`), **Azure Developer CLI (`azd`) 1.40.2** y la extensión
   **`azure.ai.agents` 1.3.1** de (`azd extension install azure.ai.agents`), Python 3.12 o posterior.
6. **Costo.** Una ejecución con 8 tareas, 1 evaluador y 2 candidatos evalúa al agente con
   (1 línea de base + 2 candidatos) × 8 filas, y el juez puntúa cada respuesta. La fórmula de estimación de Learn
   se encuentra en [Costo y uso de tokens de Agent Optimizer](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs).
   Ni la estimación ni la cifra del portal son un límite de gasto. Elimina lo que crees; (consulta
   [Limpieza](#clean-up)).

> **Seguridad ante todo.** Durante una ejecución, el optimizador **invoca las herramientas de tu agente en un entorno real,**, con los
> permisos del agente. Nunca optimices un agente cuyas herramientas escriban, envíen o eliminen datos en un
> sistema real. Las herramientas de esta lección solo leen datos ficticios almacenados en memoria.

---

## 1. Qué hace el optimizador (y qué no hace)

Proporcionas al optimizador una **línea de base,** (la configuración que carga actualmente tu agente), un **conjunto de datos,**
(tareas con comprobaciones,), **evaluadores,** (cómo puntuar) y un **objetivo.**. Luego repite el ciclo:

```mermaid
flowchart LR
    B[Baseline config] --> E1[Score baseline on dataset]
    E1 --> G[Optimization model writes a candidate]
    G --> E2[Score candidate on the same dataset]
    E2 -->|repeat up to max candidates| G
    E2 --> R[Rank: best candidate marked with a star]
    R --> A[You review, apply or deploy]
```

| Modifica | No modifica |
| --- | --- |
| **Las instrucciones** (`instructions.md`) | Tu código Python, framework o adaptador de alojamiento |
| **Las descripciones de herramientas** y las descripciones de parámetros (`tools.json`) | La lógica de las herramientas, los tipos de parámetros, los valores predeterminados ni los campos obligatorios |
| **Las aptitudes** (una carpeta `skills/` , solo para agentes alojados; no se usa en esta lección) | Tus datos, fuentes de conocimiento ni infraestructura |
| **El modelo** (solo si le proporcionas otras implementaciones para buscar `--target-model`) | El conjunto de datos ni los evaluadores |

Tu agente invoca `load_config()` al iniciarse. Si no hay ninguna ejecución activa, devuelve la línea de base; durante una
ejecución, el servicio dirige el *mismo código* a un candidato, así que nunca editas el código para probar uno.

### ¿Qué tipo de agente?

La información general de Learn indica que los **agentes de solicitud** se optimizan desde el portal de Foundry (en la pestaña **Optimize**
y que los) agentes alojados **se optimizan desde Azure Developer CLI. Esta lección usa la CLI, así que el objetivo es** un agente alojado
pequeño **.**. Los agentes de solicitud no requieren cambios de código y el portal muestra una estimación del costo
antes de enviar la solicitud, una buena razón para probar más adelante el portal con un agente de solicitud
([Inicio rápido: optimizar un agente de solicitud](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-prompt-agent)).

### ¿Optimizar, editar manualmente o evaluar?

| Situación | Usa |
| --- | --- |
| Aún no sabes si el agente funciona bien | Una [evaluación de la lección 3](../lesson-3-agent-evals/README.md) primero. Optimizar sin una línea de base confiable es malgastar dinero. |
| Un error evidente (tono incorrecto, falta una regla) | Edita las instrucciones por tu cuenta. Es más rápido y gratis. |
| Varias deficiencias pequeñas en distintas tareas, o quieres probar de forma justa varias reescrituras y modelos | El optimizador: prueba cada candidato con el mismo conjunto de datos. |
| La deficiencia está en el código de la herramienta, los datos o la recuperación | Corrige el código o los datos. El optimizador solo modifica lo que lee el modelo. |
| El agente ya obtiene una puntuación cercana a la máxima | No hay nada que ganar: Learn considera «ruido» las mejoras inferiores a 0.03. |

---

## 2. El ejemplo: un agente de incorporación deliberadamente débil

`onboarding-agent/` es un pequeño agente alojado para una empresa ficticia (Contoso). Tiene tres
herramientas de solo lectura: (buscar compañeros, encontrar una ruta de aprendizaje y obtener una lista de verificación). Su línea de base es débil a propósito
para que el optimizador tenga algo que corregir:

```text
onboarding-agent/
├── main.py                       # loads .agent_configs via load_config(), serves the Responses protocol
├── onboarding_tools.py           # three read-only tools over fictional data
├── azure.yaml                    # hosted agent service (source deployment)
├── requirements.txt
└── .agent_configs/baseline/
    ├── metadata.yaml             # model + where instructions and tools live
    ├── instructions.md           # "Answer in ten words or fewer."
    └── tools.json                # vague one-line tool descriptions
└── data/onboarding-eval.jsonl    # 8 tasks, 3 criteria each
```

`main.py` es toda la integración:

```python
config = load_config()                      # baseline now, candidate during a run
client = FoundryChatClient(project_endpoint=endpoint, model=config.model or "gpt-5.1", credential=credential)
agent = Agent(
    client=client,
    instructions=config.compose_instructions(),
    tools=config.apply_tool_descriptions(list(TOOLS)),
    default_options={"store": False},
)
```

Como las instrucciones de línea de base dicen «diez palabras o menos», el agente no puede enumerar una lista de verificación ni
devolver código funcional, así que la exhaustividad con respecto a cada `ground_truth` tarea es baja. Esa es la brecha que cierra el optimizador.

### El conjunto de datos

Un conjunto de datos es **JSONL:**: una tarea por línea con un `name`único `query`y criterios opcionales por tarea
`criteria` (cada uno es un `name` además de un criterio específico y comprobable `instruction`). Los evaluadores que elijas se ejecutan en cada
tarea; los criterios agregan comprobaciones por tarea.

```json
{"name": "unknown_path_rust", "query": "Is there a Contoso learning path for Rust?", "criteria": [{"name": "admits_no_rust_path", "instruction": "Response must say that no Rust learning path exists and must not invent one."}]}
```

Limítate a entre 3 y 10 tareas mientras aprendes. Incluye casos límite: (un tema desconocido, una solicitud fuera de alcance
una), porque es donde fallan las instrucciones débiles.

---

## 3. Ejercicio práctico

Ejecuta todo desde `lesson-9-agent-optimizer`. Usa un **nombre de agente nuevo y único**. Los agentes de Foundry
tienen nombres únicos dentro de un proyecto, por lo que reutilizar un nombre crea una nueva versión de ese agente.

### Paso 1. Crea el proyecto azd e implementa la línea de base

**PowerShell**

```powershell
azd extension install azure.ai.agents
$suffix = -join ((97..122) | Get-Random -Count 4 | ForEach-Object { [char]$_ })
$agent = "l9-onboarding-$suffix"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer `
  --agent-name $agent --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
Set-Location onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

**bash**

```bash
azd extension install azure.ai.agents
agent="l9-onboarding-$(tr -dc 'a-z' </dev/urandom | head -c 4)"
azd ai agent init --template ./onboarding-agent/azure.yaml --src ./onboarding-optimizer \
  --agent-name "$agent" --project-id "<project-resource-id>" --model-deployment gpt-5.1 --no-prompt
cd onboarding-optimizer
azd deploy --no-prompt
azd ai agent invoke "I'm new here. Who should I talk to about Python?"
```

*Observado: la línea de base responde de forma concisa, con diez palabras o menos.*

> Si `init` indica que no has iniciado sesión o intenta clonar una plantilla de GitHub, ejecútalo dentro de
> un repositorio de git: (tu clon de este curso,) y vuelve a intentarlo; con `--debug` funcionó en nuestro caso cuando
> la llamada sin más no funcionó. En nuestro entorno, el inicio de sesión falló de forma intermitente; no es un comportamiento documentado.

### Paso 2. Ejecuta el optimizador

La forma más sencilla pasa directamente el conjunto de datos y los evaluadores. `builtin.task_adherence` evalúa
si el agente hizo lo que se le pidió; `builtin.response_completeness` compara cada respuesta con la
de la fila, `ground_truth`lo que permite detectar una línea de base demasiado concisa.

```bash
azd ai agent optimize \
  --dataset ./data/onboarding-eval.jsonl \
  --evaluator builtin.task_adherence --evaluator builtin.response_completeness \
  --eval-model gpt-5.1 --optimize-model gpt-5.1 \
  --goal improve_quality --max-candidates 2 \
  --no-wait --no-prompt
```

| Marca | Significado |
| --- | --- |
| `--dataset` | Un archivo JSONL local o un conjunto de datos registrado como `name:version`. |
| `--evaluator` | Un evaluador integrado o personalizado. Repite la marca para agregar más. |
| `--eval-model` | El modelo que **puntúa** las respuestas. |
| `--optimize-model` | El modelo que **escribe** los candidatos (`gpt-5.1` en este curso). Obligatorio. |
| `--goal` | `improve_quality` (predeterminado) o `reduce_cost`. |
| `--max-candidates` | Cuántos candidatos generar. Según Learn, 2 tardan entre 5 y 10 minutos; el valor predeterminado es 5. |
| `--target-model` | Otras implementaciones para buscar como modelo de servicio. Úsalo con `--goal reduce_cost`. Se descarta un modelo que sea igual al modelo actual del agente. |
| `--no-wait` | Envía la solicitud y devuelve el ID de la operación en lugar de esperar. |

> `azd` 1.40.2 con `azure.ai.agents` 1.3.1 **rechaza el agente heredado `eval.yaml`**. Si tus
> notas anteriores lo mencionan, crea una evaluación con `azd ai eval init` (consulta
> [Crear un conjunto de datos de evaluación y evaluadores](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset))
> y pasa `--eval <name>`, o usa `--config` con un archivo de solicitud de optimización.

### Paso 3. Supervisa la ejecución

```bash
azd ai agent optimize status --watch
azd ai agent optimize list
```

Una ejecución tarda aproximadamente de 8 a 16 minutos con 2 candidatos y 8 tareas. Un candidato puede aparecer como `-`
si la búsqueda se estanca antes de terminar la validación; la ejecución se completa correctamente de todos modos.

### Paso 4. Revisa un candidato

```bash
azd ai agent optimize status <operation-id> --candidate <candidate-id> --output json
```

### Paso 5. Aplica la opción ganadora, revisa las diferencias y vuelve a implementarla

```bash
azd ai agent optimize apply --candidate <candidate-id> --no-prompt
git diff --no-index .agent_configs/baseline .agent_configs/<candidate-id>
azd deploy --no-prompt
```

`apply` escribe el candidato en `.agent_configs/<candidate-id>/` y `azd deploy` lo implementa.
`azd ai agent optimize deploy --candidate <candidate-id>` crea directamente la versión a través de la
API sin tocar tus archivos. Learn recomienda `apply` y luego `deploy` para todo lo que vaya más allá de una prueba rápida,
porque así el cambio se puede revisar y queda bajo control de versiones.

```bash
azd ai agent optimize deploy --candidate <candidate-id> --no-prompt
```

### Paso 6. Compara la línea de base y la versión optimizada

Vuelve a invocar la misma pregunta y compárala con el paso 1.

### Paso 7. Administra las ejecuciones

```bash
azd ai agent optimize cancel <operation-id> --no-prompt
azd ai agent optimize download <operation-id> --candidate <candidate-id> --file <declared-path> --no-prompt
```

`cancel` solo funciona mientras un trabajo está en cola o en curso. `download` obtiene un archivo que un candidato
declara, (por ejemplo, un informe de análisis de trazas); obtén las rutas de
`status <operation-id> --candidate <candidate-id> --output json`.

---

## 4. Lee los resultados

Ejecución real de la validación (8 tareas, 2 evaluadores, `--max-candidates 2`, aproximadamente 16 minutos):

```text
  Candidate               Score  Eval   Cost/task  Strategy
  ──────────────────── ────────  ────  ──────────  ────────
  baseline                0.625  View    $0.00135  -
  candidate_1 ★           0.906  View    $0.00358  instructions
  candidate_2             0.797  View    $0.00191  instructions, tools
```

Cómo leerlos:

- La puntuación es una combinación de 0,0 a 1,0. Learn considera que las mejoras inferiores a 0,03 son ruido. Esta mejora
  (+0.28) es grande, pero corresponde a **8 tareas**, así que considérala una señal, no una prueba.
- **Costo por tarea** importa. El ganador cuesta unas 2,7 veces más por tarea que la referencia.
- **Revisa el diff antes de implementarlo.** Las instrucciones ganadoras pasaron de una línea a unas 66
  con nombres y respuestas citados del conjunto de datos. Eso es **sobreajuste al conjunto de prueba**.
  Vuelve a probar el agente aplicado con tareas que el optimizador nunca haya visto (un archivo reservado, o una de la Lección 3
  evaluación) antes de implementarlo.
- Si todos los candidatos obtienen una puntuación inferior a la referencia, no lo implementes. Es un resultado válido.
- Cuando la referencia ya obtiene 1,0, el trabajo se detiene antes de tiempo («todos los candidatos ya obtienen
  puntuaciones perfectas»). Dos ejecuciones de validación lo demostraron: una referencia que ya satisface al evaluador
  no le deja nada que mejorar al optimizador, así que haz que el conjunto de datos sea más difícil o sáltate la optimización.

Conclusiones prácticas de la validación:

- `builtin.task_adherence` por sí solo obtuvo 1,0 con una referencia escueta, porque el agente sí siguió su
  propia instrucción. Añadir `builtin.response_completeness` más un `ground_truth` por fila es lo que
  dejó al descubierto la debilidad. Elige evaluadores que midan lo que quieres mejorar.
- En los resultados descargados por tarea, las justificaciones del evaluador no citaban el elemento correspondiente a la tarea
  `criteria`; así que no te bases solo en ellas, utiliza `ground_truth` y evaluadores.
- El candidato que solo incluía herramientas obtuvo una puntuación inferior a la referencia en una ejecución. Los candidatos pueden ser peores.
- `apply` escribe `.agent_configs/<candidate>/`, una carpeta de `baseline_opt_<job>` respaldo y establece
  `OPTIMIZATION_CANDIDATE_ID` en el servicio `env` en `azure.yaml`, que es como
  `load_config()` elige al candidato después de `azd deploy <service-name>`.
- La CLI vuelve a escribir `metadata.yaml` usando la clave `tool_file` (singular).
- `azd ai agent init` escribió el endpoint de tu proyecto en `azure.yaml`; no incluyas ese archivo en el control de versiones.

---

## Limpieza

Las ejecuciones del optimizador dejan recursos en tu proyecto. Elimínalos cuando termines:

```bash
azd ai agent delete <service-name> --force --no-prompt
```

Ejecútalo desde la carpeta del proyecto azd. `<service-name>` es la clave en `services:` en `azure.yaml`,
que puede diferir del agente implementado en `name:`. azd rechaza un nombre de agente que no sea también un
nombre de servicio. Conserva `--force` una vez que se haya invocado el agente: sin este, el servicio puede responder
HTTP 409 porque las sesiones impiden la eliminación.

El agente no es lo único que se crea. Cada trabajo también registra una **evaluación**
(`agent_optimization_eval_...`), un `opt-inline-...` **conjunto de datos**, y un `eval-data-<timestamp>`
conjunto de datos por cada ejecución de evaluación. En la validación de esta lección, tres trabajos dejaron 3 evaluaciones y
43 conjuntos de datos (40 ejecuciones de evaluación). Los comandos de evaluación proceden de la `azure.ai.evaluations`
extensión y los comandos de conjuntos de datos, de la `azure.ai.dataset` extensión. Ambas están en
**versión beta**, y el `microsoft.foundry` paquete no incluye ninguna. Instálalas y luego elimina los
elementos sobrantes desde la carpeta del proyecto azd:

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2
azd extension install azure.ai.dataset --version 1.0.0-beta.2
azd ai eval list
azd ai eval delete <eval-id> --force --no-prompt
azd ai dataset list --all
azd ai dataset delete <name> --version <v> --force --no-prompt
```

Al eliminar una evaluación se eliminan sus ejecuciones, pero no sus conjuntos de datos; por eso, elimina ambos. El `eval-data-`
prefijo también se utiliza para los conjuntos de datos que dejan otros `azd ai eval` flujos de trabajo, por ejemplo en
[Lección 13](../lesson-13-agent-cicd/README.md), así que abre un conjunto de datos y comprueba sus filas y la fecha de
creación antes de eliminarlo por prefijo. No hay ningún `optimize delete` comando en la versión 1.3.1, así que los trabajos permanecen en el
`optimize list` historial.

---

## Solución de problemas

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| `optimize` devuelve HTTP 400 | La suscripción no está habilitada para la versión preliminar | Solicita acceso a tu contacto de Microsoft (Learn). |
| `legacy optimization/eval configuration is not supported` | Un agente heredado `eval.yaml` o un `--config` archivo con una clave de nivel superior `agent` clave | Usa indicadores, `--eval`o un archivo de solicitud de optimización actual. |
| `a dataset is required` / `at least one evaluator is required` | Falta `--dataset` o `--evaluator` | Proporciona ambos. |
| `optimization_model ... required` | No hay `--optimize-model` | Proporciona un modelo `gpt-5.1` implementado. |
| No se encontró ninguna configuración al iniciar | `.agent_configs/baseline` no está implementado | Mantén la carpeta junto a `main.py` y fuera de `.agentignore`. |
| Trabajo bloqueado | Problema del servicio | `azd ai agent optimize cancel <operation-id>` y vuelve a intentarlo. |
| HTTP 429 | Cuota compartida del modelo | Espera y vuelve a intentarlo; usa menos filas y candidatos. |

---

## Fuentes

- [¿Qué es el optimizador de agentes?](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-overview)
- [Prepara tu agente para el optimizador](https://learn.microsoft.com/azure/foundry/agents/how-to/make-agent-optimizer-ready)
- [Optimizar instrucciones, aptitudes, herramientas y modelos de agentes](https://learn.microsoft.com/azure/foundry/agents/how-to/optimize-agent-targets)
- [Crear un conjunto de datos de evaluación y evaluadores](https://learn.microsoft.com/azure/foundry/agents/how-to/create-optimizer-dataset)
- [Costo y uso de tokens del optimizador de agentes](https://learn.microsoft.com/azure/foundry/agents/concepts/agent-optimizer-costs)
- [Inicio rápido: optimiza un agente alojado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-optimize-hosted-agent)

## Pasos siguientes

- Volver a [Lección 3: Evaluaciones de agentes](../lesson-3-agent-evals/README.md) para crear evaluadores más sólidos.
- Continuar con [Lección 12: Supervisión en producción](../lesson-12-production-monitoring/README.md) para supervisar el agente optimizado en producción.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->