# Lección 2: desarrollo de agentes

En la lección 1 asignaste preguntas de incorporación a herramientas. Aquí configurarás tu primer agente local, verificarás una respuesta con el directorio de empleados y verás cómo un coordinador delega una solicitud a un especialista.

## Herramientas e instrucciones de configuración

### Microsoft Foundry

Los ejemplos se ejecutan en tu proceso de Python y usan [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) para la inferencia del modelo y las herramientas hospedadas. Abrir su DevUI no implementa un agente. Enviar mensajes y almacenar archivos puede generar cargos.

### Modelos de OpenAI

Los ejemplos de código de agentes de este curso están configurados para usar modelos de OpenAI a través de [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Sigue las instrucciones de [Configurar recursos de Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) para implementar `gpt-5.1` para el chat. Para las solicitudes de programación, implementa también `gpt-5-codex` en el mismo proyecto. Anota los **nombres de implementación**, que no tienen que coincidir con los nombres de los modelos.

### Microsoft Agent Framework

Como mencionamos antes, usaremos [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) para crear y orquestar nuestros agentes de IA.

Desde la raíz del repositorio, crea un entorno virtual con **Python 3.12 o posterior** y actívalo. Luego instala los paquetes fijados para el curso:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autenticarse en Azure

Los agentes se autentican en Microsoft Foundry mediante tus credenciales de la CLI de Azure
(`AzureCliCredential`), así que debes iniciar sesión antes de ejecutar cualquier ejemplo:

```bash
az login
# If you have more than one subscription, select the one with your Foundry project:
az account set --subscription "<your-subscription-id>"
```

Asegúrate de que tu cuenta tenga el rol **Foundry User** en el proyecto de Foundry para que pueda crear
y probar agentes. Antes, este rol se llamaba **Azure AI User**; ; su identificador de rol y sus
permisos no han cambiado. Consulta [Control de acceso basado en roles de Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
si el portal aún muestra el nombre anterior durante el despliegue del cambio de nombre.

### Configurar las variables de .env

Para ejecutar los ejemplos de código de este curso, tendrás que crear un `.env` archivo en el directorio raíz de este proyecto. 

Para facilitarlo, puedes copiar el archivo `.env.example` proporcionado:

```bash
cp .env.example .env
``` 

Completa estos ajustes de implementación:

| Variable | Qué es | Dónde encontrarlo |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | El punto de conexión del **proyecto** de Foundry, que termina en `/api/projects/<project>` | Portal de Foundry → tu proyecto → **Información general** → *Puntos de conexión* |
| `FOUNDRY_MODEL` | El nombre de la implementación del modelo que usan tus agentes (por ejemplo `gpt-5.1`) | Portal de Foundry → **Modelos + puntos de conexión** |
| `FOUNDRY_CODING_MODEL` | Implementación usada para programación (tiene el valor predeterminado `gpt-5-codex`) | El mismo proyecto → **Modelos + puntos de conexión** |

### Crear el almacén vectorial de empleados

El agente de empleados, el flujo de trabajo de transferencia y la lección 3 buscan en un directorio de empleados almacenado en un
de Microsoft Foundry **almacén vectorial**. Créalo una sola vez y copia el ID que muestra en tu `.env`
como `VECTOR_STORE_ID` (se ejecuta desde la raíz del repositorio, para que encuentre tu `.env`):

```bash
python setup_vector_store.py
```

Ambos puntos de entrada de configuración cargan el mismo [`data/employees.md`](../data/employees.md) en un almacén nuevo; ejecuta solo uno. Si usas tu propia cuenta de almacenamiento, comprueba los [permisos de búsqueda de archivos](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), incluidos los permisos de **Storage Blob Data Contributor** para las cargas.

### Ejecutar un ejemplo

Cada agente ejecuta su propia DevUI local. Por ejemplo:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Abre `http://localhost:8090`. Si DevUI solicita un token bearer, pega el **token de DevUI local** que aparece en el terminal, no tus credenciales de Azure o GitHub. Prueba «¿Quién dirige el equipo de ingeniería de IA?» y comprueba la respuesta con [`data/employees.md`](../data/employees.md). Detén el servidor con Ctrl+C. Vuelve a usar el almacén vectorial en la lección 3; cuando termines el curso, elimínalo junto con el archivo cargado del proyecto.

## Los agentes de esta lección

Cada ejemplo es un agente independiente creado con Microsoft Agent Framework. En conjunto,
implementan los escenarios que diseñaste en la [lección 1](../lesson-1-agent-design/README.md):

| Ejemplo | Escenario de la lección 1 | Herramienta usada | Puerto |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Escenario 1: búsqueda de empleados | Hospedada en Foundry **búsqueda de archivos** en un almacén vectorial | 8090 |
| `task-recommendation-agent.py` | Escenario 2: recomendación de tareas | **GitHub MCP** servidor (herramienta MCP hospedada) | 8095 |
| `azure-learning-agent.py` | Escenario 3: asistente de programación (investigación) | **Microsoft Learn MCP** servidor (herramienta MCP hospedada) | 8092 |
| `coding-agent.py` | Escenario 3: asistente de programación (programación) | Modelo de programación directamente; sin herramienta Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agente auxiliar | Learn MCP + razonamiento | 8091 |
| `agent-orchestration.py` | Deriva preguntas sobre personas, aprendizaje y programación (no llama a GitHub) | Transferencia **entre agentes** orquestación | 8094 |

Para probar una transferencia, inicia `python lesson-2-agent-development/agent-orchestration.py` y abre el puerto 8094. Pregunta «Muéstrame un ejemplo de Python de una función de Azure activada por HTTP». Observa cómo el triaje deriva la solicitud al agente de aprendizaje para consultar la documentación y luego al agente de programación para obtener un fragmento de código. Revisa el código generado antes de ejecutarlo.

> **Nota sobre el agente de recomendación de tareas.** `task-recommendation-agent.py` necesita un
> `GITHUB_PERSONAL_ACCESS_TOKEN` en tu `.env` (crea uno en
> <https://github.com/settings/personal-access-tokens/new>). Lee los
> commits recientes de GitHub y los problemas abiertos del repositorio que especifiques. Usa un token de corta duración y con permisos específicos
> de solo lectura para **Contenidos** y **Problemas** solo en los repositorios deseados.
> El agente reenvía el token a GitHub a través de Foundry. No lo pegues en DevUI.

Para comparar estos agentes en proceso con un recurso versionado en Foundry, continúa con los ejemplos de [agente de solicitud guardada y del entorno de ejecución de Microsoft Copilot](./saved-agents/README.md). Para permitir que un usuario hable con un agente en lugar de escribir, consulta [Lección 11: agentes de voz](../lesson-11-voice-agents/README.md).

## Recursos

- [Información general de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de solicitud en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar el entorno de ejecución de Microsoft Copilot con agentes de solicitud (versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del entorno de ejecución de Microsoft Copilot y resiliencia de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes con tecnología del entorno de ejecución de Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Control de acceso basado en roles en Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->