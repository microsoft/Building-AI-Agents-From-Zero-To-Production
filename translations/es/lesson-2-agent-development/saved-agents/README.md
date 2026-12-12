# Ejecuta la misma tarea de incorporación con dos entornos de ejecución de prompts de Foundry

Un [agente de prompts guardado](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) tiene un nombre y una versión en tu proyecto de Foundry. Foundry ejecuta sus instrucciones. Esto es diferente de un ejemplo de DevUI de la lección 2, donde Python orquesta las llamadas al modelo, y de [el agente alojado de la lección 4](../../lesson-4-agentdeployment/README.md), donde Foundry ejecuta **tu código**.

| Prueba esto | Qué debes observar |
| --- | --- |
| [Entorno de ejecución de prompts predeterminado](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Un agente con versión responde una pregunta de una lista de verificación. No requiere contenedor, orquestación personalizada ni herramientas de arnés. |
| [Arnés de Microsoft Copilot (versión preliminar)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Sigue siendo un agente de prompts. Puede escribir la lista de verificación en su espacio de trabajo administrado y leerla en el siguiente turno. No se necesita una imagen de Docker ni ejecutar un arnés local. |

## 1. Crea un agente de prompts predeterminado

Instala los [requisitos de la raíz](../../../../requirements.txt), inicia sesión con `az login`, y copia [`.env.example`](../../../../.env.example) a `.env` en la raíz del repositorio. Establece `FOUNDRY_PROJECT_ENDPOINT` y `FOUNDRY_MODEL` a tu **proyecto** punto de conexión y **nombre de implementación**. Tu identidad necesita acceso de **Usuario de Foundry** a ese proyecto.

Desde la raíz del repositorio:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Busca `Created onboarding-…, version …` seguido de una lista de verificación no vacía. El script crea un agente con un nombre único, inicia una conversación, llama al punto de conexión Responses del agente y, al salir, elimina la conversación y el agente de ejemplo. El SDK `allow_preview=True` habilita el **cliente con ámbito de agente**; ; no habilita el arnés de Copilot. Esta llamada genera uso del modelo. Si interrumpes el proceso antes de la limpieza, elimina en Foundry solo el agente de ejemplo que se haya indicado.

## 2. Prueba el arnés administrado de Copilot (versión preliminar pública)

Usa un **nombre de agente nuevo**: durante esta versión preliminar, no puedes agregar ni quitar el arnés cambiando una versión existente del agente. Comprueba primero las [regiones y los modelos compatibles](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . La implementación debe admitir razonamiento y llamadas a herramientas; no se admiten implementaciones de modelos propios. Esta versión preliminar no cuenta con un SLA de producción.

Usa un **proyecto de aprendizaje existente** y una implementación de modelo. Instala [azd y las extensiones de Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), inicia sesión con `azd auth login`, y abre `managed-harness` en un terminal. Habilita la versión preliminar para esa sesión del shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

En Bash, usa `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Establece explícitamente el entorno de azd: es independiente del entorno de Python del repositorio `.env`. Sustituye los marcadores de posición de abajo por tus valores existentes. Si `onboarding-checklist` ya está en uso, cambia el `name` del servicio en `azure.yaml` por un nombre nuevo antes de la implementación.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Comprueba la versión publicada: su definición debe tener `kind: prompt`, `harness.type: microsoft_copilot_preview`, y solo lectura y escritura de archivos habilitadas en el conjunto de herramientas del arnés. El ejemplo no necesita shell, acceso web, subagentes ni una conexión de herramientas./habilitadas en el conjunto de herramientas del arnés. El ejemplo no necesita shell, acceso web, subagentes ni una conexión de herramientas.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Busca las operaciones de archivos en el seguimiento de la respuesta, no te fijes solo en que afirme que se escribió un archivo. En la salida del SDK, son `function_call` elementos como `create` y `view`, cada uno seguido de un `function_call_output`. El segundo turno debe usar la **misma conversación**. . Una conversación nueva tiene un espacio de trabajo independiente y no puede ver el archivo; esto no es almacenamiento duradero de documentos. En el código del SDK, usa el punto de conexión **del agente** Responses y una conversación explícita en cada solicitud. El punto de conexión Responses a nivel de proyecto no es intercambiable en este caso.

Leer la lista de verificación como texto es distinto de devolver un archivo descargable. Para devolver archivos generados o usar un Toolbox, la **identidad del agente** también necesita el rol Usuario de Foundry en el proyecto; no basta con concedérselo solo al desarrollador. Este laboratorio no requiere ninguna de esas capacidades.

Cuando termines, ejecuta `azd ai agent delete` en el directorio de este ejemplo. Revisa el nombre del destino en el mensaje de confirmación; no **debes** eliminar el proyecto compartido ni el grupo de recursos. En un script, `--no-prompt` también requiere `--force` como consentimiento explícito. Consulta [Usar el arnés de Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) para conocer las limitaciones actuales de herramientas, archivos, identidad y versión preliminar.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->