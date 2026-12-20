# Ejecuta la misma tarea de incorporación con dos runtimes de prompts de Foundry

Un [agente de prompts guardado](https://learn.microsoft.com/azure/foundry/agents/concepts/prompt-agents) tiene un nombre y una versión en tu proyecto de Foundry. Foundry ejecuta sus instrucciones. Esto es distinto de un ejemplo de DevUI de la lección 2, donde Python orquesta las llamadas al modelo, y de [el agente hospedado de la lección 4](../../lesson-4-agentdeployment/README.md), donde Foundry ejecuta **tu código**.

| Prueba esto | Qué debes observar |
| --- | --- |
| [Runtime de prompts predeterminado](../../../../lesson-2-agent-development/saved-agents/prompt_agent.py) | Un agente con versión responde a una pregunta de una lista de verificación. Sin contenedor, orquestación personalizada ni herramientas de harness. |
| [Harness de Microsoft Copilot (versión preliminar)](../../../../lesson-2-agent-development/saved-agents/managed-harness/azure.yaml) | Sigue siendo un agente de prompts. Puede escribir la lista de verificación en su espacio de trabajo administrado y leerla en el siguiente turno. No se necesita una imagen de Docker ni un harness local. |

## 1. Crear un agente de prompts predeterminado

Instala los [requisitos raíz](../../../../requirements.txt), inicia sesión con `az login`y copia [`.env.example`](../../../../.env.example) a `.env` en la raíz del repositorio. Configura `FOUNDRY_PROJECT_ENDPOINT` y `FOUNDRY_MODEL` con tu **proyecto** punto de conexión y **nombre de implementación**. Tu identidad necesita **Usuario de Foundry** de ese proyecto.

Desde la raíz del repositorio:

```sh
python lesson-2-agent-development/saved-agents/prompt_agent.py
```

Busca `Created onboarding-…, version …` seguido de una lista de verificación no vacía. El script crea un agente con un nombre único, inicia una conversación, llama al punto de conexión Responses del agente y elimina la conversación y el agente de ejemplo al salir. El SDK `allow_preview=True` habilita el **cliente con ámbito de agente**; ; no habilita el harness de Copilot. Esta llamada genera uso del modelo. Si interrumpes el proceso antes de la limpieza, elimina solo el agente de ejemplo que se imprimió en Foundry.

## 2. Probar el harness administrado de Copilot (vista previa pública)

Usa un **nombre de agente nuevo**: no puedes agregar ni quitar el harness cambiando una versión de agente existente durante esta vista previa. Consulta primero las [regiones y modelos admitidos](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions#microsoft-copilot-harness-preview) . La implementación debe admitir razonamiento y llamadas a herramientas; no se admiten las implementaciones de modelos propios. Esta vista previa no tiene un SLA de producción.

Usa un **proyecto de aprendizaje existente** y una implementación de modelo. Instala [azd y las extensiones de Foundry](https://learn.microsoft.com/azure/foundry/agents/how-to/install-cli-foundry-extensions), inicia sesión con `azd auth login`y abre `managed-harness` en una terminal. Habilita la vista previa para ese shell:

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS = "true"
```

En Bash, usa `export AZD_ALPHA_ENABLE_AGENTS_MANAGED_HARNESS=true`. Establece explícitamente el entorno de azd: es independiente del `.env`de Python del repositorio. Sustituye los marcadores de posición siguientes por tus valores existentes. Si `onboarding-checklist` ya se está usando, cambia el `name` del servicio en `azure.yaml` por un nombre nuevo antes de la implementación.

```sh
azd env new onboarding-lab
azd env set FOUNDRY_PROJECT_ENDPOINT "<project-endpoint>"
azd env set AZURE_AI_PROJECT_ID "<existing-project-ARM-ID>"
azd env set FOUNDRY_MODEL "<deployment-name>"
azd ai agent doctor --local-only
azd deploy
azd ai agent show --output json
```

Comprueba la versión publicada: su definición debe tener `kind: prompt`, `harness.type: microsoft_copilot_preview`//escritura habilitada en el conjunto de herramientas de harness. El ejemplo no necesita shell, acceso web, subagentes ni una conexión a herramientas.

```sh
azd ai agent invoke --new-conversation "Save a two-item first pull request checklist to checklist.md."
azd ai agent invoke "Read checklist.md back to me."
```

Busca las operaciones de archivos en el seguimiento de respuesta, no solo una afirmación de que se escribió un archivo. En la salida del SDK, son `function_call` elementos como `create` y `view`, cada uno seguido de un `function_call_output`. El segundo turno debe usar la **misma conversación**. Una conversación nueva obtiene un espacio de trabajo independiente y no puede ver el archivo; esto no es almacenamiento de documentos persistente. En el código del SDK, usa el punto de conexión **Responses del** agente y una conversación explícita en cada solicitud. El punto de conexión Responses a nivel de proyecto no es intercambiable en este caso.

Leer la lista de verificación como texto es distinto de devolver un archivo descargable. Para devolver archivos generados o usar un Toolbox, la **identidad del agente** también necesita el rol Usuario de Foundry en el proyecto; no basta con concederlo solo al desarrollador. Este laboratorio no necesita ninguna de esas capacidades.

Cuando termines, ejecuta `azd ai agent delete` en el directorio de este ejemplo. Revisa el nombre de destino en el mensaje de confirmación; no **elimines** el proyecto compartido ni el grupo de recursos. En un script, `--no-prompt` también requiere `--force` como consentimiento explícito. Consulta [Usar el harness de Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness?pivots=azd) para conocer los límites actuales de herramientas, archivos, identidad y vista previa.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->