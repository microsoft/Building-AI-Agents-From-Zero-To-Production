# Lección 14: Memoria a largo plazo y habilidades reutilizables para agentes de Foundry (versión preliminar)

> **Estado: versión preliminar. Información de Learn comprobada el 10 de diciembre de 2026.** Los almacenes de memoria, la herramienta de búsqueda de memoria, las habilidades de Foundry
> y el arnés de Microsoft Copilot son características en versión preliminar. Los nombres, límites y regiones pueden
> cambiar. Consulta las [Condiciones de uso complementarias para las versiones preliminares de Microsoft Azure](https://azure.microsoft.com/support/legal/preview-supplemental-terms/).

## Qué aprenderás

- Cómo un **almacén de memoria** conserva datos sobre un usuario entre conversaciones y en qué se diferencia del
  almacenamiento de conversaciones de la [Lección 5](../lesson-5-hosted-agents-production/README.md).
- Cómo delimitar la memoria por usuario, asociarla a un agente con la herramienta de búsqueda de memoria y eliminar las
  memorias de un usuario.
- Cómo crear una **habilidad** (un paquete `SKILL.md` con versiones), publicar la versión 2 y asociar una versión fijada
  a un agente.
- En qué se diferencian las habilidades de las herramientas y los servidores MCP que administraste en la [Lección 6](../lesson-6-toolbox/README.md).

## Requisitos previos

| Requisito | Detalle |
|------|--------|
| Proyecto de Foundry | Proyecto de Microsoft Foundry en una región compatible con la memoria (y con el arnés de Copilot para el paso de asociación de habilidades). Consulta las páginas de Learn en [Fuentes](#sources). |
| Rol | Foundry User en el proyecto |
| Modelo de chat | Una `gpt-5.1` implementación (`FOUNDRY_MODEL`) |
| Modelo de inserciones | Una implementación de inserciones en el mismo proyecto (`MEMORY_EMBEDDING_MODEL`). El ejemplo de Learn usa `text-embedding-3-small`. Consulta el calendario de retirada de modelos antes de elegir. |
| Herramientas | Python 3.12 o posterior, Azure CLI con sesión iniciada (`az login`), `azd` 1.40.2 o posterior con la extensión `azure.ai.skills` 1.0.1 |
| Paquetes | `pip install -r requirements.txt` (usa `azure-ai-projects` 2.11.0) |
| Costo | Se facturan la implementación de inserciones, las llamadas al modelo y la extracción de memoria. Mantén una capacidad pequeña y limpia los recursos al terminar. |

## 1. Conceptos

### Memoria frente al historial de conversaciones

| | Almacenamiento de conversaciones (Lección 5) | Almacén de memoria (esta lección, versión preliminar) | Historial que almacenas por tu cuenta |
|---|---|---|---|
| Contiene | Cada turno de una conversación | Datos de usuario destilados, resúmenes e instrucciones aprendidas | Lo que diseñes |
| Duración | Una conversación | En varias conversaciones, con una clave `scope` | Hasta que lo elimines |
| Extracción | Ninguna (reproducción) | Se realiza automáticamente mediante un modelo de chat y luego se inserta para la búsqueda | La escribes tú |
| Requiere | Un identificador de conversación | Modelo de chat, modelo de inserciones y un ámbito por usuario | Una base de datos y código de recuperación |
| Eliminar | Eliminar la conversación | `delete_scope` de un usuario o eliminar el almacén | Tu código |

Usa la memoria para los datos que el agente *aprendió* sobre una persona. Usa Foundry IQ o AI Search para el contenido seleccionado y administrado de
la empresa, y la búsqueda de archivos para los documentos propios del usuario.

### Habilidades frente a herramientas y MCP

| | Herramienta o servidor MCP ([Lección 6](../lesson-6-toolbox/README.md)) | Habilidad (esta lección, versión preliminar) |
|---|---|---|
| Qué es | Un punto de conexión invocable que *hace* algo | Una carpeta con un `SKILL.md` que le indica al modelo *cómo* hacer algo |
| Control de versiones | Versiones de la caja de herramientas | Versiones inmutables de las habilidades y un valor predeterminado que se puede cambiar |
| Ejecuta código | Sí, en el servidor | No, son instrucciones (y archivos de referencia opcionales) |

Una habilidad se puede fijar en un agente de indicaciones que usa el arnés de Microsoft Copilot (en versión preliminar), asociar a
una caja de herramientas o descargar en un proyecto de agente.

## 2. Memoria

### Crear la implementación de inserciones

Un almacén de memoria necesita una implementación de inserciones. Crea una en tu cuenta de Foundry (las implementaciones se encuentran en
la cuenta, no en la suscripción). La capacidad 1 basta para esta lección. Si `Standard` no se ofrece
en tu región, usa `GlobalStandard`.

**PowerShell**

```powershell
az cognitiveservices account deployment create `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding --model-name text-embedding-3-small `
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

**bash**

```bash
az cognitiveservices account deployment create \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding --model-name text-embedding-3-small \
  --model-version 1 --model-format OpenAI --sku-name GlobalStandard --sku-capacity 1
```

### Configurar el entorno

Copia `.env.example`, complétalo y expórtalo. Ejemplo para una sesión:

**PowerShell**

```powershell
$env:FOUNDRY_PROJECT_ENDPOINT = "<project-endpoint>"
$env:FOUNDRY_MODEL = "gpt-5.1"
$env:MEMORY_EMBEDDING_MODEL = "lesson14-embedding"
$env:MEMORY_STORE_NAME = "lesson14-memory"
$env:MEMORY_AGENT_NAME = "lesson14-memory-agent"
```

**bash**

```bash
export FOUNDRY_PROJECT_ENDPOINT="<project-endpoint>"
export FOUNDRY_MODEL="gpt-5.1"
export MEMORY_EMBEDDING_MODEL="lesson14-embedding"
export MEMORY_STORE_NAME="lesson14-memory"
export MEMORY_AGENT_NAME="lesson14-memory-agent"
```

### Crear el almacén y el agente, y luego ejecutar la demostración

```text
python memory_agent.py setup
python memory_agent.py demo
```

`setup` crea el almacén de memoria (`MemoryStoreDefaultDefinition` con tus modelos de chat e inserciones,
con el perfil de usuario y el resumen del chat habilitados) y un agente de indicaciones con `MemorySearchPreviewTool`. El
ámbito de la herramienta es `{{$userId}}`, que Foundry completa a partir del encabezado `x-memory-user-id` que envías en cada llamada.

`demo` ejecuta tres conversaciones:

1. Alice dice que es vegetariana, le gusta el café de tueste oscuro y trabaja con Python.
2. El script espera **una vez** (70 s de forma predeterminada) porque la extracción es asincrónica y tiene un tiempo de espera antirrebote de
   `update_delay`.
3. En una conversación nueva, Alice pregunta qué debería pedir. El agente recuerda sus datos.
4. En una conversación nueva, Bob hace la misma pregunta. El agente no sabe nada de él.

Resultado observado (abreviado):

```text
Session 2 (alice, new conversation):
For you, I'd order a dark roast coffee ... Since you're vegetarian ...
Session 3 (bob, new conversation):
I don't actually know anything about your diet yet ...
```

### Inspeccionar y eliminar las memorias de un usuario

```text
python memory_agent.py show alice
python memory_agent.py forget alice
python memory_agent.py show alice
```

```text
5 memories for alice
Deleted all memories for alice
0 memories for alice
```

Los cinco elementos incluían datos del perfil, un resumen del chat y dos elementos *procedimentales* elementos (instrucciones
aprendidas). La memoria procedimental está habilitada de forma predeterminada, así que espera más que los datos que escribiste.

### Privacidad y seguridad

- Los almacenes de memoria contienen datos personales. Informa a los usuarios qué se conserva y ofréceles una forma de eliminarlo
  (`delete_scope` por usuario; eliminar el almacén es irreversible).
- Usa `user_profile_details` para excluir datos confidenciales y `default_ttl_seconds` (configurado al crear el almacén)
  para el vencimiento automático.
- La memoria puede envenenarse mediante la inyección de instrucciones. Usa Content Safety y realiza pruebas adversariales.
- Límites: 100 ámbitos por almacén y 10 000 memorias por ámbito. No es compatible con una VNet.

## 3. Habilidades

Las dos versiones de habilidad de esta carpeta son `skills/dev-onboarding/v1` y `v2`. La versión 2 agrega un paso obligatorio de
capacitación de seguridad. Cada carpeta tiene un archivo `SKILL.md` con `name` y `description` front
matter (ambos sin comillas; el nombre usa letras minúsculas, dígitos y guiones, y puede tener como máximo 64 caracteres).

### Con azd

El grupo de comandos está en `azd ai skill` (singular). El campo front-matter `name` debe coincidir con el nombre de la habilidad,
así que usa una copia de la carpeta cuyo campo `name` coincida con la habilidad que crees.

**PowerShell**

```powershell
azd ai skill create dev-onboarding --file .\skills\dev-onboarding\v1 --no-prompt
azd ai skill update dev-onboarding --file .\skills\dev-onboarding\v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir .\downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

**bash**

```bash
azd ai skill create dev-onboarding --file ./skills/dev-onboarding/v1 --no-prompt
azd ai skill update dev-onboarding --file ./skills/dev-onboarding/v2 --no-prompt
azd ai skill list -o table --no-prompt
azd ai skill show dev-onboarding --no-prompt
azd ai skill update dev-onboarding --set-default-version 1 --no-prompt
azd ai skill download dev-onboarding --version 2 --output-dir ./downloaded --no-prompt
azd ai skill delete dev-onboarding --force --no-prompt
```

`update` nunca cambia una versión existente; crea la siguiente. `--set-default-version` cambia el
valor predeterminado para revertir los cambios.

### Con el SDK

`manage_skill.py` usa `project.beta.skills`. Comprime la carpeta (con `SKILL.md` en la
raíz)del archivo, comprueba el nombre y lo carga.

```text
python manage_skill.py create dev-onboarding skills/dev-onboarding/v1
python manage_skill.py version dev-onboarding skills/dev-onboarding/v2
python manage_skill.py versions dev-onboarding
python manage_skill.py default dev-onboarding 1
python manage_skill.py list
```

```text
uploaded version 1, default version 1
uploaded version 2, default version 2
default version is now 1
dev-onboarding  default=1  latest=2
```

La carga de una versión también la estableció como predeterminada, así que ejecuta `default` cuando quieras revertir los cambios.

### Asociar a un agente y preguntar

La asociación requiere una región y un proyecto compatibles con el arnés de Microsoft Copilot (en versión preliminar). Fija una
versión para que el agente no cambie cuando cambie la predeterminada:

```text
python manage_skill.py attach dev-onboarding 2 --agent-name lesson14-skill-agent
python manage_skill.py ask lesson14-skill-agent "I start on the team Monday. What should I do on day one?"
```

La respuesta siguió la lista de comprobación de la habilidad, incluido el paso de seguridad de la versión 2. Solo se puede acceder a los agentes del arnés
a través de su propio punto de conexión de agente y necesitan una conversación en cada llamada, que
`ask` se encarga de gestionar.

## 4. Limpiar

```text
python memory_agent.py forget alice
python memory_agent.py cleanup
python manage_skill.py delete dev-onboarding
```

Elimina el agente de habilidad con la API de agentes (`force`)y, luego, elimina la implementación de inserciones:

**PowerShell**

```powershell
az cognitiveservices account deployment delete `
  --resource-group $env:AZURE_RESOURCE_GROUP --name $env:AZURE_AI_ACCOUNT_NAME `
  --deployment-name lesson14-embedding
```

**bash**

```bash
az cognitiveservices account deployment delete \
  --resource-group "$AZURE_RESOURCE_GROUP" --name "$AZURE_AI_ACCOUNT_NAME" \
  --deployment-name lesson14-embedding
```

## Solución de problemas

| Síntoma | Solución |
|---------|-----|
| `SKU 'Standard' ... not supported in this region` | Usa `--sku-name GlobalStandard`. |
| La segunda sesión de Alice no recuerda | La extracción es asincrónica. Espera más de `MEMORY_UPDATE_DELAY`o aumenta `MEMORY_WAIT_SECONDS`. |
| `azd ai skill` falla con un error de autenticación | azd mantiene su propio inicio de sesión: ejecuta `azd auth login`. El script del SDK usa `az login`. |
| `Managed harness agents can only be called through the agent endpoint route` | Usa `get_openai_client(agent_name=...)` como `manage_skill.py ask` también lo hace. |
| `conversation parameter is required` | Primero crea una conversación y pasa su ID. |
| Se rechazó la carga de la habilidad | Sin comillas en `name` y `description`, el nombre debe coincidir con el de la habilidad y se permiten como máximo 512 archivos. |

## Qué se validó

**Pruebas en vivo (10 de diciembre de 2026, proyecto desechable, Centro-norte de EE. UU.):** la creación de la implementación de inserciones,
el almacén de memoria y el agente; la recuperación entre conversaciones para un usuario y el aislamiento respecto de otro;
`search_memories`, `delete_scope`la eliminación del almacén y del agente; la creación de una habilidad con el SDK, una segunda versión, la lista de
versiones, el cambio del valor predeterminado, la asociación a un agente del arnés de Copilot, una `ask`y la eliminación de la implementación
de inserciones.

**No verificado en vivo:** los `azd ai skill` comandos (la autenticación de azd falló en el
entorno de prueba, por lo que solo se comprobaron sin conexión con la ayuda de la CLI), `azd ai skill download`y
la asociación de una habilidad a una caja de herramientas.

**Comprobaciones sin conexión:** `tests/test_memory_and_skills.py` comprueba el front matter y las versiones de la habilidad, los comandos del archivo README
y los asistentes de ejemplo, sin conexión de red.

## Fuentes

- [Memoria en Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-memory)
- [Crear y usar la memoria](https://learn.microsoft.com/azure/foundry/agents/how-to/memory-usage)
- [Habilidades](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/skills)
- [Usar herramientas y habilidades con el arnés de Copilot](https://learn.microsoft.com/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Calendario de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Formato de Agent Skills](https://agentskills.io)

## Pasos siguientes

Vuelve a la [Lección 5](../lesson-5-hosted-agents-production/README.md) para el almacenamiento de conversaciones, o
ve a la [Lección 6](../lesson-6-toolbox/README.md) para administrar las herramientas y asociar habilidades a una caja de herramientas.

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->