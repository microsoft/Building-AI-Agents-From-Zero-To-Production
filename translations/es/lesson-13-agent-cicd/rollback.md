# Revertir un agente alojado

Una versión de un agente alojado es inmutable y los números de versión nunca se reutilizan. Por lo tanto, una reversión es un **cambio de enrutamiento**: que apunta el endpoint del agente a la última versión que funcionaba. No se vuelve a compilar ni a implementar nada, y la versión defectuosa sigue disponible para diagnosticar el problema.

> **Estado:** verificado el 10 de diciembre de 2026 con azd 1.40.2 y la `azure.ai.agents` extensión 1.3.1. Algunas partes de las instrucciones de Learn para CI/y CD están marcadas como **(vista previa)**, por lo que los comandos y los resultados pueden cambiar. Este procedimiento forma parte de la [Lección 13](README.md).

## Antes de empezar

Necesitas tres cosas:

- El **nombre del agente** (el `name` del servicio en `azure.yaml`) y el **nombre del servicio** (la clave bajo `services:`). En la lección son `dev-onboarding` para ambos. Los `azd ai agent` comandos usan el nombre del servicio. azd se detiene con `no azure.ai.agent service named '<agent-name>' found in azure.yaml` cuando se le proporciona un nombre de agente distinto del nombre del servicio. Las URL de solicitud de abajo usan el nombre del agente.
- El **número de la última versión que funcionaba**. El resumen del trabajo de la ejecución fallida lo indica como `Previous version`. También puedes consultarlo en el portal de Foundry.
- El entorno de azd de la etapa que estás corrigiendo, creado con `azd env new` o seleccionado con `azd env select <environment>`, y las credenciales del proyecto con las que iniciaste sesión.

## 1. Fija el endpoint en la versión que funcionaba

El endpoint sirve la versión más reciente, a menos que un selector de versión indique lo contrario. Añade un selector al servicio en `azure.yaml`. Usa un número de versión literal, una sola regla y el 100 % del tráfico. azd no expande las `${VAR}` referencias dentro de este bloque.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Aplícalo. Esto no crea una versión nueva:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

El paso del pipeline **Restaurar la versión anterior** hace lo mismo automáticamente cuando falla un paso posterior a la promoción, y muestra una advertencia. Ese paso solo restaura la versión anterior. Nunca elimina la versión candidata.

## 2. Comprueba qué sirve el endpoint

Vuelve a leer el selector. El resultado debe mostrar una sola regla, para la versión que funcionaba, con el 100 % del tráfico:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Después, confírmalo con una solicitud real. Envía una **sin** sesión, porque una sesión fijada a una versión permanece en esa versión mientras su proceso de cómputo esté activo. La respuesta indica en `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Por último, vuelve a ejecutar los casos de prueba rápida igual que el pipeline ([el paso 2 de la lección](README.md#step-2-replay-the-smoke-cases)). No envían una versión, así que prueban la ruta que usan tus clientes.

## 3. Entiende quién sigue usando la versión defectuosa

- **Las solicitudes nuevas** siguen el endpoint, por lo que llegan a la versión que funciona en cuanto se aplica la actualización.
- **Las sesiones fijadas a una versión** siguen ejecutándose en ella. Después del tiempo de espera de inactividad (15 minutos de forma predeterminada) una sesión de este tipo se reanuda en la versión del endpoint.

## 4. Corrígelo definitivamente

Volver a fijar la versión es una medida provisional. Cuando conozcas la causa, publica la corrección mediante el pipeline:

1. Revierte o corrige el cambio en `main`. El pipeline implementa entonces una versión **nueva** , fija producción en la versión que esté activa en ese momento, ejecuta pruebas rápidas con la candidata y la promociona tras la aprobación.
2. No vuelvas a ejecutar el flujo de trabajo de una ejecución de un commit antiguo. Su primer paso se detiene deliberadamente cuando `main` hay un commit más reciente, así que una ejecución obsoleta nunca puede sobrescribir una versión más nueva.
3. Anota el número de versión y el motivo en el registro de la versión (la solicitud de incorporación de cambios o un problema). Volver a fijar la versión manualmente no se guarda en git, porque el pipeline modifica `azure.yaml` solo la copia del ejecutor.

## Elimina una versión defectuosa solo como limpieza

Eliminar una versión no es una reversión, porque no cambia lo que sirve el endpoint. Una vez que el endpoint esté fijado de forma segura y ya no necesites la versión, elimina solo esa versión:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Sin `--version`, el comando elimina todo el agente y todas sus versiones. `--force` finaliza las sesiones activas y se requiere como consentimiento al ejecutar con `--no-prompt`.

## Cuando la ruta no cambia

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| `endpoint update` te pide que confirmes un cambio | azd solicita consentimiento para un cambio incompatible. `--force` omite la confirmación. | Lee el mensaje y luego pasa `--force` si el cambio es el que quieres realizar. |
| `endpoint show` sigue mostrando la versión defectuosa | La regla no se guardó en el `azure.yaml` que leyó azd. | Comprueba que estés en la carpeta del agente y que el nombre del servicio coincida; luego vuelve a actualizar. |
| Las solicitudes siguen llegando desde la versión defectuosa | El cliente está usando una sesión fijada a esa versión. | Inicia una sesión nueva o espera a que se agote el tiempo de espera de inactividad. |
| `azd ai agent show` falla | Lee valores que `azd deploy` escribe en el entorno de azd, y este entorno aún no tiene ninguno. | Usa `azd ai agent endpoint show`. Funciona en un entorno recién creado. |
| El pipeline no restauró la versión | El error ocurrió antes de la promoción, así que producción nunca cambió de versión. | No hay que hacer nada. Comprueba el endpoint para asegurarte. |

## Ver también

- [Lección 13: Publicar agentes con CI/y CD](README.md)
- [Administrar agentes alojados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promocionar agentes alojados a producción con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->