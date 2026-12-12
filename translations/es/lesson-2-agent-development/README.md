# Lección 2 Desarrollo de Agentes

En la lección 1 asignaste preguntas de incorporación a herramientas. Aquí configurarás tu primer agente local, verificarás una respuesta en el directorio de empleados y verás cómo un coordinador deriva una solicitud a un especialista.

## Herramientas e Instrucciones de Configuración

### Microsoft Foundry

Los ejemplos se ejecutan en tu proceso de Python y utilizan [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) para la inferencia de modelos y las herramientas alojadas. Abrir su DevUI no despliega un agente. El envío de mensajes y el almacenamiento de archivos pueden generar cargos.

### Modelos OpenAI

Los ejemplos de código de agentes de este curso están configurados para usar modelos de OpenAI a través de [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry).

Consulta [la configuración de los recursos de Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/tutorials/quickstart-create-foundry-resources) para implementar `gpt-5.1` para el chat. Para solicitudes de programación, implementa también `gpt-5-codex` en el mismo proyecto. Anota los **nombres de implementación**, que no tienen por qué coincidir con los nombres de los modelos.

### Microsoft Agent Framework

Como se mencionó antes, usaremos el [Microsoft Agent Framework](https://github.com/microsoft/agent-framework) para crear y orquestar nuestros Agentes de IA.

Desde la raíz del repositorio, crea un entorno virtual con **Python 3.12 o posterior** y actívalo. Luego instala los paquetes del curso con versiones fijadas:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Autenticarse con Azure

Los agentes se autentican con Microsoft Foundry usando tus credenciales de Azure CLI
(`AzureCliCredential`), así que debes iniciar sesión antes de ejecutar cualquier muestra:

```bash
az login
# Si tiene más de una suscripción, seleccione la que contiene su proyecto Foundry:
az account set --subscription "<your-subscription-id>"
```

Asegúrate de que tu cuenta tenga el **Usuario de Foundry** como rol en el proyecto de Foundry para que pueda compilar
y probar agentes. Este rol antes se llamaba **Usuario de Azure AI**; ; su ID de rol y permisos principales
no han cambiado. Consulta [control de acceso basado en roles de Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)
si el portal aún muestra el nombre anterior durante el despliegue del cambio de nombre.

### Configurar Variables .env

Para ejecutar las muestras de código en este curso, necesitarás crear un archivo `.env` en el directorio raíz de este proyecto.

Para facilitarlo, puedes copiar el archivo `.env.example` proporcionado:

```bash
cp .env.example .env
``` 

Completa estos ajustes de implementación:

| Variable | Qué es | Dónde encontrarlo |
|----------|------------|------------------|
| `FOUNDRY_PROJECT_ENDPOINT` | Tu proyecto de **Foundry** endpoint, que termina en `/api/projects/<project>` | Portal de Foundry → tu proyecto → **Descripción general** → *Endpoints* |
| `FOUNDRY_MODEL` | El nombre de implementación del modelo en el que se ejecutan tus agentes (por ejemplo `gpt-5.1`) | Portal de Foundry → **Modelos + endpoints** |
| `FOUNDRY_CODING_MODEL` | Implementación utilizada para programar (de forma predeterminada, `gpt-5-codex`) | Mismo proyecto → **Modelos + endpoints** |

### Crear la tienda vectorial de empleados

El agente de empleados, el flujo de transferencia y la Lección 3 buscan en un directorio de empleados alojado en un
Microsoft Foundry **almacén vectorial**. Créalo una vez y copia el ID que muestra en tu `.env`
como `VECTOR_STORE_ID` (ejecuta desde la raíz del repositorio para que encuentre tu `.env`):

```bash
python setup_vector_store.py
```

Ambos puntos de entrada de configuración cargan el mismo [`data/employees.md`](../data/employees.md) a un nuevo almacén; ejecuta solo uno. Si usas tu propia cuenta de almacenamiento, comprueba los [permisos de búsqueda de archivos](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search#prerequisites), incluido **Storage Blob Data Contributor** para las cargas.

### Ejecutar una muestra

Cada agente corre su propia DevUI local. Por ejemplo:

```bash
python lesson-2-agent-development/employee-search-agent.py
```

Abre `http://localhost:8090`. Si DevUI te solicita un token de portador, pega el **token local de DevUI** desde la terminal, no tus credenciales de Azure o GitHub. Prueba «¿Quién administra el equipo de ingeniería de IA?» y compara la respuesta con [`data/employees.md`](../data/employees.md). Detén el servidor con Ctrl+C. Reutiliza el almacén vectorial para la lección 3; elimínalo junto con el archivo cargado del proyecto cuando termines el curso.

## Los agentes en esta lección

Cada muestra es un agente independiente construido con Microsoft Agent Framework. Juntos
implementan los escenarios que diseñaste en la [Lección 1](../lesson-1-agent-design/README.md):

| Muestra | Escenario de la lección 1 | Herramienta utilizada | Puerto |
|--------|-------------------|-----------|------|
| `employee-search-agent.py` | Escenario 1 — Búsqueda de empleados | Alojado en Foundry **búsqueda de archivos** sobre un almacén vectorial | 8090 |
| `task-recommendation-agent.py` | Escenario 2 — Recomendación de tareas | **GitHub MCP** servidor (herramienta MCP alojada) | 8095 |
| `azure-learning-agent.py` | Escenario 3 — Asistente de código (investigación) | **Microsoft Learn MCP** servidor (herramienta MCP alojada) | 8092 |
| `coding-agent.py` | Escenario 3 — Asistente de código (programación) | Modelo de programación directamente; sin herramienta Code Interpreter | 8093 |
| `learning-recommendation-agent.py` | Agente de apoyo | Learn MCP + razonamiento | 8091 |
| `agent-orchestration.py` | Dirige preguntas sobre personas, aprendizaje y programación (no llama a GitHub) | Multiagente **traspaso** orquestación | 8094 |

Para probar una transferencia, inicia `python lesson-2-agent-development/agent-orchestration.py` y abre el puerto 8094. Pregunta: «Muéstrame un ejemplo de Python de una Azure Function activada por HTTP». Comprueba que el triaje transfiera la solicitud al agente de aprendizaje para consultar la documentación y, después, al agente de programación para obtener un fragmento de código. Revisa el código generado antes de ejecutarlo tú mismo.

> **Nota sobre el agente de recomendaciones de tareas.** `task-recommendation-agent.py` necesita un
> `GITHUB_PERSONAL_ACCESS_TOKEN` en tu `.env` (créalo en
> <https://github.com/settings/personal-access-tokens/new>). Lee los
> commits recientes de GitHub y problemas abiertos del repositorio que especifiques. Usa un token de corta duración y de granularidad fina
> token con permisos de solo lectura para **Contents** y **Issues** con acceso únicamente a los repositorios deseados.
> El agente reenvía el token a través de Foundry a GitHub. No lo pegues en DevUI.

Para comparar estos agentes en proceso con un recurso versionado en Foundry, continúa con los [ejemplos del agente de indicaciones guardadas y del entorno de pruebas de Microsoft Copilot](./saved-agents/README.md). Para permitir que un usuario hable con un agente en lugar de escribir, consulta [Lección 11: agentes de voz](../lesson-11-voice-agents/README.md).

## Recursos

- [Información general de Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de indicaciones en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar el harness de Microsoft Copilot con agentes de indicaciones (versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del harness de Microsoft Copilot y resiliencia de agentes hospedados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes basados en el harness de Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparar agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Control de acceso basado en roles en Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->